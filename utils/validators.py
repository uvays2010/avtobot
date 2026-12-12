import re
from datetime import datetime


def parse_float(value: str, minimum: float = 0) -> float:
    cleaned = value.strip().replace(" ", "").replace(",", ".")
    number = float(cleaned)
    if number < minimum:
        raise ValueError
    return number


def parse_int(value: str, minimum: int = 1900, maximum: int = 2100) -> int:
    number = int(value.strip())
    if not minimum <= number <= maximum:
        raise ValueError
    return number


def parse_date(value: str) -> datetime:
    return datetime.strptime(value.strip(), "%d.%m.%Y")


def clean_phone(value: str) -> str:
    value = re.sub(r"[^0-9+]", "", value)
    if len(value) < 7:
        raise ValueError
    return value
