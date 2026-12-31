from datetime import date, timedelta

from stokvel import due_date, run

# A small made-up group, so every expected answer can be worked out by hand
SETTINGS = {
    "members": ["Ann", "Ben", "Cat"],
    "first_payday": date(2030, 3, 1),
    "days_between_rounds": 7,
    "contribution": 100_00,
    "penalty_percent": 20,
}
DAY1 = due_date(SETTINGS, 1)
AFTER = DAY1 + timedelta(days=1)


def paid(member, rands, day=DAY1):
    return (day, member, rands * 100)


def test_everyone_pays():
    result = run([paid("Ben", 100), paid("Cat", 100)], AFTER, SETTINGS)
    assert result["received"]["Ann"] == 200_00
    assert result["debts"] == []


def test_short_and_missing():
    result = run([paid("Ben", 60)], AFTER, SETTINGS)
    assert result["received"]["Ann"] == 60_00
    owed = [(d["member"], d["left"]) for d in result["debts"]]
    assert owed == [("Ben", 40_00), ("Ben", 8_00), ("Cat", 100_00), ("Cat", 20_00)]


def test_not_late_on_payday_itself():
    result = run([paid("Ben", 100)], DAY1, SETTINGS)
    assert result["debts"] == []
    assert result["open"] == {"Cat": 100_00}


def test_late_payment_clears_debt():
    payments = [paid("Ben", 100), paid("Cat", 120, AFTER)]
    result = run(payments, AFTER + timedelta(days=1), SETTINGS)
    assert result["received"]["Ann"] == 220_00
    assert result["debts"] == []


def test_advance_goes_to_next_round():
    payments = [paid("Ben", 100), paid("Cat", 200)]
    assert run(payments, DAY1, SETTINGS)["credit"] == {"Cat": 100_00}
    result = run(payments, AFTER, SETTINGS)
    assert result["received"]["Ben"] == 100_00
    assert result["credit"] == {}


def test_full_cycle_balances():
    members = SETTINGS["members"]
    payments = [(due_date(SETTINGS, r), m, 100_00)
                for r, recipient in enumerate(members, start=1)
                for m in members if m != recipient]
    result = run(payments, date(2030, 12, 31), SETTINGS)
    assert set(result["received"].values()) == {200_00}
    assert result["debts"] == [] and result["credit"] == {}
