import pytest
from utils.validators import parse_float, parse_int, parse_date, clean_phone


def test_parse_float():
    assert parse_float("12,5") == 12.5


def test_parse_float_rejects_negative():
    with pytest.raises(ValueError):
        parse_float("-1", 0)


def test_parse_int():
    assert parse_int("2026") == 2026


def test_parse_int_rejects_old_year():
    with pytest.raises(ValueError):
        parse_int("1890")


def test_parse_date():
    assert parse_date("12.12.2026").year == 2026


def test_clean_phone():
    assert clean_phone("+998 (90) 123-45-67") == "+998901234567"
