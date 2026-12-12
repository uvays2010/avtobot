from datetime import datetime


def money(value: float) -> str:
    return f"{value:,.0f}".replace(",", " ") + " so‘m"


def date(value: datetime | None) -> str:
    return value.strftime("%d.%m.%Y") if value else "-"


def mileage(value: float) -> str:
    return f"{value:,.0f}".replace(",", " ") + " km"
