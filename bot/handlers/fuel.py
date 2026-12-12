from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton

from database.engine import SessionFactory
from database.repositories.repository import Repository
from database.models import FuelRecord
from bot.states.forms import FuelForm
from bot.keyboards.menus import back_keyboard
from utils.validators import parse_float, parse_date
from utils.formatters import money, date, mileage

router = Router()


@router.callback_query(F.data == "fuel:list")
async def fuel_list(callback: CallbackQuery):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        records = await repo.records(FuelRecord, user)
        vehicles = await repo.vehicles(user)
    if not vehicles:
        text = "Avval avtomobil qo‘shing."
    elif not records:
        text = "⛽ Yoqilg‘i yozuvlari yo‘q."
    else:
        text = "<b>⛽ Yoqilg‘i tarixi</b>\n" + "\n".join(
            f"• {date(r.date)} — {r.quantity:g} — {money(r.total_price)}" for r in records[:10]
        )
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Yoqilg‘i qo‘shish", callback_data="fuel:add")],
        [InlineKeyboardButton(text="⬅️ Bosh menyu", callback_data="menu:main")],
    ])
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data == "fuel:add")
async def fuel_add(callback: CallbackQuery, state: FSMContext):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        vehicles = await repo.vehicles(user)
    if not vehicles:
        await callback.answer("Avval avtomobil qo‘shing", show_alert=True)
        return
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{'⭐ ' if v.is_primary else ''}{v.brand} {v.model}", callback_data=f"fuelvehicle:{v.id}")] for v in vehicles
    ] + [[InlineKeyboardButton(text="Bekor qilish", callback_data="cancel")]])
    await state.clear()
    await state.set_state(FuelForm.vehicle)
    await callback.message.edit_text("Avtomobilni tanlang:", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("fuelvehicle:"))
async def fuel_vehicle(callback: CallbackQuery, state: FSMContext):
    await state.update_data(vehicle_id=int(callback.data.rsplit(":", 1)[1]))
    await state.set_state(FuelForm.date)
    await callback.message.edit_text("Sana: <b>DD.MM.YYYY</b>", reply_markup=back_keyboard())
    await callback.answer()


@router.message(FuelForm.date)
async def fuel_date(message: Message, state: FSMContext):
    try:
        date_value = parse_date(message.text)
    except ValueError:
        await message.answer("Sana noto‘g‘ri. Masalan: 12.12.2026")
        return
    await state.update_data(date=date_value)
    await state.set_state(FuelForm.quantity)
    await message.answer("Miqdor (litr yoki m³):", reply_markup=back_keyboard())


@router.message(FuelForm.quantity)
async def fuel_quantity(message: Message, state: FSMContext):
    try:
        quantity = parse_float(message.text, 0.001)
    except ValueError:
        await message.answer("Miqdor noto‘g‘ri.")
        return
    await state.update_data(quantity=quantity)
    await state.set_state(FuelForm.unit_price)
    await message.answer("Birlik narxi (so‘m):", reply_markup=back_keyboard())


@router.message(FuelForm.unit_price)
async def fuel_unit_price(message: Message, state: FSMContext):
    try:
        unit_price = parse_float(message.text, 1)
    except ValueError:
        await message.answer("Narx noto‘g‘ri.")
        return
    await state.update_data(unit_price=unit_price)
    await state.set_state(FuelForm.mileage)
    await message.answer("Avtomobil kilometraji:", reply_markup=back_keyboard())


@router.message(FuelForm.mileage)
async def fuel_mileage(message: Message, state: FSMContext):
    try:
        km = parse_float(message.text, 0)
    except ValueError:
        await message.answer("Kilometraj noto‘g‘ri.")
        return
    data = await state.get_data()
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(message.from_user.id)
        vehicle = await repo.vehicle(user, data["vehicle_id"])
        if not vehicle:
            await state.clear()
            await message.answer("Avtomobil topilmadi.")
            return
        record = await repo.add_fuel(
            user,
            data["vehicle_id"],
            date=data["date"],
            fuel_type=vehicle.fuel_type,
            quantity=data["quantity"],
            unit_price=data["unit_price"],
            total_price=data["quantity"] * data["unit_price"],
            mileage=km,
        )
    await state.clear()
    await message.answer(f"✅ Yoqilg‘i qo‘shildi\nUmumiy: <b>{money(record.total_price)}</b>", reply_markup=back_keyboard("fuel:list"))
