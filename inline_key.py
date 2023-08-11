from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

inline_menu = InlineKeyboardMarkup(row_width=2)
inline_menu.add(InlineKeyboardButton(text="Информация", callback_data='info'),
                InlineKeyboardButton(text="Оставить заявку", callback_data='create'))

