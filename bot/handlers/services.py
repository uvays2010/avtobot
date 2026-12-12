from aiogram import F, Router
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from database.engine import SessionFactory
from database.repositories.repository import Repository

router = Router()


@router.callback_query(F.data == "service:list")
async def service_list(callback: CallbackQuery):
    async with SessionFactory() as session:
        repo = Repository(session)
        services = await repo.approved_services()
    if not services:
        text = "<b>🛠 Avtoservislar</b>\nTasdiqlangan servislar yo‘q."
    else:
        text = "<b>🛠 Avtoservislar</b>\n" + "\n".join(
            f"\n<b>{s.name}</b>\n📍 {s.address}\n☎️ {s.phone}\n🕘 {s.work_hours}" for s in services
        )
    await callback.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Bosh menyu", callback_data="menu:main")]
        ]),
    )
    await callback.answer()
