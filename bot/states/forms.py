from aiogram.fsm.state import State, StatesGroup


class ProfileForm(StatesGroup):
    first_name = State()


class VehicleForm(StatesGroup):
    brand = State()
    model = State()
    year = State()
    engine_volume = State()
    fuel_type = State()
    plate_number = State()
    mileage = State()
    photo = State()


class FuelForm(StatesGroup):
    vehicle = State()
    date = State()
    quantity = State()
    unit_price = State()
    mileage = State()


class MaintenanceForm(StatesGroup):
    vehicle = State()
    category = State()
    date = State()
    mileage = State()
    price = State()
    note = State()


class ExpenseForm(StatesGroup):
    vehicle = State()
    category = State()
    date = State()
    amount = State()
    note = State()


class ReminderForm(StatesGroup):
    vehicle = State()
    reminder_type = State()
    title = State()
    date = State()
    mileage = State()


class ServiceForm(StatesGroup):
    name = State()
    address = State()
    phone = State()
    services = State()
    work_hours = State()
    description = State()


class BroadcastForm(StatesGroup):
    message = State()
