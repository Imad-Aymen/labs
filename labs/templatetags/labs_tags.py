from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def tr(obj, field):
    """{{ task|tr:"title" }} -> task.title_<current language> (falls back to English)."""
    return obj.tr(field)


@register.filter
def tr_html(obj, field):
    """Same as ``tr`` for trusted, staff-authored HTML content."""
    return mark_safe(obj.tr(field))


@register.filter
def duration(seconds):
    """123 -> '02:03'"""
    from ..utils import fmt_duration
    return fmt_duration(seconds)
