"""Stokvel bookkeeping. All money is held in cents, so there are no rounding errors."""
import csv
import json
import sys
from datetime import date, timedelta
from decimal import Decimal

def load_settings(path):
    """Read the stokvel's own rules, so other groups need no code changes."""
    with open(path) as f:
        return parse_settings(json.load(f))


def parse_settings(raw):
    settings = {
        "members": raw["members"],  # in ballot order
        "first_payday": date.fromisoformat(raw["first_payday"]),
        "days_between_rounds": raw["days_between_rounds"],
        "contribution": int(Decimal(str(raw["contribution"])) * 100),  # cents
        "penalty_percent": raw["penalty_percent"],
    }
    members = settings["members"]
    if len(members) < 2 or len(set(members)) != len(members):
        raise ValueError("need at least 2 members, each with a different name")
    if settings["contribution"] <= 0 or settings["days_between_rounds"] <= 0:
        raise ValueError("contribution and days_between_rounds must be above 0")
    if settings["penalty_percent"] < 0:
        raise ValueError("penalty_percent cannot be negative")
    return settings


def due_date(settings, number):
    return settings["first_payday"] + timedelta(days=settings["days_between_rounds"] * (number - 1))


def load_payments(path, members):
    payments = []
    with open(path, newline="") as f:
        for line, row in enumerate(csv.DictReader(f), start=2):
            member = row["member"].strip()
            cents = Decimal(row["amount"]) * 100
            if member not in members:
                raise ValueError(f"line {line}: unknown member {member!r}")
            if cents <= 0 or cents != int(cents):
                raise ValueError(f"line {line}: bad amount {row['amount']!r}")
            payments.append((date.fromisoformat(row["date"]), member, int(cents)))
    return sorted(payments)


def run(payments, today, settings):
    """Replay every round and payment up to today."""
    members = settings["members"]
    debts = []  # oldest first
    credit = {m: 0 for m in members}
    received = {m: 0 for m in members}
    owing_now = {}  # unpaid amounts for the round that is still open
    waiting = [p for p in sorted(payments) if p[0] <= today]

    def pay(member, money, recipient):
        """Clear old debts first, then the open round. Return what is left."""
        for debt in debts:
            if debt["member"] == member and money:
                part = min(money, debt["left"])
                debt["left"] -= part
                received[debt["to"]] += part
                money -= part
        part = min(money, owing_now.get(member, 0))
        if part:
            owing_now[member] -= part
            received[recipient] += part
        return money - part

    for number, recipient in enumerate(members, start=1):
        due = due_date(settings, number)
        owing_now = {m: settings["contribution"] for m in members if m != recipient}
        for member in owing_now:  # use money paid in advance
            used = min(credit[member], owing_now[member])
            credit[member] -= used
            owing_now[member] -= used
            received[recipient] += used
        while waiting and waiting[0][0] <= due:
            _, member, money = waiting.pop(0)
            credit[member] += pay(member, money, recipient)
        if today <= due:  # deadline not passed: nothing is late yet
            break
        for member, unpaid in owing_now.items():
            if unpaid:
                for kind, amount in (("arrears", unpaid), ("penalty", unpaid * settings["penalty_percent"] // 100)):
                    debts.append({"member": member, "to": recipient, "round": number,
                                  "kind": kind, "left": amount})
        owing_now = {}

    # payments made after the last round can still clear debts
    for _, member, money in waiting:
        credit[member] += pay(member, money, None)

    return {
        "received": received,
        "debts": [d for d in debts if d["left"]],
        "credit": {m: c for m, c in credit.items() if c},
        "open": {m: a for m, a in owing_now.items() if a},
    }


def rand(cents):
    return f"R{cents / 100:,.2f}"


def report(result, today):
    print(f"STOKVEL REPORT as at {today}\n\nPaid towards each payout so far")
    for member, cents in result["received"].items():
        if cents:
            print(f"  {member}: {rand(cents)}")
    print("\nOverdue")
    for d in result["debts"]:
        print(f"  {d['member']} owes {d['to']} {rand(d['left'])} ({d['kind']}, round {d['round']})")
    print("\nStill due this round (not late yet)")
    for member, cents in result["open"].items():
        print(f"  {member}: {rand(cents)}")
    print("\nPaid in advance")
    for member, cents in result["credit"].items():
        print(f"  {member}: {rand(cents)}")


if __name__ == "__main__":
    today = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()
    settings = load_settings("settings.json")
    payments = load_payments("payments.csv", settings["members"])
    report(run(payments, today, settings), today)
