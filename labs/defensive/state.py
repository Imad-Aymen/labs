"""
Defensive lab (FakeBank SOC) — scenario data and environment state.

Story: ShadowFigures is brute-forcing FakeBank's /login page against the
``dave.saunders`` account from 203.0.113.7. The analyst (with Cassidy)
reviews the alert, locks the account, updates threat intelligence and
submits an incident report.
"""
from django.utils import timezone

TARGET_USER = "dave.saunders"
TARGET_PAGE = "/login"
ATTACKER = "ShadowFigures"
ATTACKER_IP = "203.0.113.7"
ATTACK_TYPE = "Brute Force"

FLAG_LOCKED = "THM{ACCOUNT-LOCKED}"
FLAG_INTEL = "THM{INTEL-UPDATED}"
REPORT_ID = "SEC-2026-341"

# Events (referenced by Question.requires_event)
EVENT_ALERT_USER = "alert_username_revealed"
EVENT_ALERT_ATTACKER = "alert_attacker_revealed"
EVENT_LOCKED = "account_locked"
EVENT_INTEL = "intel_updated"
EVENT_REPORT = "report_submitted"

ACCOUNTS = [
    # username, country code, country, last login, logins, email, role, note
    ("dave.saunders", "GB", "United Kingdom", "2026-04-22 03:47", 214, "dave.saunders@fakebank.thm", "Loan Officer",
     "1,284 failed logins in the last 15 minutes from 203.0.113.7 (Tor exit node)."),
    ("sarah.chen", "US", "United States", "2026-04-22 08:12", 876, "sarah.chen@fakebank.thm", "Branch Manager",
     "Normal activity. Last login from the head office."),
    ("marcus.obi", "NG", "Nigeria", "2026-04-21 17:30", 143, "marcus.obi@fakebank.thm", "IT Support",
     "Normal activity. Working hours login from Lagos office."),
    ("priya.nair", "IN", "India", "2026-04-21 11:05", 392, "priya.nair@fakebank.thm", "Customer Service",
     "Normal activity. Logged in from the Bengaluru office."),
]

# Incident report fields: key -> (correct value, options shown in the picker)
REPORT_FIELDS = {
    "attack_type": (ATTACK_TYPE, ["Phishing", "Brute Force", "Malware", "DDoS"]),
    "actor": (ATTACKER, ["NightOwls", "CrimsonByte", "ShadowFigures", "Ghost Unit"]),
    "ip": (ATTACKER_IP, ["10.0.0.12", "203.0.113.7", "192.168.1.20", "8.8.8.8"]),
    "username": (TARGET_USER, ["sarah.chen", "marcus.obi", "dave.saunders", "priya.nair"]),
    "page": (TARGET_PAGE, ["/home", "/bank-transfer", "/admin", "/login"]),
}


def soc(progress):
    state = progress.env_state.setdefault("soc", {})
    state.setdefault("revealed", [])
    state.setdefault("locked", [])
    state.setdefault("report", {})
    return state


def add_event(progress, name):
    events = progress.env_state.setdefault("events", [])
    if name not in events:
        events.append(name)


def now_report_stamp():
    now = timezone.now()
    return {
        "date": now.strftime("%d %B %Y").lstrip("0"),
        "time": now.strftime("%H:%M"),
        "ref": now.strftime("SOC-%Y-%m%d-001"),
    }
