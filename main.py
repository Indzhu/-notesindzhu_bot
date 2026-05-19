import telebot

from config import TOKEN
from handlers.start import register_start_handlers
from handlers.help import register_help_handlers
from handlers.notes import register_notes_handlers


def main():
    if not TOKEN:
        raise ValueError(
            "Укажите токен бота в файле config.py. "
            "Токен можно получить у BotFather."
        )

    bot = telebot.TeleBot(TOKEN)

    register_start_handlers(bot)
    register_help_handlers(bot)
    register_notes_handlers(bot)

    print("Bot is running...")

    bot.infinity_polling()


if __name__ == "__main__":
    main()
