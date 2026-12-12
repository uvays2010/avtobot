from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton

from database.engine import SessionFactory
from database.repositories.repository import Repository
from database.models import Expense
from bot.states.forms import ExpenseForm
from bot.keyboards.menus import back_keyboard
from utils.validators import parse_float, parse_date
from utils.formatters import money, date

router = Router()
CATEGORIES = ["Yoqilg‘i", "Ta'mirlash", "Ehtiyot qismlar", "Avtomobil yuvish", "Sug‘urta", "Soliq", "Avtoservis", "Boshqa xarajatlar"]


@router.callback_query(F.data == "expense:list")
async def expense_list(callback: CallbackQuery):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        records = await repo.records(Expense, user)
    text = "<b>💰 Xarajatlar</b>"
    if records:
        text += "\n" + "\n".join(f"• {date(r.date)} — {r.category} — {money(r.amount)}" for r in records[:10])
    else:
        text += "\nYozuvlar yo‘q."
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Xarajat qo‘shish", callback_data="expense:add")],
        [InlineKeyboardButton(text="⬅️ Bosh menyu", callback_data="menu:main")],
    ])
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data == "expense:add")
async def expense_add(callback: CallbackQuery, state: FSMContext):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        vehicles = await repo.vehicles(user)
    if not vehicles:
        await callback.answer("Avval avtomobil qo‘shing", show_alert=True)
        return
    await state.clear()
    await state.set_state(ExpenseForm.vehicle)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{v.brand} {v.model}", callback_data=f"expvehicle:{v.id}")] for v in vehicles
    ] + [[InlineKeyboardButton(text="Bekor qilish", callback_data="cancel")]])
    await callback.message.edit_text("Avtomobilni tanlang:", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("expvehicle:"))
async def expense_vehicle(callback: CallbackQuery, state: FSMContext):
    await state.update_data(vehicle_id=int(callback.data.rsplit(":", 1)[1]))
    await state.set_state(ExpenseForm.category)
    rows = [[InlineKeyboardButton(text=c, callback_data=f"expcat:{i}")] for i, c in enumerate(CATEGORIES)]
    await callback.message.edit_text("Kategoriya:", reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await callback.answer()


@router.callback_query(F.data.startswith("expcat:"))
async def expense_category(callback: CallbackQuery, state: FSMContext):
    await state.update_data(category=CATEGORIES[int(callback.data.rsplit(":", 1)[1])])
    await state.set_state(ExpenseForm.date)
    await callback.message.edit_text("Sana: <b>DD.MM.YYYY</b>", reply_markup=back_keyboard())
    await callback.answer()


@router.message(ExpenseForm.date)
async def expense_date(message: Message, state: FSMContext):
    try:
        value = parse_date(message.text)
    except ValueError:
        await message.answer("Sana noto‘g‘ri.")
        return
    await state.update_data(date=value)
    await state.set_state(ExpenseForm.amount)
    await message.answer("Xarajat summasi (so‘m):", reply_markup=back_keyboard())


@router.message(ExpenseForm.amount)
async def expense_amount(message: Message, state: FSMContext):
    try:
        amount = parse_float(message.text, 0)
    except ValueError:
        await message.answer("Summa noto‘g‘ri.")
        return
    await state.update_data(amount=amount)
    await state.set_state(ExpenseForm.note)
    await message.answer("Izoh yoki <b>-</b>:", reply_markup=back_keyboard())


@router.message(ExpenseForm.note)
async def expense_note(message: Message, state: FSMContext):
    data = await state.get_data()
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(message.from_user.id)
        record = await repo.add_expense(user, data["vehicle_id"], date=data["date"], category=data["category"], amount=data["amount"], note=message.text.strip())
    await state.clear()
    await message.answer(f"✅ Xarajat qo‘shildi: <b>{money(record.amount)}</b>", reply_markup=back_keyboard("expense:list"))
