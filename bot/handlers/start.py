from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from aiogram.enums import ChatType

from config import ADMIN_IDS
from database.engine import SessionFactory
from database.repositories.repository import Repository
from bot.keyboards.menus import main_reply_keyboard, main_inline_keyboard

router = Router()


async def ensure_user(message: Message):
    async with SessionFactory() as session:
        repo = Repository(session)
        return await repo.get_or_create_user(
            message.from_user.id,
            message.from_user.first_name or "",
            message.from_user.last_name or "",
            message.from_user.username,
        )


@router.message(CommandStart())
async def command_start(message: Message, state: FSMContext):
    await state.clear()
    await ensure_user(message)
    is_admin = message.from_user.id in ADMIN_IDS
    text = (
        "<b>🚘 AVTOBOT</b>\n"
        "Avtomobilingizni, xarajatlaringizni va texnik xizmatlaringizni bir joyda boshqaring."
    )
    await message.answer(text, reply_markup=main_reply_keyboard())
    await message.answer("Quyidagi bo‘limlardan birini tanlang:", reply_markup=main_inline_keyboard(is_admin))


@router.message(Command("id"))
async def command_id(message: Message):
    await message.answer(f"Sizning Telegram ID: <code>{message.from_user.id}</code>")


@router.callback_query(F.data == "menu:main")
async def menu_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await ensure_user(callback.message)
    await callback.message.edit_text(
        "<b>🏠 AVTOBOT bosh menyusi</b>",
        reply_markup=main_inline_keyboard(callback.from_user.id in ADMIN_IDS),
    )
    await callback.answer()


@router.callback_query(F.data == "cancel")
async def cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Amal bekor qilindi.", reply_markup=main_inline_keyboard(callback.from_user.id in ADMIN_IDS))
    await callback.answer()


@router.callback_query(F.data == "profile:main")
async def profile(callback: CallbackQuery):
    async with SessionFactory() as session:
        repo = Repository(session)
        user = await repo.get_or_create_user(callback.from_user.id, callback.from_user.first_name or "", callback.from_user.last_name or "", callback.from_user.username)
        vehicles = await repo.vehicles(user)
    name = " ".join(part for part in (user.first_name, user.last_name) if part) or "Kiritilmagan"
    await callback.message.edit_text(
        "<b>👤 Profil</b>\n"
        f"Ism: {name}\n"
        f"Username: @{user.username if user.username else 'yo‘q'}\n"
        f"Telegram ID: <code>{user.telegram_id}</code>\n"
        f"Avtomobillar: {len(vehicles)} ta\n"
        f"Ro‘yxatdan o‘tgan: {user.created_at.strftime('%d.%m.%Y')}",
        reply_markup=main_inline_keyboard(callback.from_user.id in ADMIN_IDS),
    )
    await callback.answer()


@router.message(F.text.in_({"🚘 Mening avtomobillarim", "➕ Avtomobil qo‘shish", "⛽ Yoqilg‘i hisobi", "🔧 Texnik xizmat", "💰 Xarajatlar", "📅 Eslatmalar", "📊 Statistika", "🛠 Avtoservislar", "👥 Chatga qo‘shilish", "⚙️ Sozlamalar"}))
async def reply_menu(message: Message):
    mapping = {
        "🚘 Mening avtomobillarim": ("🚘 Avtomobillarim", "vehicles:list"),
        "➕ Avtomobil qo‘shish": ("➕ Avtomobil qo‘shish", "vehicle:add"),
        "⛽ Yoqilg‘i hisobi": ("⛽ Yoqilg‘i tarixi", "fuel:list"),
        "🔧 Texnik xizmat": ("🔧 Texnik xizmatlar", "maintenance:list"),
        "💰 Xarajatlar": ("💰 Xarajatlar", "expense:list"),
        "📅 Eslatmalar": ("📅 Eslatmalar", "reminder:list"),
        "📊 Statistika": ("📊 Statistika", "stats:main"),
        "🛠 Avtoservislar": ("🛠 Avtoservislar", "service:list"),
        "👥 Chatga qo‘shilish": ("👥 Chatga qo‘shilish", "community:open"),
        "⚙️ Sozlamalar": ("⚙️ Profil", "profile:main"),
    }
    title, callback_data = mapping[message.text]
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    if callback_data == "community:open":
        await message.answer(
            "<b>👥 AVTOBOT hamjamiyati</b>",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="Chatga qo‘shilish", url="https://t.me/uvays_chat")],
                [InlineKeyboardButton(text="⬅️ Bosh menyu", callback_data="menu:main")],
            ]),
        )
        return

    await message.answer(
        f"<b>{title}</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=title, callback_data=callback_data)],
            [InlineKeyboardButton(text="⬅️ Bosh menyu", callback_data="menu:main")],
        ]),
    )
