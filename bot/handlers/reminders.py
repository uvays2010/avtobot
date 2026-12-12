from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton

from database.engine import SessionFactory
from database.repositories.repository import Repository
from database.models import Reminder
from bot.states.forms import ReminderForm
from bot.keyboards.menus import back_keyboard
from utils.validators import parse_date, parse_float
from utils.formatters import date

router = Router()
TYPES = ["Moy almashtirish", "Texnik ko‘rik", "Sug‘urta muddati", "Shina almashtirish", "Akkumulyator tekshiruvi", "Shaxsiy eslatma"]


@router.callback_query(F.data == "reminder:list")
async def reminder_list(callback: CallbackQuery):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        records = await repo.records(Reminder, user)
    text = "<b>📅 Eslatmalar</b>"
    if records:
        text += "\n" + "\n".join(f"• {r.title} — {date(r.due_date)}" for r in records[:10])
    else:
        text += "\nEslatmalar yo‘q."
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Eslatma qo‘shish", callback_data="reminder:add")],
        [InlineKeyboardButton(text="⬅️ Bosh menyu", callback_data="menu:main")],
    ])
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data == "reminder:add")
async def reminder_add(callback: CallbackQuery, state: FSMContext):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        vehicles = await repo.vehicles(user)
    if not vehicles:
        await callback.answer("Avval avtomobil qo‘shing", show_alert=True)
        return
    await state.clear()
    await state.set_state(ReminderForm.vehicle)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{v.brand} {v.model}", callback_data=f"remvehicle:{v.id}")] for v in vehicles
    ] + [[InlineKeyboardButton(text="Bekor qilish", callback_data="cancel")]])
    await callback.message.edit_text("Avtomobilni tanlang:", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("remvehicle:"))
async def reminder_vehicle(callback: CallbackQuery, state: FSMContext):
    await state.update_data(vehicle_id=int(callback.data.rsplit(":", 1)[1]))
    await state.set_state(ReminderForm.reminder_type)
    rows = [[InlineKeyboardButton(text=t, callback_data=f"remtype:{i}")] for i, t in enumerate(TYPES)]
    await callback.message.edit_text("Eslatma turi:", reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await callback.answer()


@router.callback_query(F.data.startswith("remtype:"))
async def reminder_type(callback: CallbackQuery, state: FSMContext):
    index = int(callback.data.rsplit(":", 1)[1])
    await state.update_data(reminder_type=TYPES[index])
    await state.set_state(ReminderForm.title)
    await callback.message.edit_text("Eslatma nomini kiriting:", reply_markup=back_keyboard())
    await callback.answer()


@router.message(ReminderForm.title)
async def reminder_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text.strip())
    await state.set_state(ReminderForm.date)
    await message.answer("Sana: <b>DD.MM.YYYY</b> yoki <b>-</b>:", reply_markup=back_keyboard())


@router.message(ReminderForm.date)
async def reminder_date(message: Message, state: FSMContext):
    try:
        due_date = None if message.text.strip() == "-" else parse_date(message.text)
    except ValueError:
        await message.answer("Sana noto‘g‘ri.")
        return
    await state.update_data(due_date=due_date)
    await state.set_state(ReminderForm.mileage)
    await message.answer("Kilometr chegarasi yoki <b>-</b>:", reply_markup=back_keyboard())


@router.message(ReminderForm.mileage)
async def reminder_mileage(message: Message, state: FSMContext):
    try:
        km = None if message.text.strip() == "-" else parse_float(message.text, 0)
    except ValueError:
        await message.answer("Kilometraj noto‘g‘ri.")
        return
    data = await state.get_data()
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(message.from_user.id)
        await repo.add_reminder(user, data["vehicle_id"], title=data["title"], reminder_type=data["reminder_type"], due_date=data["due_date"], due_mileage=km)
    await state.clear()
    await message.answer("✅ Eslatma qo‘shildi.", reply_markup=back_keyboard("reminder:list"))
