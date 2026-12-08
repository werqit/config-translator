"""Тесты сообщений о синтаксических ошибках."""

import pytest

from errors import TranslationError
from translator import translate

DIGIT_POSITION = (3, 8)


def error_for(text):
    """Вернуть ошибку трансляции для заведомо неверного текста."""
    with pytest.raises(TranslationError) as info:
        translate(text)
    return info.value


def test_empty_input():
    """Пустой ввод — неожиданный конец текста."""
    error = error_for("")
    assert "неожиданный конец текста" in error.message


def test_unexpected_character_position():
    """Позиция недопустимого символа указывается точно."""
    error = error_for("[\n  A => 1.0,\n  B => 2 ]")
    assert (error.line, error.column) == DIGIT_POSITION
    assert "недопустимый символ '2'" in error.message


def test_missing_comma():
    """Пропущенная запятая: сообщается, что ожидалось."""
    error = error_for("[ A => 1.0 B => 2.0 ]")
    assert "неожиданный элемент 'B'" in error.message
    assert "','" in error.message


def test_missing_closing_bracket():
    """Незакрытый словарь — ожидалась ']'."""
    error = error_for("[ A => 1.0")
    assert "неожиданный конец текста" in error.message
    assert "']'" in error.message


def test_extra_text_after_value():
    """После значения конфигурации ничего быть не должно."""
    error = error_for("[ A => 1.0 ] 2.0")
    assert "конец текста" in error.message


def test_missing_arrow():
    """Пропущен оператор => между именем и значением."""
    error = error_for("[ A 1.0 ]")
    assert "'=>'" in error.message
