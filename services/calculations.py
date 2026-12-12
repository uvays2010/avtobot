from datetime import datetime, timedelta
from sqlalchemy import select, func

from database.models import FuelRecord, MaintenanceRecord, Expense


async def sum_since(session, model, user_id: int, start: datetime) -> float:
    total = await session.scalar(
        select(func.coalesce(func.sum(model.amount), 0)).where(model.user_id == user_id, model.date >= start)
    ) if model is Expense else await session.scalar(
        select(func.coalesce(func.sum(model.total_price), 0)).where(model.user_id == user_id, model.date >= start)
    ) if model is FuelRecord else await session.scalar(
        select(func.coalesce(func.sum(model.price), 0)).where(model.user_id == user_id, model.date >= start)
    )
    return float(total or 0)


async def get_period_totals(session, user_id: int):
    now = datetime.utcnow()
    periods = {
        "today": now.replace(hour=0, minute=0, second=0, microsecond=0),
        "week": now - timedelta(days=7),
        "month": now.replace(day=1, hour=0, minute=0, second=0, microsecond=0),
        "year": now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0),
    }
    totals = {}
    for name, start in periods.items():
        fuel = await sum_since(session, FuelRecord, user_id, start)
        maintenance = await sum_since(session, MaintenanceRecord, user_id, start)
        expense = await sum_since(session, Expense, user_id, start)
        totals[name] = fuel + maintenance + expense
    return totals
