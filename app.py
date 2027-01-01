import json
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

import book
from stokvel import due_date, parse_settings, rand, run

st.set_page_config(page_title="Stokvel book", layout="wide")
state = st.session_state
if "settings" not in state:
    state.settings = json.loads((Path(__file__).parent / "settings.json").read_text())
    state.payments = []

st.title("Stokvel book")
st.caption("Keeps records only. It does not hold or move money.")

with st.sidebar:
    st.header("Your records")
    st.warning("Download the book after every change. Closing or refreshing the page erases it.")
    st.download_button("Download the book", book.to_json(state.settings, state.payments),
                       f"stokvel-book-{date.today()}.json")
    uploaded = st.file_uploader("Open a saved book", type="json")
    if uploaded and st.button("Load this book"):
        try:
            state.settings, state.payments = book.from_json(uploaded.getvalue().decode())
            st.success("Book loaded.")
        except (ValueError, KeyError, TypeError) as error:
            st.error(f"Could not load: {error}")

books_tab, pay_tab, rules_tab = st.tabs(["Books", "Payments", "Members and rules"])

with rules_tab:
    raw = state.settings

    def save(label, changes):
        """Check and save one setting, leaving the others as they are."""
        new = {**state.settings, **changes}
        try:
            parse_settings(new)
            if any(p[1] not in new["members"] for p in state.payments):
                raise ValueError("a member with recorded payments is missing from the list")
        except ValueError as error:
            st.error(f"Not saved: {error}")
            return
        state.settings = new
        state.saved = f"{label} saved."
        st.rerun()

    if "saved" in state:
        st.success(state.pop("saved"))

    # No st.form here: "Save all changes" has to read every box at once
    names = st.text_area("Members, one per line, in payout order", "\n".join(raw["members"]), height=300)
    member_list = [n.strip() for n in names.splitlines() if n.strip()]
    if st.button("Save members"):
        save("Members", {"members": member_list})

    first = st.date_input("First payday", date.fromisoformat(raw["first_payday"]))
    if st.button("Save first payday"):
        save("First payday", {"first_payday": first.isoformat()})

    gap = st.number_input("Days between rounds", 1, 366, raw["days_between_rounds"])
    if st.button("Save days between rounds"):
        save("Days between rounds", {"days_between_rounds": gap})

    amount = st.number_input("Contribution (R)", 1.0, value=float(raw["contribution"]))
    if st.button("Save contribution"):
        save("Contribution", {"contribution": round(amount, 2)})

    penalty = st.number_input("Penalty (% of what is unpaid)", 0, 100, raw["penalty_percent"])
    if st.button("Save penalty"):
        save("Penalty", {"penalty_percent": penalty})

    st.divider()
    if st.button("Save all changes", type="primary"):
        save("All changes", {"members": member_list, "first_payday": first.isoformat(),
                             "days_between_rounds": gap, "contribution": round(amount, 2),
                             "penalty_percent": penalty})
    st.caption("Changing rules or order recalculates all past rounds.")

settings = parse_settings(state.settings)
members = settings["members"]

with pay_tab:
    with st.form("payment", clear_on_submit=True):
        member = st.selectbox("Who paid?", members, index=None)
        paid_on = st.date_input("Date paid", date.today())
        value = st.number_input("Amount (R)", 0.0, step=100.0)
        repeat = st.checkbox("This is a second, separate payment of the same amount on the same day")
        if st.form_submit_button("Record payment"):
            entry = (paid_on, member, round(value * 100))
            if member is None or entry[2] <= 0:
                st.error("Choose a member and enter an amount above 0.")
            elif entry in state.payments and not repeat:
                st.error("Already recorded. Tick the box if it really is a second payment.")
            else:
                state.payments.append(entry)
                st.rerun()
    if state.payments:
        st.dataframe(pd.DataFrame([{"No.": i, "Date": d, "Member": m, "Amount": rand(c)}
                                   for i, (d, m, c) in enumerate(state.payments, 1)]), hide_index=True)
        number = st.number_input("Payment number to remove", 1, len(state.payments))
        if st.button("Remove payment"):
            state.payments.pop(number - 1)
            st.rerun()
    else:
        st.info("No payments recorded yet.")

with books_tab:
    today = st.date_input("Show the books as at", date.today())
    coming = [(due_date(settings, n), m) for n, m in enumerate(members, 1) if due_date(settings, n) >= today]
    if coming:
        st.info(f"Next payday: {coming[0][0]:%d %B %Y}. Being paid: {coming[0][1]}.")
    else:
        st.info("The last payday of this cycle has passed.")
    if any(p[0] > today for p in state.payments):
        st.warning("Payments dated after this day are not included.")
    result = run(state.payments, today, settings)
    table = pd.DataFrame(book.summary(members, state.payments, result, today))
    money = table.columns[1:]
    table[money] = table[money].apply(lambda col: col.map(rand))
    st.dataframe(table, hide_index=True)
    st.subheader("Overdue")
    if result["debts"]:
        st.dataframe(pd.DataFrame([{"Who owes": d["member"], "To": d["to"], "Amount": rand(d["left"]),
                                    "Type": d["kind"], "Round": d["round"]} for d in result["debts"]]),
                     hide_index=True)
    else:
        st.write("Nobody is overdue.")
    st.download_button("Download this statement", table.to_csv(index=False), f"statement-{today}.csv")
