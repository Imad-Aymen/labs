"""
State of the Offensive lab's virtual environment (stored in LabProgress.env_state).

FakeBank: Aymen's current account 8881 starts at -$1,232.32.
The hidden admin page /bank-transfer lets anyone deposit money into it.
"""
from django.utils import timezone

ACCOUNT_NUMBER = "8881"
ACCOUNT_HOLDER = "Aymen"
START_BALANCE_CENTS = -123232

# Other accounts listed in the hidden admin panel (decoys).
OTHER_ACCOUNTS = {
    "2276": "Mr J. Carter",
    "4410": "Ms A. Rahman",
    "5093": "Mr T. Okafor",
}

# Lab events (referenced by Question.requires_event)
EVENT_SITE_VIEWED = "site_viewed"
EVENT_DIRB_SCAN = "dirb_scan"
EVENT_ADMIN_FOUND = "admin_page_visited"
EVENT_BANK_HACKED = "bank_hacked"


def bank(progress):
    state = progress.env_state.setdefault("bank", {})
    state.setdefault("balance_cents", START_BALANCE_CENTS)
    state.setdefault("deposits", [])
    return state


def balance_cents(progress):
    return bank(progress)["balance_cents"]


def deposit(progress, account, cents):
    """Deposit ``cents`` into ``account``. Returns (new_balance_cents | None, turned_positive)."""
    state = bank(progress)
    entry = {"account": account, "cents": cents, "at": timezone.now().isoformat()}
    state["deposits"].append(entry)
    turned_positive = False
    new_balance = None
    if account == ACCOUNT_NUMBER:
        was_negative = state["balance_cents"] <= 0
        state["balance_cents"] += cents
        new_balance = state["balance_cents"]
        turned_positive = was_negative and new_balance > 0
        if new_balance > 0:
            events = progress.env_state.setdefault("events", [])
            if EVENT_BANK_HACKED not in events:
                events.append(EVENT_BANK_HACKED)
    progress.save(update_fields=["env_state"])
    return new_balance, turned_positive


def fmt_money(cents):
    """-123232 -> ('-', '1,232', '32')"""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return sign, f"{cents // 100:,}", f"{cents % 100:02d}"
