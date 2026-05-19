"""Обработчики помощи."""

from keyboards.menu import BTN_HELP, main_menu


HELP_TEXT = (
    "ℹ️ Помощь по боту\n\n"
    "📌 Команды:\n"
    "/start — запустить бота и открыть главное меню\n"
    "/help — показать помощь\n\n"
    "🧩 Возможности:\n"
    "📄 Список заметок — показать все заметки\n"
    "➕ Создать заметку — добавить новую заметку\n"
    "✏️ Редактировать — изменить название или текст заметки\n"
    "❌ Удалить заметку — удалить выбранную заметку\n\n"
    "💾 Все данные сохраняются в файле notes.json."
)


def register_help_handlers(bot) -> None:
    """Регистрирует обработчики помощи."""

    @bot.message_handler(commands=["help"])
    def help_command(message):
        bot.send_message(message.chat.id, HELP_TEXT, reply_markup=main_menu())

    @bot.message_handler(func=lambda message: message.text == BTN_HELP)
    def help_button(message):
        bot.send_message(message.chat.id, HELP_TEXT, reply_markup=main_menu())
