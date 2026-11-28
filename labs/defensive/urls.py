"""Defensive lab environment URLs (mounted at /env/defensive/)."""
from django.urls import path

from . import views

app_name = "defensive"

urlpatterns = [
    # SOC workstation pages (shown in the workspace tabs)
    path("soc/events/", views.events_page, name="events"),
    path("soc/dashboard/", views.dashboard_page, name="dashboard"),
    path("soc/network/", views.network_page, name="network"),
    path("soc/accounts/", views.accounts_page, name="accounts"),
    path("soc/intel/", views.intel_page, name="intel"),
    path("soc/report/", views.report_page, name="report"),
    # Actions
    path("api/reveal/", views.api_reveal, name="api_reveal"),
    path("api/lock/", views.api_lock, name="api_lock"),
    path("api/intel/", views.api_intel, name="api_intel"),
    path("api/report/fill/", views.api_report_fill, name="api_report_fill"),
    path("api/report/submit/", views.api_report_submit, name="api_report_submit"),
]
