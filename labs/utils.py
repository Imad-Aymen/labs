"""Helpers shared by the generic lab engine and the lab modules."""
from functools import wraps
from urllib.parse import urlencode

from django.http import Http404, JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.translation import gettext as _

from .models import Lab, LabProgress, Participant

SESSION_KEY = "participant_id"


def current_participant(request):
    pid = request.session.get(SESSION_KEY)
    if not pid:
        return None
    return Participant.objects.filter(id=pid).first()


def participant_required(view):
    """Pages: redirect to the login page. JSON APIs (/api/): 401."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        participant = current_participant(request)
        if participant is None:
            if "/api/" in request.path:
                return JsonResponse({"ok": False, "message": _("Please sign in first.")}, status=401)
            return redirect(reverse("labs:login") + "?" + urlencode({"next": request.get_full_path()}))
        request.participant = participant
        return view(request, *args, **kwargs)

    return wrapper


def get_progress(request, lab):
    """Return (creating if needed) the LabProgress of the signed-in participant."""
    participant = getattr(request, "participant", None) or current_participant(request)
    if participant is None:
        raise Http404("Not signed in")
    progress, _created = LabProgress.objects.get_or_create(lab=lab, participant=participant)
    return progress


def get_module_progress(request, module):
    """Progress for the (first published) lab handled by ``module``."""
    lab = Lab.objects.filter(module=module, is_published=True).order_by("order", "id").first()
    if lab is None:
        raise Http404("Lab not found")
    return lab, get_progress(request, lab)


def fmt_duration(seconds):
    if seconds is None:
        return "—"
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"
