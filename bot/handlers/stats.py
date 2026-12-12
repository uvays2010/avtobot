from aiogram import F, Router
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile

from database.engine import SessionFactory
from database.repositories.repository import Repository
from database.models import FuelRecord, MaintenanceRecord, Expense
from services.calculations import get_period_totals
from services.reports import create_pdf_report
from utils.formatters import money

router = Router()


@router.callback_query(F.data == "stats:main")
async def stats_main(callback: CallbackQuery):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        totals = await get_period_totals(session, user.id)
        fuel = await repo.records(FuelRecord, user)
        maintenance = await repo.records(MaintenanceRecord, user)
        expenses = await repo.records(Expense, user)
    total = sum(r.total_price for r in fuel) + sum(r.price for r in maintenance) + sum(r.amount for r in expenses)
    text = (
        "<b>📊 Statistika</b>\n"
        f"Bugungi xarajat: <b>{money(totals['today'])}</b>\n"
        f"Haftalik xarajat: <b>{money(totals['week'])}</b>\n"
        f"Oylik xarajat: <b>{money(totals['month'])}</b>\n"
        f"Yillik xarajat: <b>{money(totals['year'])}</b>\n"
        f"Umumiy: <b>{money(total)}</b>"
    )
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📄 PDF hisobot", callback_data="stats:pdf")],
        [InlineKeyboardButton(text="⬅️ Bosh menyu", callback_data="menu:main")],
    ])
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data == "stats:pdf")
async def stats_pdf(callback: CallbackQuery):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id)
        totals = await get_period_totals(session, user.id)
    filename = f"avtobot_{callback.from_user.id}.pdf"
    path = create_pdf_report(
        "AVTOBOT - Xarajatlar hisoboti",
        [f"Bugun: {money(totals['today'])}", f"Hafta: {money(totals['week'])}", f"Oy: {money(totals['month'])}", f"Yil: {money(totals['year'])}"],
        filename,
    )
    await callback.message.answer_document(FSInputFile(path), caption="📄 AVTOBOT PDF hisoboti")
    await callback.answer()
