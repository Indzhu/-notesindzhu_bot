"""Функции для работы с JSON-хранилищем заметок."""

import json
import os
from datetime import datetime

from config import NOTES_FILE


def ensure_file_exists() -> None:
    """Создаёт JSON-файл, если он отсутствует."""
    if not os.path.exists(NOTES_FILE):
        save_notes({"notes": []})


def load_notes() -> dict:
    """Загружает заметки из JSON-файла."""
    ensure_file_exists()

    try:
        with open(NOTES_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError:
        data = {"notes": []}
        save_notes(data)

    if "notes" not in data or not isinstance(data["notes"], list):
        data = {"notes": []}
        save_notes(data)

    return data


def save_notes(data: dict) -> None:
    """Сохраняет заметки в JSON-файл."""
    with open(NOTES_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def get_next_id(notes: list[dict]) -> int:
    """Возвращает следующий ID для новой заметки."""
    if not notes:
        return 1
    return max(note.get("id", 0) for note in notes) + 1


def add_note(title: str, text: str) -> dict:
    """Добавляет новую заметку и возвращает её."""
    data = load_notes()
    notes = data["notes"]

    note = {
        "id": get_next_id(notes),
        "title": title.strip(),
        "text": text.strip(),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }

    notes.append(note)
    save_notes(data)
    return note


def get_all_notes() -> list[dict]:
    """Возвращает список всех заметок."""
    return load_notes()["notes"]


def get_note_by_id(note_id: int) -> dict | None:
    """Ищет заметку по ID."""
    notes = get_all_notes()
    for note in notes:
        if note.get("id") == note_id:
            return note
    return None


def delete_note(note_id: int) -> bool:
    """Удаляет заметку по ID."""
    data = load_notes()
    notes = data["notes"]
    new_notes = [note for note in notes if note.get("id") != note_id]

    if len(new_notes) == len(notes):
        return False

    data["notes"] = new_notes
    save_notes(data)
    return True


def edit_note(note_id: int, new_title: str | None = None, new_text: str | None = None) -> bool:
    """Редактирует название и/или текст заметки."""
    data = load_notes()

    for note in data["notes"]:
        if note.get("id") == note_id:
            if new_title is not None:
                note["title"] = new_title.strip()
            if new_text is not None:
                note["text"] = new_text.strip()
            save_notes(data)
            return True

    return False
