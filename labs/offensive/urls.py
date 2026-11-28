"""Offensive lab environment URLs (mounted at /env/offensive/)."""
from django.urls import path, re_path

from . import views

app_name = "offensive"

# Prefix used by the virtual browser to map  http://fakebank.thm/<path>
FAKEBANK_PREFIX = "sim/fakebank/"

urlpatterns = [
    path("api/terminal/", views.terminal_api, name="terminal"),
    path("api/state/", views.env_state, name="state"),
    path(FAKEBANK_PREFIX, views.fakebank_home, name="fakebank_home"),
    re_path(r"^sim/fakebank/bank-transfer/?$", views.fakebank_transfer, name="fakebank_transfer"),
    re_path(r"^sim/fakebank/images/?$", views.fakebank_forbidden, name="fakebank_images"),
    path(FAKEBANK_PREFIX + "<path:rest>", views.fakebank_not_found, name="fakebank_404"),
]
