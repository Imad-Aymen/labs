"""
Generic lab engine: login, lab list, leaderboard, room page and the JSON API
used by room.js (answers, hints, reveal answer, timer, reset, rating).

Lab-specific logic (virtual environment, simulated websites, terminal,
SOC tools) lives in the lab packages: ``labs/offensive`` and ``labs/defensive``.
"""
import json

from django.conf import settings
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from .models import Lab, LabProgress, Participant, Question, QuestionProgress
from .utils import SESSION_KEY, current_participant, fmt_duration, get_progress, participant_required


def _json_body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


def _safe_next(request, fallback):
    nxt = request.POST.get("next") or request.GET.get("next") or ""
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return nxt
    return fallback


# --------------------------------------------------------------------------- auth / language
def login_view(request):
    error = ""
    name = ""
    if request.method == "POST":
        name = " ".join(request.POST.get("name", "").split())
        if not 2 <= len(name) <= 40:
            error = _("Please enter a name between 2 and 40 characters.")
        else:
            participant, _created = Participant.objects.get_or_create(
                name_key=name.lower(), defaults={"name": name})
            request.session.cycle_key()
            request.session[SESSION_KEY] = participant.id
            return redirect(_safe_next(request, reverse("labs:home")))
    elif current_participant(request):
        return redirect("labs:home")
    return render(request, "labs/login.html", {"error": error, "name": name,
                                               "next": request.GET.get("next", "")})


def logout_view(request):
    request.session.pop(SESSION_KEY, None)
    return redirect("labs:login")


def set_language(request, code):
    """Switch UI language with a simple link (works everywhere, no form needed)."""
    codes = dict(settings.LANGUAGES)
    response = HttpResponseRedirect(_safe_next(request, request.META.get("HTTP_REFERER") or "/"))
    if code in codes:
        response.set_cookie(settings.LANGUAGE_COOKIE_NAME, code, max_age=365 * 24 * 3600,
                            samesite=settings.SESSION_COOKIE_SAMESITE,
                            secure=settings.SESSION_COOKIE_SECURE)
    return response


# --------------------------------------------------------------------------- pages
@participant_required
def home(request):
    cards = []
    for lab in Lab.objects.filter(is_published=True):
        progress = get_progress(request, lab)
        cards.append({"lab": lab, "percent": progress.percent(), "best": fmt_duration(progress.best_seconds)
                      if progress.best_seconds is not None else None})
    return render(request, "labs/home.html", {"cards": cards})


def leaderboard(request):
    labs = list(Lab.objects.filter(is_published=True))
    slug = request.GET.get("lab") or (labs[0].slug if labs else "")
    lab = next((l for l in labs if l.slug == slug), labs[0] if labs else None)
    rows = []
    if lab:
        total = lab.question_count()
        qs = (LabProgress.objects.filter(lab=lab)
              .exclude(timer_started_at=None, best_seconds=None)
              .select_related("participant"))
        for p in qs:
            solved = p.answers.filter(is_correct=True).count()
            percent = round(100 * solved / total) if total else 0
            limit = p.limit_seconds
            if p.best_seconds is not None:
                status, used = "completed", p.best_seconds
                remaining = max(0, limit - p.best_seconds)
                percent = 100
            elif p.is_expired():
                status, used, remaining = "expired", limit, 0
            else:
                status, used, remaining = "progress", p.elapsed_seconds(), p.remaining_seconds()
            rows.append({
                "name": p.participant.name, "status": status, "percent": percent,
                "used": fmt_duration(used), "remaining": fmt_duration(remaining),
                "remaining_s": remaining, "hints": p.answers.filter(hint_used=True).count(),
                "me": p.participant_id == request.session.get(SESSION_KEY),
            })
        order = {"completed": 0, "progress": 1, "expired": 2}
        rows.sort(key=lambda r: (order[r["status"]], -r["remaining_s"] if r["status"] == "completed" else -r["percent"],
                                 -r["remaining_s"]))
        for i, r in enumerate(rows, start=1):
            r["rank"] = i
    return render(request, "labs/leaderboard.html", {"labs": labs, "lab": lab, "rows": rows})


@participant_required
def room(request, slug):
    lab = get_object_or_404(Lab, slug=slug, is_published=True)
    progress = get_progress(request, lab)
    solved = progress.solved_ids()
    qp = {a.question_id: a for a in progress.answers.all()}

    tasks = []
    for task, done, unlocked in progress.task_states():
        questions = []
        for q in task.questions.all():
            state = qp.get(q.id)
            questions.append({
                "q": q,
                "solved": q.id in solved,
                "hint_used": bool(state and state.hint_used),
                "choices": list(q.choices.all()) if q.kind == Question.Kind.CHOICE else [],
            })
        tasks.append({"task": task, "done": done, "unlocked": unlocked, "questions": questions})

    open_task = next((t["task"].number for t in tasks if t["unlocked"] and not t["done"]), 1)
    current_task = next((t["task"] for t in tasks if t["task"].number == open_task), None)

    config = {
        "lab": lab.slug,
        "module": lab.module,
        "openTask": open_task,
        "openTaskUsesEnv": bool(current_task and current_task.uses_environment),
        "progress": _progress_payload(progress),
        "machineStarted": bool(progress.machine_started_at),
        "timer": _timer_payload(progress),
        "rating": progress.rating,
        "i18n": {
            "correct": _("Correct Answer"),
            "submit": _("Submit"),
            "incorrect": _("Incorrect answer, try again."),
            "selectOption": _("Please select an option."),
            "emptyAnswer": _("Please enter an answer."),
            "showAnswer": _("Show answer"),
            "hideAnswer": _("Hide answer"),
            "taskUnlocked": _("New task unlocked!"),
            "lockedMsg": _("Complete the previous task to unlock this one."),
            "notStarted": _("Press \"Start Lab\" to start your timer first."),
            "timeUp": _("Time's up!"),
            "confirmReset": _("Reset all progress for this room? Your timer will restart."),
            "confirmReveal": _("Reveal the answer? Try the hint first!"),
            "network": _("Network error, please try again."),
            "copied": _("Copied!"),
            "copy": _("Copy"),
        },
        "urls": {
            "answer": reverse("labs:api_answer", args=[lab.slug]),
            "hint": reverse("labs:api_hint", args=[lab.slug]),
            "reveal": reverse("labs:api_reveal", args=[lab.slug]),
            "reset": reverse("labs:api_reset", args=[lab.slug]),
            "rate": reverse("labs:api_rate", args=[lab.slug]),
            "machine": reverse("labs:api_machine", args=[lab.slug]),
        },
    }
    return render(request, "labs/room.html", {
        "lab": lab, "progress": progress, "tasks": tasks, "open_task": open_task,
        "config": config, "rating_range": range(1, 11),
        "timer_started": progress.is_started(), "time_limit": fmt_duration(progress.limit_seconds),
    })


# --------------------------------------------------------------------------- API
def _progress_payload(progress):
    states = progress.task_states()
    return {
        "percent": progress.percent(),
        "completed": progress.completed_at is not None,
        "solved": sorted(progress.solved_ids()),
        "tasks": [{"id": t.id, "number": t.number, "done": d, "unlocked": u} for t, d, u in states],
        "timer": _timer_payload(progress),
    }


def _timer_payload(progress):
    return {
        "started": progress.is_started(),
        "limit": progress.limit_seconds,
        "remaining": progress.remaining_seconds() if progress.is_started() else progress.limit_seconds,
        "finished": progress.completed_at is not None,
        "expired": progress.is_expired(),
    }


def _get_question(lab, data):
    return get_object_or_404(Question, id=data.get("question"), task__lab=lab)


def _gate(progress, question):
    """Return an error JsonResponse if the learner can't act on this question yet."""
    if not progress.is_started():
        return JsonResponse({"ok": False, "correct": False, "message": _("Press \"Start Lab\" to start your timer first.")}, status=403)
    if progress.is_expired():
        return JsonResponse({"ok": False, "correct": False, "expired": True,
                             "message": _("Time's up! Reset the room to try again.")}, status=403)
    if not progress.is_task_unlocked(question.task):
        return JsonResponse({"ok": False, "correct": False,
                             "message": _("Complete the previous task first.")}, status=403)
    return None


@require_POST
@participant_required
def api_answer(request, slug):
    lab = get_object_or_404(Lab, slug=slug)
    progress = get_progress(request, lab)
    data = _json_body(request)
    question = _get_question(lab, data)

    state, _created = QuestionProgress.objects.get_or_create(progress=progress, question=question)
    if state.is_correct:
        return JsonResponse({"ok": True, "correct": True, "already": True, "progress": _progress_payload(progress)})
    blocked = _gate(progress, question)
    if blocked:
        return blocked

    state.attempts += 1
    correct = question.is_correct_answer(data.get("answer", ""))
    response = {"ok": True, "correct": False}

    if correct and question.requires_event and not progress.has_event(question.requires_event):
        state.save(update_fields=["attempts"])
        response.update({
            "need_event": True,
            "message": question.tr("requires_event_msg") or _("Complete the required step in the lab environment first."),
        })
        return JsonResponse(response)

    if correct:
        state.is_correct = True
        state.solved_at = timezone.now()
        state.save()
        progress.refresh_completion()
        response.update({"correct": True, "message": _("Correct Answer")})
    else:
        state.save(update_fields=["attempts"])
        response["message"] = _("Incorrect answer, try again.")

    response["progress"] = _progress_payload(progress)
    return JsonResponse(response)


@require_POST
@participant_required
def api_hint(request, slug):
    lab = get_object_or_404(Lab, slug=slug)
    progress = get_progress(request, lab)
    question = _get_question(lab, _json_body(request))
    blocked = _gate(progress, question)
    if blocked:
        return blocked
    QuestionProgress.objects.update_or_create(progress=progress, question=question, defaults={"hint_used": True})
    return JsonResponse({"ok": True, "hint": question.tr("hint") or _("No hint for this question.")})


@require_POST
@participant_required
def api_reveal(request, slug):
    lab = get_object_or_404(Lab, slug=slug)
    progress = get_progress(request, lab)
    question = _get_question(lab, _json_body(request))
    blocked = _gate(progress, question)
    if blocked:
        return blocked
    QuestionProgress.objects.update_or_create(progress=progress, question=question, defaults={"answer_revealed": True})
    payload = {"ok": True, "answer": question.tr("answer")}
    if question.kind == Question.Kind.CHOICE:
        correct = question.choices.filter(is_correct=True).first()
        payload["choice"] = correct.id if correct else None
    if question.requires_event and not progress.has_event(question.requires_event):
        payload["note"] = question.tr("requires_event_msg")
    return JsonResponse(payload)


@require_POST
@participant_required
def api_reset(request, slug):
    lab = get_object_or_404(Lab, slug=slug)
    progress = get_progress(request, lab)
    progress.answers.all().delete()
    progress.env_state = {}
    progress.completed_at = None
    progress.machine_started_at = None
    progress.timer_started_at = None
    progress.rating = None
    progress.save()  # best_seconds is kept for the leaderboard
    return JsonResponse({"ok": True})


@require_POST
@participant_required
def api_rate(request, slug):
    lab = get_object_or_404(Lab, slug=slug)
    progress = get_progress(request, lab)
    try:
        value = int(_json_body(request).get("rating"))
    except (TypeError, ValueError):
        return JsonResponse({"ok": False}, status=400)
    if not 1 <= value <= 10:
        return JsonResponse({"ok": False}, status=400)
    progress.rating = value
    progress.save(update_fields=["rating"])
    return JsonResponse({"ok": True, "message": _("Thanks for your feedback!")})


@require_POST
@participant_required
def api_machine(request, slug):
    """Start the lab (timer + virtual machine) or close the machine view."""
    lab = get_object_or_404(Lab, slug=slug)
    progress = get_progress(request, lab)
    action = _json_body(request).get("action", "start")
    if action == "start":
        progress.start_timer()
    elif action == "start_machine":
        progress.start_timer()
        if not progress.machine_started_at:
            progress.machine_started_at = timezone.now()
            progress.save(update_fields=["machine_started_at"])
    elif action == "stop":
        progress.machine_started_at = None
        progress.save(update_fields=["machine_started_at"])
    return JsonResponse({"ok": True, "timer": _timer_payload(progress)})
