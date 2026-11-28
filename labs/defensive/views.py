"""
Defensive lab — FakeBank SOC workstation (pages shown inside the workspace tabs)
and the JSON API behind their buttons. Every action is validated here and
recorded as a lab event so the room can verify the learner's work.
"""
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from ..utils import get_module_progress, participant_required
from . import state

MODULE = "defensive"


def _body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


def _ctx(progress, **extra):
    soc = state.soc(progress)
    ctx = {"soc": soc, "revealed": soc["revealed"], "locked": soc["locked"]}
    ctx.update(extra)
    return ctx


# --------------------------------------------------------------------------- pages
@participant_required
def events_page(request):
    _lab, progress = get_module_progress(request, MODULE)
    soc = state.soc(progress)
    return render(request, "labs/defensive/soc/events.html", _ctx(
        progress, active="events",
        username=state.TARGET_USER if "username" in soc["revealed"] else None,
        attacker=f"{state.ATTACKER} ({state.ATTACKER_IP})" if "attacker" in soc["revealed"] else None,
        page=state.TARGET_PAGE,
    ))


@participant_required
def dashboard_page(request):
    _lab, progress = get_module_progress(request, MODULE)
    bars = [12, 9, 7, 6, 8, 11, 14, 18, 22, 19, 25, 31, 46, 120, 410, 690]
    peak = max(bars)
    return render(request, "labs/defensive/soc/dashboard.html", _ctx(
        progress, active="dashboard", bars=[(b, round(100 * b / peak)) for b in bars]))


@participant_required
def network_page(request):
    _lab, progress = get_module_progress(request, MODULE)
    rows = []
    for i in range(14):
        rows.append((f"09:3{6 - i // 5}:{59 - i * 4:02d}", state.ATTACKER_IP, "fakebank.thm", 443, "POST /login", 401, "Failed login (dave.saunders)"))
        if i % 4 == 1:
            rows.append((f"09:3{6 - i // 5}:{57 - i * 4:02d}", "10.10.4.21", "fakebank.thm", 443, "GET /dashboard", 200, "OK"))
    return render(request, "labs/defensive/soc/network.html", _ctx(progress, active="network", rows=rows))


@participant_required
def accounts_page(request):
    _lab, progress = get_module_progress(request, MODULE)
    return render(request, "labs/defensive/soc/accounts.html", _ctx(
        progress, accounts=state.ACCOUNTS, target=state.TARGET_USER,
        flag=state.FLAG_LOCKED if progress.has_event(state.EVENT_LOCKED) else None))


@participant_required
def intel_page(request):
    _lab, progress = get_module_progress(request, MODULE)
    return render(request, "labs/defensive/soc/intel.html", _ctx(
        progress, flag=state.FLAG_INTEL if progress.has_event(state.EVENT_INTEL) else None))


@participant_required
def report_page(request):
    _lab, progress = get_module_progress(request, MODULE)
    soc = state.soc(progress)
    fields = {k: {"value": soc["report"].get(k), "options": opts} for k, (_v, opts) in state.REPORT_FIELDS.items()}
    return render(request, "labs/defensive/soc/report.html", _ctx(
        progress, fields=fields, filled=sum(1 for f in fields.values() if f["value"]),
        total=len(fields), stamp=state.now_report_stamp(),
        submitted=state.REPORT_ID if progress.has_event(state.EVENT_REPORT) else None))


# --------------------------------------------------------------------------- API
@require_POST
@participant_required
def api_reveal(request):
    _lab, progress = get_module_progress(request, MODULE)
    field = _body(request).get("field")
    soc = state.soc(progress)
    if field == "username":
        value, event = state.TARGET_USER, state.EVENT_ALERT_USER
    elif field == "attacker":
        value, event = f"{state.ATTACKER} ({state.ATTACKER_IP})", state.EVENT_ALERT_ATTACKER
    else:
        return JsonResponse({"ok": False}, status=400)
    if field not in soc["revealed"]:
        soc["revealed"].append(field)
    state.add_event(progress, event)
    progress.save(update_fields=["env_state"])
    return JsonResponse({"ok": True, "value": value})


@require_POST
@participant_required
def api_lock(request):
    _lab, progress = get_module_progress(request, MODULE)
    username = _body(request).get("username", "")
    known = {a[0] for a in state.ACCOUNTS}
    if username not in known:
        return JsonResponse({"ok": False, "message": "Unknown account."}, status=400)
    if username != state.TARGET_USER:
        return JsonResponse({"ok": False, "message": f"{username} shows normal activity. Locking legitimate "
                                                     f"users disrupts the business — check the alert again."})
    soc = state.soc(progress)
    if username not in soc["locked"]:
        soc["locked"].append(username)
    state.add_event(progress, state.EVENT_LOCKED)
    progress.save(update_fields=["env_state"])
    return JsonResponse({"ok": True, "message": f"Account {username} has been locked.", "flag": state.FLAG_LOCKED})


@require_POST
@participant_required
def api_intel(request):
    _lab, progress = get_module_progress(request, MODULE)
    data = _body(request)
    page = str(data.get("page", "")).strip().lower()
    username = str(data.get("username", "")).strip().lower()
    for prefix in ("https://", "http://", "fakebank.thm"):
        page = page.removeprefix(prefix)
    page = page.strip("/")
    errors = []
    if page not in ("login", "login.php", "login.html"):
        errors.append("page")
    if username != state.TARGET_USER:
        errors.append("username")
    if errors:
        return JsonResponse({"ok": False, "errors": errors,
                             "message": "These details don't match the incident. Check the alert on the Event Management dashboard."})
    state.add_event(progress, state.EVENT_INTEL)
    progress.save(update_fields=["env_state"])
    return JsonResponse({"ok": True, "message": "Threat intelligence updated for ShadowFigures.", "flag": state.FLAG_INTEL})


@require_POST
@participant_required
def api_report_fill(request):
    _lab, progress = get_module_progress(request, MODULE)
    data = _body(request)
    field, value = data.get("field"), data.get("value")
    if field not in state.REPORT_FIELDS:
        return JsonResponse({"ok": False}, status=400)
    correct = state.REPORT_FIELDS[field][0]
    if value != correct:
        return JsonResponse({"ok": True, "correct": False,
                             "message": "That doesn't match your investigation. Try again."})
    soc = state.soc(progress)
    soc["report"][field] = value
    progress.save(update_fields=["env_state"])
    return JsonResponse({"ok": True, "correct": True, "filled": len(soc["report"]), "total": len(state.REPORT_FIELDS)})


@require_POST
@participant_required
def api_report_submit(request):
    _lab, progress = get_module_progress(request, MODULE)
    soc = state.soc(progress)
    missing = [k for k in state.REPORT_FIELDS if k not in soc["report"]]
    if missing:
        return JsonResponse({"ok": False, "message": "Complete all highlighted fields before submitting."})
    state.add_event(progress, state.EVENT_REPORT)
    progress.save(update_fields=["env_state"])
    return JsonResponse({"ok": True, "id": state.REPORT_ID})
