from django.urls import include, path

from . import views

app_name = "labs"

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("lang/<str:code>/", views.set_language, name="set_language"),
    path("leaderboard/", views.leaderboard, name="leaderboard"),
    # Lab-specific packages (virtual environments, simulated sites, tools)
    path("env/offensive/", include("labs.offensive.urls")),
    path("env/defensive/", include("labs.defensive.urls")),
    # Generic room engine
    path("labs/<slug:slug>/", views.room, name="room"),
    path("labs/<slug:slug>/api/answer/", views.api_answer, name="api_answer"),
    path("labs/<slug:slug>/api/hint/", views.api_hint, name="api_hint"),
    path("labs/<slug:slug>/api/reveal/", views.api_reveal, name="api_reveal"),
    path("labs/<slug:slug>/api/reset/", views.api_reset, name="api_reset"),
    path("labs/<slug:slug>/api/rate/", views.api_rate, name="api_rate"),
    path("labs/<slug:slug>/api/machine/", views.api_machine, name="api_machine"),
]
