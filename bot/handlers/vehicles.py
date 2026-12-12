from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton

from database.engine import SessionFactory
from database.repositories.repository import Repository
from bot.states.forms import VehicleForm
from bot.keyboards.menus import back_keyboard, vehicle_list_keyboard
from utils.validators import parse_float, parse_int

router = Router()


@router.callback_query(F.data == "vehicles:list")
async def vehicles_list(callback: CallbackQuery):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id, callback.from_user.first_name or "", callback.from_user.last_name or "", callback.from_user.username)
        vehicles = await repo.vehicles(user)
    if not vehicles:
        await callback.message.edit_text("🚘 Hali avtomobil qo‘shilmagan.", reply_markup=back_keyboard())
    else:
        await callback.message.edit_text("<b>🚘 Mening avtomobillarim</b>", reply_markup=vehicle_list_keyboard(vehicles))
    await callback.answer()


@router.callback_query(F.data == "vehicle:add")
async def vehicle_add(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(VehicleForm.brand)
    await callback.message.edit_text("Avtomobil markasini kiriting. Masalan: <b>Chevrolet</b>", reply_markup=back_keyboard())
    await callback.answer()


@router.message(VehicleForm.brand)
async def vehicle_brand(message: Message, state: FSMContext):
    await state.update_data(brand=message.text.strip())
    await state.set_state(VehicleForm.model)
    await message.answer("Modelini kiriting. Masalan: <b>Cobalt</b>", reply_markup=back_keyboard())


@router.message(VehicleForm.model)
async def vehicle_model(message: Message, state: FSMContext):
    await state.update_data(model=message.text.strip())
    await state.set_state(VehicleForm.year)
    await message.answer("Ishlab chiqarilgan yilini kiriting. Masalan: <b>2022</b>", reply_markup=back_keyboard())


@router.message(VehicleForm.year)
async def vehicle_year(message: Message, state: FSMContext):
    try:
        year = parse_int(message.text, 1950, 2100)
    except ValueError:
        await message.answer("Yil noto‘g‘ri. 1950–2100 oralig‘idagi yilni kiriting.")
        return
    await state.update_data(year=year)
    await state.set_state(VehicleForm.engine_volume)
    await message.answer("Dvigatel hajmini kiriting. Masalan: <b>1.5</b>", reply_markup=back_keyboard())


@router.message(VehicleForm.engine_volume)
async def vehicle_engine(message: Message, state: FSMContext):
    try:
        engine = parse_float(message.text, 0.1)
    except ValueError:
        await message.answer("Dvigatel hajmi noto‘g‘ri.")
        return
    await state.update_data(engine_volume=engine)
    await state.set_state(VehicleForm.fuel_type)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Benzin", callback_data="fueltype:Benzin")],
        [InlineKeyboardButton(text="Metan", callback_data="fueltype:Metan"), InlineKeyboardButton(text="Propan", callback_data="fueltype:Propan")],
        [InlineKeyboardButton(text="Dizel", callback_data="fueltype:Dizel"), InlineKeyboardButton(text="Elektr", callback_data="fueltype:Elektr")],
    ])
    await message.answer("Yoqilg‘i turini tanlang:", reply_markup=keyboard)


@router.callback_query(F.data.startswith("fueltype:"))
async def vehicle_fuel(callback: CallbackQuery, state: FSMContext):
    await state.update_data(fuel_type=callback.data.split(":", 1)[1])
    await state.set_state(VehicleForm.plate_number)
    await callback.message.edit_text("Davlat raqamini kiriting. Masalan: <b>01A123BC</b>", reply_markup=back_keyboard())
    await callback.answer()


@router.message(VehicleForm.plate_number)
async def vehicle_plate(message: Message, state: FSMContext):
    await state.update_data(plate_number=message.text.strip().upper())
    await state.set_state(VehicleForm.mileage)
    await message.answer("Hozirgi kilometrajini kiriting. Masalan: <b>45000</b>", reply_markup=back_keyboard())


@router.message(VehicleForm.mileage)
async def vehicle_mileage(message: Message, state: FSMContext):
    try:
        mileage = parse_float(message.text, 0)
    except ValueError:
        await message.answer("Kilometraj noto‘g‘ri.")
        return
    await state.update_data(mileage=mileage)
    await state.set_state(VehicleForm.photo)
    await message.answer("Avtomobil rasmini yuboring yoki <b>0</b> deb yozing:", reply_markup=back_keyboard())


@router.message(VehicleForm.photo)
async def vehicle_photo(message: Message, state: FSMContext):
    photo_id = message.photo[-1].file_id if message.photo else (None if message.text == "0" else None)
    data = await state.get_data()
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(message.from_user.id, message.from_user.first_name or "", message.from_user.last_name or "", message.from_user.username)
        vehicle = await repo.add_vehicle(user, photo_file_id=photo_id, **data)
    await state.clear()
    await message.answer(
        f"✅ Avtomobil qo‘shildi: <b>{vehicle.brand} {vehicle.model}</b>",
        reply_markup=back_keyboard("vehicles:list"),
    )


@router.callback_query(F.data.startswith("vehicle:view:"))
async def vehicle_view(callback: CallbackQuery):
    vehicle_id = int(callback.data.rsplit(":", 1)[1])
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id, callback.from_user.first_name or "", callback.from_user.last_name or "", callback.from_user.username)
        vehicle = await repo.vehicle(user, vehicle_id)
    if not vehicle:
        await callback.answer("Avtomobil topilmadi", show_alert=True)
        return
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ Asosiy qilish", callback_data=f"vehicle:primary:{vehicle.id}")],
        [InlineKeyboardButton(text="🗑 O‘chirish", callback_data=f"vehicle:delete:{vehicle.id}")],
        [InlineKeyboardButton(text="⬅️ Ro‘yxat", callback_data="vehicles:list")],
    ])
    await callback.message.edit_text(
        f"<b>🚘 {vehicle.brand} {vehicle.model}</b>\n"
        f"Yil: {vehicle.year}\nDvigatel: {vehicle.engine_volume} L\nYoqilg‘i: {vehicle.fuel_type}\n"
        f"Raqami: {vehicle.plate_number}\nKilometraj: {vehicle.mileage:,.0f} km",
        reply_markup=keyboard,
    )
    await callback.answer()


@router.callback_query(F.data.startswith("vehicle:primary:"))
async def vehicle_primary(callback: CallbackQuery):
    vehicle_id = int(callback.data.rsplit(":", 1)[1])
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        await repo.set_primary(user, vehicle_id)
    await callback.answer("Asosiy avtomobil tanlandi", show_alert=True)


@router.callback_query(F.data.startswith("vehicle:delete:"))
async def vehicle_delete_confirm(callback: CallbackQuery):
    vehicle_id = int(callback.data.rsplit(":", 1)[1])
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Ha, o‘chirish", callback_data=f"vehicle:confirmdelete:{vehicle_id}")],
        [InlineKeyboardButton(text="Bekor qilish", callback_data="vehicles:list")],
    ])
    await callback.message.edit_text("Avtomobilni o‘chirishni tasdiqlaysizmi? Barcha bog‘liq yozuvlar ham o‘chiriladi.", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("vehicle:confirmdelete:"))
async def vehicle_delete(callback: CallbackQuery):
    vehicle_id = int(callback.data.rsplit(":", 1)[1])
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        await repo.delete_vehicle(user, vehicle_id)
    await callback.answer("Avtomobil o‘chirildi", show_alert=True)
