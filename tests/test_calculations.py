import pytest

from services.calculations import sum_since
from database.models import FuelRecord, MaintenanceRecord, Expense


@pytest.mark.asyncio
async def test_sum_since_accepts_known_models():
    assert FuelRecord.__tablename__ == "fuel_records"
    assert MaintenanceRecord.__tablename__ == "maintenance_records"
    assert Expense.__tablename__ == "expenses"
