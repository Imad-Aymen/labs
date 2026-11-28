from .utils import current_participant


def participant(request):
    return {"participant": current_participant(request)}
