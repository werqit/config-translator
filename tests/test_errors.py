"""Тесты форматирования сообщений об ошибках."""

from errors import TranslationError


def test_message_with_position():
    """Сообщение содержит строку и столбец, если они известны."""
    error = TranslationError("неизвестная константа X", 3, 7)
    assert str(error) == (
        "Ошибка (строка 3, столбец 7): неизвестная константа X"
    )


def test_message_without_position():
    """Без позиции выводится только текст ошибки."""
    error = TranslationError("пустой ввод")
    assert str(error) == "Ошибка: пустой ввод"
