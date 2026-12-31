from datetime import date

import pytest

import book

RAW = {"members": ["Ann", "Ben"], "first_payday": "2030-03-01",
       "days_between_rounds": 7, "contribution": 100, "penalty_percent": 10}


def test_save_then_load_gives_the_same_book():
    payments = [(date(2030, 3, 1), "Ben", 100_00)]
    assert book.from_json(book.to_json(RAW, payments)) == (RAW, payments)


def test_unknown_member_is_rejected():
    with pytest.raises(ValueError):
        book.from_json(book.to_json(RAW, [(date(2030, 3, 1), "Zed", 100)]))
