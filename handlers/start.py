"""Обработчики команд /start и главного меню."""

from keyboards.menu import main_menu


WELCOME_TEXT = (
    "👋 Привет! Я Telegram-бот «Заметки».\n\n"
    "Я помогу тебе создавать, смотреть, редактировать и удалять заметки.\n"
    "Выбери действие в меню ниже 👇"
)


def register_start_handlers(bot) -> None:
    """Регистрирует стартовые обработчики."""

    @bot.message_handler(commands=["start"])
    def start_command(message):
        bot.send_message(
            message.chat.id,
            WELCOME_TEXT,
            reply_markup=main_menu(),
        )
