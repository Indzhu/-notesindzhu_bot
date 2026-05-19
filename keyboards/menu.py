"""Клавиатуры для Telegram-бота."""

from telebot.types import ReplyKeyboardMarkup, KeyboardButton


BTN_LIST = "📄 Список заметок"
BTN_CREATE = "➕ Создать заметку"
BTN_EDIT = "✏️ Редактировать"
BTN_DELETE = "❌ Удалить заметку"
BTN_HELP = "ℹ️ Помощь"
BTN_CANCEL = "🔙 Отмена"


def main_menu() -> ReplyKeyboardMarkup:
    """Возвращает главное меню бота."""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        KeyboardButton(BTN_LIST),
        KeyboardButton(BTN_CREATE),
        KeyboardButton(BTN_EDIT),
        KeyboardButton(BTN_DELETE),
        KeyboardButton(BTN_HELP),
    )
    return keyboard


def cancel_menu() -> ReplyKeyboardMarkup:
    """Клавиатура с кнопкой отмены."""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton(BTN_CANCEL))
    return keyboard
