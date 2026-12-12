from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton

from database.engine import SessionFactory
from database.repositories.repository import Repository
from database.models import MaintenanceRecord
from bot.states.forms import MaintenanceForm
from bot.keyboards.menus import back_keyboard
from utils.validators import parse_float, parse_date
from utils.formatters import money, date

router = Router()
CATEGORIES = ["Motor moyi", "Moy filtri", "Havo filtri", "Salon filtri", "Shina", "Tormoz tizimi", "Akkumulyator", "Dvigatel ta'miri", "Boshqa xizmat"]


@router.callback_query(F.data == "maintenance:list")
async def maintenance_list(callback: CallbackQuery):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        records = await repo.records(MaintenanceRecord, user)
    text = "<b>🔧 Texnik xizmatlar</b>"
    if records:
        text += "\n" + "\n".join(f"• {date(r.date)} — {r.category} — {money(r.price)}" for r in records[:10])
    else:
        text += "\nYozuvlar yo‘q."
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Xizmat qo‘shish", callback_data="maintenance:add")],
        [InlineKeyboardButton(text="⬅️ Bosh menyu", callback_data="menu:main")],
    ])
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data == "maintenance:add")
async def maintenance_add(callback: CallbackQuery, state: FSMContext):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        vehicles = await repo.vehicles(user)
    if not vehicles:
        await callback.answer("Avval avtomobil qo‘shing", show_alert=True)
        return
    await state.clear()
    await state.set_state(MaintenanceForm.vehicle)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{v.brand} {v.model}", callback_data=f"maintvehicle:{v.id}")] for v in vehicles
    ] + [[InlineKeyboardButton(text="Bekor qilish", callback_data="cancel")]])
    await callback.message.edit_text("Avtomobilni tanlang:", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("maintvehicle:"))
async def maintenance_vehicle(callback: CallbackQuery, state: FSMContext):
    await state.update_data(vehicle_id=int(callback.data.rsplit(":", 1)[1]))
    await state.set_state(MaintenanceForm.category)
    rows = [[InlineKeyboardButton(text=c, callback_data=f"maintcat:{i}")] for i, c in enumerate(CATEGORIES)]
    await callback.message.edit_text("Xizmat turini tanlang:", reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await callback.answer()


@router.callback_query(F.data.startswith("maintcat:"))
async def maintenance_category(callback: CallbackQuery, state: FSMContext):
    index = int(callback.data.rsplit(":", 1)[1])
    await state.update_data(category=CATEGORIES[index])
    await state.set_state(MaintenanceForm.date)
    await callback.message.edit_text("Xizmat sanasi: <b>DD.MM.YYYY</b>", reply_markup=back_keyboard())
    await callback.answer()


@router.message(MaintenanceForm.date)
async def maintenance_date(message: Message, state: FSMContext):
    try:
        value = parse_date(message.text)
    except ValueError:
        await message.answer("Sana noto‘g‘ri.")
        return
    await state.update_data(date=value)
    await state.set_state(MaintenanceForm.mileage)
    await message.answer("Kilometraj:", reply_markup=back_keyboard())


@router.message(MaintenanceForm.mileage)
async def maintenance_mileage(message: Message, state: FSMContext):
    try:
        mileage_value = parse_float(message.text, 0)
    except ValueError:
        await message.answer("Kilometraj noto‘g‘ri.")
        return
    await state.update_data(mileage=mileage_value)
    await state.set_state(MaintenanceForm.price)
    await message.answer("Narx (so‘m):", reply_markup=back_keyboard())


@router.message(MaintenanceForm.price)
async def maintenance_price(message: Message, state: FSMContext):
    try:
        price = parse_float(message.text, 0)
    except ValueError:
        await message.answer("Narx noto‘g‘ri.")
        return
    await state.update_data(price=price)
    await state.set_state(MaintenanceForm.note)
    await message.answer("Izoh yozing yoki <b>-</b>:", reply_markup=back_keyboard())


@router.message(MaintenanceForm.note)
async def maintenance_note(message: Message, state: FSMContext):
    data = await state.get_data()
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(message.from_user.id)
        record = await repo.add_maintenance(user, data["vehicle_id"], date=data["date"], category=data["category"], mileage=data["mileage"], price=data["price"], note=message.text.strip())
    await state.clear()
    await message.answer(f"✅ Texnik xizmat qo‘shildi: <b>{money(record.price)}</b>", reply_markup=back_keyboard("maintenance:list"))
