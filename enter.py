"""Type in the payments round by round and see the books after each one."""
import csv
from datetime import timedelta
from decimal import Decimal, InvalidOperation

from stokvel import due_date, load_settings, rand, run


def ask_cents(prompt):
    """Keep asking until the answer is an amount of 0 or more."""
    while True:
        try:
            cents = Decimal(input(prompt).strip()) * 100
            if cents >= 0 and cents == int(cents):
                return int(cents)
        except (InvalidOperation, ValueError, OverflowError):
            pass
        print("  Type a number such as 4000, 2500.50 or 0.")


def ask_rounds(most):
    while True:
        answer = input(f"How many rounds (1-{most})? ").strip()
        if answer.isdecimal() and 1 <= int(answer) <= most:
            return int(answer)
        print("  Type a whole number in that range.")


def main():
    settings = load_settings("settings.json")
    members = settings["members"]
    payments = []

    for number in range(1, ask_rounds(len(members)) + 1):
        day = due_date(settings, number)
        recipient = members[number - 1]
        before = run(payments, day, settings)
        print(f"\nROUND {number}, {day}: {recipient} is being paid")
        print("Enter what each member paid by this day (0 if nothing).")

        for member in members:
            owed = sum(d["left"] for d in before["debts"] if d["member"] == member)
            if member == recipient and not owed:
                continue
            note = f" (owes {rand(owed)} from before)" if owed else ""
            cents = ask_cents(f"  {member}{note} paid: R")
            if cents:
                payments.append((day, member, cents))

        after = run(payments, day + timedelta(days=1), settings)
        print("\nReceived so far:")
        for name in members[:number]:
            print(f"  {name}: {rand(after['received'][name])}")
        for d in after["debts"]:
            print(f"  {d['member']} owes {d['to']} {rand(d['left'])} ({d['kind']}, round {d['round']})")
        for member, cents in after["credit"].items():
            print(f"  {member} has {rand(cents)} paid in advance")

    with open("entered_payments.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "member", "amount"])
        for day, member, cents in payments:
            writer.writerow([day, member, f"{cents / 100:.2f}"])
    print("\nSaved to entered_payments.csv")


if __name__ == "__main__":
    main()
