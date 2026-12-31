# Stokvel tracker

Keeps the books for a 12-member stokvel: what each payout has received, who owes what, and who has paid in advance. It records money; it does not move it.

## Rules

- R4,000 every second Friday, from everyone except that round's recipient.
- Anything unpaid after the Friday becomes arrears, plus a once-off penalty of 10% of the arrears.
- Arrears and penalties go to the member who was short-paid.
- Payments clear old debts first, then the current round. Extra is kept as credit.
- The cycle ends after 12 rounds.

## Settings

Edit `settings.json` to change the members (in payout order), first payday, days between rounds, contribution and penalty.

## Run it

    python stokvel.py 2027-01-09
    pip install pytest
    python -m pytest

`payments.csv` contains made-up sample data.

## Limits

- One stokvel at a time.
- Terminal only, with no login or data entry screen.

## AI use

The full program, tests and this README were written with AI assistance.
