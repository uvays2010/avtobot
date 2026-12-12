from datetime import datetime
from sqlalchemy import delete, select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import User, Vehicle, FuelRecord, MaintenanceRecord, Expense, Reminder, ServiceCenter, Notification


class Repository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create_user(self, telegram_id: int, first_name: str = "", last_name: str = "", username: str | None = None) -> User:
        result = await self.session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if user:
            user.first_name = first_name or user.first_name
            user.last_name = last_name or user.last_name
            user.username = username
        else:
            user = User(telegram_id=telegram_id, first_name=first_name, last_name=last_name, username=username)
            self.session.add(user)
        await self.session.commit()
        return user

    async def add_vehicle(self, user: User, **data) -> Vehicle:
        count = await self.session.scalar(select(func.count(Vehicle.id)).where(Vehicle.user_id == user.id))
        vehicle = Vehicle(user_id=user.id, is_primary=count == 0, **data)
        self.session.add(vehicle)
        await self.session.commit()
        await self.session.refresh(vehicle)
        return vehicle

    async def vehicles(self, user: User) -> list[Vehicle]:
        result = await self.session.execute(select(Vehicle).where(Vehicle.user_id == user.id).order_by(Vehicle.is_primary.desc(), Vehicle.id.desc()))
        return list(result.scalars().all())

    async def vehicle(self, user: User, vehicle_id: int) -> Vehicle | None:
        result = await self.session.execute(select(Vehicle).where(Vehicle.id == vehicle_id, Vehicle.user_id == user.id))
        return result.scalar_one_or_none()

    async def set_primary(self, user: User, vehicle_id: int):
        vehicles = await self.vehicles(user)
        for vehicle in vehicles:
            vehicle.is_primary = vehicle.id == vehicle_id
        await self.session.commit()

    async def delete_vehicle(self, user: User, vehicle_id: int):
        vehicle = await self.vehicle(user, vehicle_id)
        if vehicle:
            await self.session.delete(vehicle)
            await self.session.commit()

    async def add_fuel(self, user: User, vehicle_id: int, **data) -> FuelRecord:
        record = FuelRecord(user_id=user.id, vehicle_id=vehicle_id, **data)
        self.session.add(record)
        await self.session.execute(
            __import__("sqlalchemy").update(Vehicle)
            .where(Vehicle.id == vehicle_id, Vehicle.user_id == user.id)
            .values(mileage=data["mileage"])
        )
        await self.session.commit()
        return record

    async def add_maintenance(self, user: User, vehicle_id: int, **data) -> MaintenanceRecord:
        record = MaintenanceRecord(user_id=user.id, vehicle_id=vehicle_id, **data)
        self.session.add(record)
        await self.session.commit()
        return record

    async def add_expense(self, user: User, vehicle_id: int, **data) -> Expense:
        record = Expense(user_id=user.id, vehicle_id=vehicle_id, **data)
        self.session.add(record)
        await self.session.commit()
        return record

    async def add_reminder(self, user: User, vehicle_id: int, **data) -> Reminder:
        record = Reminder(user_id=user.id, vehicle_id=vehicle_id, **data)
        self.session.add(record)
        await self.session.commit()
        return record

    async def records(self, model, user: User, vehicle_id: int | None = None, limit: int = 20):
        statement = select(model).where(model.user_id == user.id)
        if vehicle_id:
            statement = statement.where(model.vehicle_id == vehicle_id)
        statement = statement.order_by(model.id.desc()).limit(limit)
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def approved_services(self) -> list[ServiceCenter]:
        result = await self.session.execute(select(ServiceCenter).where(ServiceCenter.approved == True).order_by(ServiceCenter.name))
        return list(result.scalars().all())

    async def add_service(self, **data) -> ServiceCenter:
        service = ServiceCenter(**data)
        self.session.add(service)
        await self.session.commit()
        return service

    async def list_users(self):
        result = await self.session.execute(select(User).order_by(User.created_at.desc()))
        return list(result.scalars().all())

    async def active_reminders(self):
        result = await self.session.execute(select(Reminder).where(Reminder.active == True, Reminder.notified == False))
        return list(result.scalars().all())

    async def mark_notified(self, reminder: Reminder):
        reminder.notified = True
        await self.session.commit()
