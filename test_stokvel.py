from datetime import date

from stokvel import CONTRIBUTION, MEMBERS, due_date, run

DAY1 = due_date(1)
AFTER = date(2027, 1, 2)


def round_one(**changes):
    """Everyone except Member 1 pays R4,000; change people with m2=0 and so on."""
    out = []
    for n in range(2, 13):
        cents = changes.get(f"m{n}", CONTRIBUTION)
        if cents:
            out.append((DAY1, f"Member {n}", cents))
    return out


def test_everyone_pays():
    result = run(round_one(), AFTER)
    assert result["received"]["Member 1"] == 44000_00
    assert result["debts"] == []


def test_short_and_missing():
    result = run(round_one(m2=0, m3=2500_00), AFTER)
    assert result["received"]["Member 1"] == 38500_00
    owed = [(d["member"], d["left"]) for d in result["debts"]]
    assert owed == [("Member 2", 4000_00), ("Member 2", 400_00),
                    ("Member 3", 1500_00), ("Member 3", 150_00)]


def test_not_late_on_the_friday_itself():
    result = run(round_one(m2=0), DAY1)
    assert result["debts"] == []
    assert result["open"] == {"Member 2": CONTRIBUTION}


def test_late_payment_clears_debt():
    late = (date(2027, 1, 8), "Member 2", 4400_00)
    result = run(round_one(m2=0) + [late], date(2027, 1, 9))
    assert result["received"]["Member 1"] == 44400_00
    assert result["debts"] == []


def test_advance_goes_to_next_round():
    payments = round_one(m4=8000_00)
    # on the first Friday the extra is still credit
    assert run(payments, DAY1)["credit"] == {"Member 4": CONTRIBUTION}
    # once round 2 opens it is set aside for Member 2
    result = run(payments, AFTER)
    assert result["received"]["Member 2"] == CONTRIBUTION
    assert result["credit"] == {}


def test_full_cycle_balances():
    payments = [(due_date(r), m, CONTRIBUTION)
                for r in range(1, 13) for m in MEMBERS if m != MEMBERS[r - 1]]
    result = run(payments, date(2027, 12, 31))
    assert set(result["received"].values()) == {44000_00}
    assert result["debts"] == [] and result["credit"] == {}
