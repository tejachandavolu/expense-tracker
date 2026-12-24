import pytest

from app.money import paise_to_display, rupees_to_paise


def test_converts_rupees_to_paise():
    assert rupees_to_paise("250.50") == 25050
    assert rupees_to_paise("100") == 10000


def test_rejects_zero_and_negative():
    with pytest.raises(ValueError):
        rupees_to_paise("0")
    with pytest.raises(ValueError):
        rupees_to_paise("-5")


def test_rejects_non_numeric():
    with pytest.raises(ValueError):
        rupees_to_paise("abc")


def test_rejects_more_than_two_decimals():
    with pytest.raises(ValueError):
        rupees_to_paise("1.234")


def test_formats_paise_for_display():
    assert paise_to_display(25050) == "₹250.50"
    assert paise_to_display(123456789) == "₹1,234,567.89"
