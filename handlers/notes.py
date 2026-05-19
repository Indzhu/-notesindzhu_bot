"""Обработчики создания, просмотра, удаления и редактирования заметок."""

from telebot.types import ReplyKeyboardMarkup, KeyboardButton

from keyboards.menu import (
    BTN_CANCEL,
    BTN_CREATE,
    BTN_DELETE,
    BTN_EDIT,
    BTN_LIST,
    cancel_menu,
    main_menu,
)
from utils.json_manager import (
    add_note,
    delete_note,
    edit_note,
    get_all_notes,
    get_note_by_id,
)

user_states = {}


STATE_CREATE_TITLE = "create_title"
STATE_CREATE_TEXT = "create_text"
STATE_VIEW_SELECT = "view_select"
STATE_DELETE_SELECT = "delete_select"
STATE_DELETE_CONFIRM = "delete_confirm"
STATE_EDIT_SELECT = "edit_select"
STATE_EDIT_FIELD = "edit_field"
STATE_EDIT_TITLE = "edit_title"
STATE_EDIT_TEXT = "edit_text"


def reset_state(user_id: int) -> None:
    """Сбрасывает состояние пользователя."""
    user_states.pop(user_id, None)


def get_state(user_id: int) -> dict:
    """Возвращает состояние пользователя."""
    return user_states.get(user_id, {})


def set_state(user_id: int, state: str, **kwargs) -> None:
    """Устанавливает состояние пользователя."""
    user_states[user_id] = {"state": state, **kwargs}


def format_note(note: dict) -> str:
    """Форматирует заметку для вывода."""
    created_at = note.get("created_at", "Дата не указана")
    try:
        date_part = created_at.split()[0]
        year, month, day = date_part.split("-")
        created_at = f"{day}.{month}.{year}"
    except ValueError:
        pass

    return (
        f"📌 {note.get('title', 'Без названия')}\n\n"
        f"{note.get('text', '')}\n\n"
        f"📅 Дата: {created_at}"
    )


def notes_keyboard(action: str) -> ReplyKeyboardMarkup:
    """Создаёт клавиатуру со списком заметок."""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    notes = get_all_notes()

    for note in notes:
        keyboard.add(KeyboardButton(f"{note['id']}. {note['title']}"))

    keyboard.add(KeyboardButton(BTN_CANCEL))
    return keyboard


def edit_field_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура выбора поля для редактирования."""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    keyboard.add(
        KeyboardButton("📝 Изменить название"),
        KeyboardButton("📄 Изменить текст"),
        KeyboardButton(BTN_CANCEL),
    )
    return keyboard


def confirm_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура подтверждения удаления."""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        KeyboardButton("✅ Да, удалить"),
        KeyboardButton("❌ Нет, отменить"),
    )
    return keyboard


def extract_note_id(text: str) -> int | None:
    """Извлекает ID заметки из текста кнопки."""
    if not text:
        return None

    number_part = text.split(".", maxsplit=1)[0]
    if not number_part.isdigit():
        return None

    return int(number_part)


def has_notes(chat_id: int, bot) -> bool:
    """Проверяет наличие заметок."""
    if get_all_notes():
        return True

    bot.send_message(
        chat_id,
        "📭 У вас пока нет заметок. Сначала создайте новую заметку.",
        reply_markup=main_menu(),
    )
    return False


def register_notes_handlers(bot) -> None:
    """Регистрирует обработчики заметок."""

    @bot.message_handler(func=lambda message: message.text == BTN_CANCEL)
    def cancel_action(message):
        reset_state(message.from_user.id)
        bot.send_message(
            message.chat.id,
            "🔙 Действие отменено. Вы вернулись в главное меню.",
            reply_markup=main_menu(),
        )

    @bot.message_handler(func=lambda message: message.text == BTN_CREATE)
    def create_note_start(message):
        set_state(message.from_user.id, STATE_CREATE_TITLE)
        bot.send_message(
            message.chat.id,
            "➕ Создание заметки\n\nВведите название заметки:",
            reply_markup=cancel_menu(),
        )

    @bot.message_handler(func=lambda message: message.text == BTN_LIST)
    def list_notes(message):
        if not has_notes(message.chat.id, bot):
            return

        set_state(message.from_user.id, STATE_VIEW_SELECT)
        bot.send_message(
            message.chat.id,
            "📄 Выберите заметку, чтобы посмотреть её содержимое:",
            reply_markup=notes_keyboard("view"),
        )

    @bot.message_handler(func=lambda message: message.text == BTN_DELETE)
    def delete_note_start(message):
        if not has_notes(message.chat.id, bot):
            return

        set_state(message.from_user.id, STATE_DELETE_SELECT)
        bot.send_message(
            message.chat.id,
            "❌ Выберите заметку для удаления:",
            reply_markup=notes_keyboard("delete"),
        )

    @bot.message_handler(func=lambda message: message.text == BTN_EDIT)
    def edit_note_start(message):
        if not has_notes(message.chat.id, bot):
            return

        set_state(message.from_user.id, STATE_EDIT_SELECT)
        bot.send_message(
            message.chat.id,
            "✏️ Выберите заметку для редактирования:",
            reply_markup=notes_keyboard("edit"),
        )

    @bot.message_handler(content_types=["text"])
    def process_text(message):
        user_id = message.from_user.id
        chat_id = message.chat.id
        text = message.text.strip()
        state_data = get_state(user_id)
        state = state_data.get("state")

        if not state:
            bot.send_message(
                chat_id,
                "🙂 Выберите действие в меню или используйте /help.",
                reply_markup=main_menu(),
            )
            return

        if state == STATE_CREATE_TITLE:
            if not text:
                bot.send_message(chat_id, "⚠️ Название не может быть пустым.")
                return

            set_state(user_id, STATE_CREATE_TEXT, title=text)
            bot.send_message(
                chat_id,
                "📝 Теперь введите текст заметки:",
                reply_markup=cancel_menu(),
            )
            return

        if state == STATE_CREATE_TEXT:
            if not text:
                bot.send_message(chat_id, "⚠️ Текст заметки не может быть пустым.")
                return

            note = add_note(state_data["title"], text)
            reset_state(user_id)
            bot.send_message(
                chat_id,
                f"✅ Заметка «{note['title']}» успешно создана!",
                reply_markup=main_menu(),
            )
            return

        if state == STATE_VIEW_SELECT:
            note_id = extract_note_id(text)
            note = get_note_by_id(note_id) if note_id else None

            if not note:
                bot.send_message(chat_id, "⚠️ Выберите заметку из списка кнопок.")
                return

            reset_state(user_id)
            bot.send_message(chat_id, format_note(note), reply_markup=main_menu())
            return

        if state == STATE_DELETE_SELECT:
            note_id = extract_note_id(text)
            note = get_note_by_id(note_id) if note_id else None

            if not note:
                bot.send_message(chat_id, "⚠️ Выберите заметку из списка кнопок.")
                return

            set_state(user_id, STATE_DELETE_CONFIRM, note_id=note_id)
            bot.send_message(
                chat_id,
                f"❓ Вы точно хотите удалить заметку «{note['title']}»?",
                reply_markup=confirm_keyboard(),
            )
            return

        if state == STATE_DELETE_CONFIRM:
            note_id = state_data["note_id"]

            if text == "✅ Да, удалить":
                success = delete_note(note_id)
                reset_state(user_id)
                answer = "✅ Заметка удалена." if success else "⚠️ Заметка не найдена."
                bot.send_message(chat_id, answer, reply_markup=main_menu())
                return

            if text == "❌ Нет, отменить":
                reset_state(user_id)
                bot.send_message(chat_id, "🔙 Удаление отменено.", reply_markup=main_menu())
                return

            bot.send_message(chat_id, "⚠️ Подтвердите удаление кнопкой ниже.")
            return

        if state == STATE_EDIT_SELECT:
            note_id = extract_note_id(text)
            note = get_note_by_id(note_id) if note_id else None

            if not note:
                bot.send_message(chat_id, "⚠️ Выберите заметку из списка кнопок.")
                return

            set_state(user_id, STATE_EDIT_FIELD, note_id=note_id)
            bot.send_message(
                chat_id,
                f"✏️ Что изменить в заметке «{note['title']}»?",
                reply_markup=edit_field_keyboard(),
            )
            return

        if state == STATE_EDIT_FIELD:
            note_id = state_data["note_id"]

            if text == "📝 Изменить название":
                set_state(user_id, STATE_EDIT_TITLE, note_id=note_id)
                bot.send_message(chat_id, "📝 Введите новое название:", reply_markup=cancel_menu())
                return

            if text == "📄 Изменить текст":
                set_state(user_id, STATE_EDIT_TEXT, note_id=note_id)
                bot.send_message(chat_id, "📄 Введите новый текст заметки:", reply_markup=cancel_menu())
                return

            bot.send_message(chat_id, "⚠️ Выберите действие кнопкой ниже.")
            return

        if state == STATE_EDIT_TITLE:
            if not text:
                bot.send_message(chat_id, "⚠️ Название не может быть пустым.")
                return

            edit_note(state_data["note_id"], new_title=text)
            reset_state(user_id)
            bot.send_message(chat_id, "✅ Название заметки изменено.", reply_markup=main_menu())
            return

        if state == STATE_EDIT_TEXT:
            if not text:
                bot.send_message(chat_id, "⚠️ Текст не может быть пустым.")
                return

            edit_note(state_data["note_id"], new_text=text)
            reset_state(user_id)
            bot.send_message(chat_id, "✅ Текст заметки изменён.", reply_markup=main_menu())
            return
