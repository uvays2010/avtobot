from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton

from config import ADMIN_IDS
from database.engine import SessionFactory
from database.repositories.repository import Repository
from database.models import Vehicle, ServiceCenter
from bot.states.forms import BroadcastForm, ServiceForm
from bot.keyboards.menus import back_keyboard

router = Router()


def is_admin(callback: CallbackQuery) -> bool:
    return callback.from_user.id in ADMIN_IDS


@router.callback_query(F.data == "admin:main")
async def admin_main(callback: CallbackQuery):
    if not is_admin(callback):
        await callback.answer("Ruxsat yo‘q", show_alert=True)
        return
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin:users"), InlineKeyboardButton(text="🚘 Avtomobillar", callback_data="admin:vehicles")],
        [InlineKeyboardButton(text="🛠 Servislar", callback_data="admin:services")],
        [InlineKeyboardButton(text="📢 Xabar yuborish", callback_data="admin:broadcast")],
        [InlineKeyboardButton(text="⬅️ Bosh menyu", callback_data="menu:main")],
    ])
    await callback.message.edit_text("<b>🛡 Administrator paneli</b>", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data == "admin:users")
async def admin_users(callback: CallbackQuery):
    if not is_admin(callback):
        await callback.answer("Ruxsat yo‘q", show_alert=True)
        return
    async with SessionFactory() as session:
        users = await Repository(session).list_users()
    text = f"<b>👥 Foydalanuvchilar</b>\nJami: {len(users)} ta\n"
    text += "\n".join(f"• {u.first_name or 'Ism yo‘q'} (@{u.username or '-'})" for u in users[:20])
    await callback.message.edit_text(text, reply_markup=back_keyboard("admin:main"))
    await callback.answer()


@router.callback_query(F.data == "admin:vehicles")
async def admin_vehicles(callback: CallbackQuery):
    if not is_admin(callback):
        await callback.answer("Ruxsat yo‘q", show_alert=True)
        return
    async with SessionFactory() as session:
        result = await session.execute(__import__("sqlalchemy").select(Vehicle))
        vehicles = list(result.scalars().all())
    await callback.message.edit_text(f"<b>🚘 Avtomobillar</b>\nJami: {len(vehicles)} ta", reply_markup=back_keyboard("admin:main"))
    await callback.answer()


@router.callback_query(F.data == "admin:services")
async def admin_services(callback: CallbackQuery):
    if not is_admin(callback):
        await callback.answer("Ruxsat yo‘q", show_alert=True)
        return
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Yangi servis qo‘shish", callback_data="admin:serviceadd")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin:main")],
    ])
    await callback.message.edit_text("<b>🛠 Servislar boshqaruvi</b>", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data == "admin:serviceadd")
async def admin_service_add(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback):
        await callback.answer("Ruxsat yo‘q", show_alert=True)
        return
    await state.clear()
    await state.set_state(ServiceForm.name)
    await callback.message.edit_text("Servis nomi:", reply_markup=back_keyboard("admin:services"))
    await callback.answer()


@router.message(ServiceForm.name)
async def service_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await state.set_state(ServiceForm.address)
    await message.answer("Manzil:")


@router.message(ServiceForm.address)
async def service_address(message: Message, state: FSMContext):
    await state.update_data(address=message.text.strip())
    await state.set_state(ServiceForm.phone)
    await message.answer("Telefon raqami:")


@router.message(ServiceForm.phone)
async def service_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.text.strip())
    await state.set_state(ServiceForm.services)
    await message.answer("Xizmat turlari:")


@router.message(ServiceForm.services)
async def service_services(message: Message, state: FSMContext):
    await state.update_data(services=message.text.strip())
    await state.set_state(ServiceForm.work_hours)
    await message.answer("Ish vaqti:")


@router.message(ServiceForm.work_hours)
async def service_hours(message: Message, state: FSMContext):
    await state.update_data(work_hours=message.text.strip())
    await state.set_state(ServiceForm.description)
    await message.answer("Tavsif:")


@router.message(ServiceForm.description)
async def service_description(message: Message, state: FSMContext):
    data = await state.get_data()
    async with SessionFactory() as session:
        await Repository(session).add_service(description=message.text.strip(), approved=True, **data)
    await state.clear()
    await message.answer("✅ Avtoservis qo‘shildi va tasdiqlandi.", reply_markup=back_keyboard("admin:main"))


@router.callback_query(F.data == "admin:broadcast")
async def broadcast_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback):
        await callback.answer("Ruxsat yo‘q", show_alert=True)
        return
    await state.clear()
    await state.set_state(BroadcastForm.message)
    await callback.message.edit_text("Barcha foydalanuvchilarga yuboriladigan xabarni kiriting:", reply_markup=back_keyboard("admin:main"))
    await callback.answer()


@router.message(BroadcastForm.message)
async def broadcast_send(message: Message, state: FSMContext, bot):
    if message.from_user.id not in ADMIN_IDS:
        await state.clear()
        return
    async with SessionFactory() as session:
        users = await Repository(session).list_users()
    sent = 0
    for user in users:
        try:
            await bot.send_message(user.telegram_id, f"📢 <b>AVTOBOT xabari</b>\n{message.text}")
            sent += 1
        except Exception:
            pass
    await state.clear()
    await message.answer(f"Xabar {sent} ta foydalanuvchiga yuborildi.", reply_markup=back_keyboard("admin:main"))
