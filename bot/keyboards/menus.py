from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton


def main_reply_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🚘 Mening avtomobillarim"), KeyboardButton(text="➕ Avtomobil qo‘shish")],
            [KeyboardButton(text="⛽ Yoqilg‘i hisobi"), KeyboardButton(text="🔧 Texnik xizmat")],
            [KeyboardButton(text="💰 Xarajatlar"), KeyboardButton(text="📅 Eslatmalar")],
            [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="🛠 Avtoservislar")],
            [KeyboardButton(text="👥 Chatga qo‘shilish")],
            [KeyboardButton(text="⚙️ Sozlamalar")],
        ],
        resize_keyboard=True,
        is_persistent=True,
    )


def main_inline_keyboard(is_admin: bool = False) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text="🚘 Avtomobillarim", callback_data="vehicles:list")],
        [InlineKeyboardButton(text="➕ Avtomobil qo‘shish", callback_data="vehicle:add")],
        [InlineKeyboardButton(text="⛽ Yoqilg‘i", callback_data="fuel:list"), InlineKeyboardButton(text="🔧 Texnik xizmat", callback_data="maintenance:list")],
        [InlineKeyboardButton(text="💰 Xarajatlar", callback_data="expense:list"), InlineKeyboardButton(text="📅 Eslatmalar", callback_data="reminder:list")],
        [InlineKeyboardButton(text="📊 Statistika", callback_data="stats:main"), InlineKeyboardButton(text="🛠 Avtoservislar", callback_data="service:list")],
        [InlineKeyboardButton(text="👥 Chatga qo‘shilish", url="https://t.me/uvays_chat")],
        [InlineKeyboardButton(text="⚙️ Profil", callback_data="profile:main")],
    ]
    if is_admin:
        rows.append([InlineKeyboardButton(text="🛡 Administrator paneli", callback_data="admin:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def back_keyboard(callback: str = "menu:main") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data=callback)],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel")],
    ])


def vehicle_list_keyboard(vehicles) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text=f"{'⭐ ' if v.is_primary else '🚘 '}{v.brand} {v.model}", callback_data=f"vehicle:view:{v.id}")] for v in vehicles]
    rows.append([InlineKeyboardButton(text="➕ Avtomobil qo‘shish", callback_data="vehicle:add")])
    rows.append([InlineKeyboardButton(text="⬅️ Asosiy menyu", callback_data="menu:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
