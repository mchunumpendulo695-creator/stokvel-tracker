"""The stokvel's book: settings plus payments, saved as one file."""
import json
from datetime import date

from stokvel import parse_settings


def to_json(raw_settings, payments):
    rows = [{"date": d.isoformat(), "member": m, "cents": c} for d, m, c in payments]
    return json.dumps({"settings": raw_settings, "payments": rows}, indent=2)


def from_json(text):
    data = json.loads(text)
    members = parse_settings(data["settings"])["members"]
    payments = []
    for row in data["payments"]:
        if row["member"] not in members or type(row["cents"]) is not int or row["cents"] <= 0:
            raise ValueError(f"bad payment: {row}")
        payments.append((date.fromisoformat(row["date"]), row["member"], row["cents"]))
    return data["settings"], payments


def summary(members, payments, result, today):
    rows = []
    for m in members:
        rows.append({
            "Member": m,
            "Paid in": sum(c for d, who, c in payments if who == m and d <= today),
            "Set aside for their payout": result["received"][m],
            "Overdue (owes)": sum(x["left"] for x in result["debts"] if x["member"] == m),
            "Overdue (owed to them)": sum(x["left"] for x in result["debts"] if x["to"] == m),
            "Due this round": result["open"].get(m, 0),
            "Paid ahead": result["credit"].get(m, 0),
        })
    return rows
