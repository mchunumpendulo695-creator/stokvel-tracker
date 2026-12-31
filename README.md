# Stokvel tracker

Keeps the books for a stokvel: what each member has received, who owes what, and who has paid in advance. It records money; it does not move it.

## Rules

- Every member except that round's recipient pays the contribution by payday (R4,000 every second Friday by default).
- Anything unpaid after payday becomes arrears, plus a once-off penalty (10% of the arrears by default).
- Arrears and penalties go to the member who was short-paid.
- Payments clear old debts first, then the current round. Extra is kept as credit.
- The cycle ends when every member has had one payout round.

## Use it

The app (see `GUIDE.md`):

    pip install -r requirements.txt
    python -m streamlit run app.py

Other ways:

Type in payments round by round:

    python enter.py

Or print a report from `payments.csv` as at a chosen date:

    python stokvel.py 2027-01-09

## Settings

Edit `settings.json` to change the members (in payout order), first payday, days between rounds, contribution and penalty.

## Files

| File | Purpose |
| :--- | :--- |
| `app.py` | The app |
| `book.py` | Saving, loading and the member summary |
| `stokvel.py` | The rules and the report |
| `enter.py` | Asks for payments, using the rules in `stokvel.py` |
| `settings.json` | This stokvel's settings |
| `payments.csv` | Made-up sample payments |
| `test_stokvel.py` | Checks the rules |

## Test it

    pip install pytest
    python -m pytest

The tests cover the main rules. They do not cover `enter.py`, bad CSV rows or bad settings.

## Limits

- `enter.py` starts at round 1 every time and saves only when you finish.
- A late payment is entered in the next round, so its exact date is not recorded.
- No login, and one stokvel at a time.

## AI use

The program, tests and this README were written with AI assistance.
