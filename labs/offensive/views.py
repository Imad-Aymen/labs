"""
Offensive lab — virtual environment back-end.

* FakeBank simulated website (shown inside the virtual Firefox window)
    /                -> Aymen's account (8881)
    /bank-transfer   -> hidden, unauthenticated admin panel (the vulnerability)
    /images          -> 403 Forbidden
    anything else    -> 404 Not Found
* Terminal API used by the virtual "TryHackMe OS" terminal.
"""
import json
from decimal import Decimal, InvalidOperation

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from ..utils import get_module_progress, participant_required
from . import state, terminal

MODULE = "offensive"

BASE_TRANSACTIONS = [
    ("TODAY", "Electricity Bill", "Utilities", -14520),
    ("TODAY", "Corner Coffee", "Food & Drink", -450),
    ("YESTERDAY", "Online Shopping", "Shopping", -31000),
    ("YESTERDAY", "ATM Withdrawal", "Cash", -20000),
    ("NOV 24", "Phone Contract", "Bills", -3999),
]


def _money(cents):
    sign, whole, frac = state.fmt_money(cents)
    return {"sign": sign, "whole": whole, "frac": frac, "positive": cents > 0, "cents": cents}


def _bank_context(progress):
    bank = state.bank(progress)
    deposits = [d for d in bank["deposits"] if d["account"] == state.ACCOUNT_NUMBER]
    transactions = [
        {"day": "TODAY", "name": "Deposit (Bank Transfer)", "category": "Transfer", "amount": _money(d["cents"])}
        for d in reversed(deposits)
    ] + [
        {"day": day, "name": name, "category": cat, "amount": _money(c)}
        for day, name, cat, c in BASE_TRANSACTIONS
    ]
    return {
        "account": state.ACCOUNT_NUMBER,
        "holder": state.ACCOUNT_HOLDER,
        "balance": _money(bank["balance_cents"]),
        "transactions": transactions,
    }


@participant_required
def fakebank_home(request):
    _lab, progress = get_module_progress(request, MODULE)
    progress.add_event(state.EVENT_SITE_VIEWED)
    return render(request, "labs/offensive/fakebank/home.html", _bank_context(progress))


@participant_required
def fakebank_transfer(request):
    _lab, progress = get_module_progress(request, MODULE)
    progress.add_event(state.EVENT_ADMIN_FOUND)
    ctx = {
        "accounts": [(state.ACCOUNT_NUMBER, state.ACCOUNT_HOLDER), *state.OTHER_ACCOUNTS.items()],
        "selected": "",
        "amount": "",
        "error": "",
        "success": "",
        "hacked": False,
    }
    if request.method == "POST":
        account = request.POST.get("account", "")
        raw_amount = request.POST.get("amount", "").replace(",", "").replace("$", "").strip()
        ctx.update(selected=account, amount=raw_amount)
        try:
            amount = Decimal(raw_amount)
        except (InvalidOperation, ValueError):
            amount = None
        valid_accounts = {state.ACCOUNT_NUMBER, *state.OTHER_ACCOUNTS}
        if account not in valid_accounts:
            ctx["error"] = "Please select an account number."
        elif amount is None or amount <= 0:
            ctx["error"] = "Please enter a valid amount to deposit."
        elif amount > 1_000_000:
            ctx["error"] = "Maximum single deposit is $1,000,000."
        else:
            cents = int((amount * 100).quantize(Decimal("1")))
            new_balance, _turned = state.deposit(progress, account, cents)
            s, w, f = state.fmt_money(cents)
            ctx["success"] = f"${w}.{f} has been deposited into account {account}."
            if new_balance is not None:
                bs, bw, bf = state.fmt_money(new_balance)
                ctx["success"] += f" New balance: {bs}${bw}.{bf}"
                ctx["hacked"] = new_balance > 0
            ctx["amount"] = ""
    return render(request, "labs/offensive/fakebank/transfer.html", ctx)


def fakebank_forbidden(request):
    return render(request, "labs/offensive/fakebank/error.html",
                  {"code": 403, "title": "403 Forbidden"}, status=403)


def fakebank_not_found(request, rest=""):
    return render(request, "labs/offensive/fakebank/error.html",
                  {"code": 404, "title": "404 Not Found"}, status=404)


@require_POST
@participant_required
def terminal_api(request):
    _lab, progress = get_module_progress(request, MODULE)
    try:
        command = json.loads(request.body or b"{}").get("command", "")
    except json.JSONDecodeError:
        command = ""
    return JsonResponse(terminal.run(progress, str(command)[:500]))


@participant_required
def env_state(request):
    """Small status endpoint (used to refresh the room UI after environment actions)."""
    _lab, progress = get_module_progress(request, MODULE)
    return JsonResponse({
        "events": progress.env_state.get("events", []),
        "balance_cents": state.balance_cents(progress),
    })
