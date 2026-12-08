"""Тесты разбора чисел, словарей и многострочных комментариев."""

import pytest

from errors import TranslationError
from translator import translate

SECOND_LINE = 2


@pytest.mark.parametrize(
    "text, expected",
    [
        ("1.5", 1.5),
        (".25", 0.25),
        ("0.0", 0.0),
        ("123.456", 123.456),
    ],
)
def test_numbers(text, expected):
    """Числа вида \\d*\\.\\d+ превращаются в float."""
    assert translate(text) == expected


@pytest.mark.parametrize("text", ["15", "-1.5", "1.", "1e5"])
def test_invalid_numbers(text):
    """Записи, не подходящие под \\d*\\.\\d+, — синтаксическая ошибка."""
    with pytest.raises(TranslationError):
        translate(text)


def test_empty_dictionary():
    """Пустой словарь допустим."""
    assert translate("[ ]") == {}


def test_dictionary():
    """Элементы словаря разделяются запятыми."""
    text = "[ PORT => 80.0, TIMEOUT => .5 ]"
    assert translate(text) == {"PORT": 80.0, "TIMEOUT": 0.5}


def test_dictionary_multiline_with_trailing_comma():
    """Словарь можно писать в несколько строк с запятой в конце."""
    text = "[\n  A => 1.0,\n  B => 2.0,\n]"
    assert translate(text) == {"A": 1.0, "B": 2.0}


def test_nested_dictionaries():
    """Словари могут быть вложены на любую глубину."""
    text = "[ A => [ B => [ C => 1.0 ] ], D => [ ] ]"
    assert translate(text) == {"A": {"B": {"C": 1.0}}, "D": {}}


def test_dictionary_keeps_order():
    """Порядок ключей сохраняется."""
    result = translate("[ Z => 1.0, A => 2.0, M => 3.0 ]")
    assert list(result) == ["Z", "A", "M"]


@pytest.mark.parametrize("name", ["A", "_x", "Port_2", "_", "HTTP"])
def test_valid_names(name):
    """Имена соответствуют [_A-Z][_a-zA-Z0-9]*."""
    assert translate(f"[ {name} => 1.0 ]") == {name: 1.0}


@pytest.mark.parametrize("name", ["port", "1A", "A-B"])
def test_invalid_names(name):
    """Имя с маленькой буквы, цифры или с дефисом — ошибка."""
    with pytest.raises(TranslationError):
        translate(f"[ {name} => 1.0 ]")


def test_duplicate_key():
    """Повтор ключа в одном словаре — ошибка с позицией ключа."""
    with pytest.raises(TranslationError) as info:
        translate("[ A => 1.0,\n  A => 2.0 ]")
    assert info.value.line == SECOND_LINE
    assert "повторяется" in info.value.message


def test_same_key_in_different_dictionaries():
    """Одинаковые ключи в разных словарях допустимы."""
    text = "[ A => [ A => 1.0 ], B => [ A => 2.0 ] ]"
    assert translate(text) == {"A": {"A": 1.0}, "B": {"A": 2.0}}


def test_multiline_comment():
    """Многострочный комментарий (comment ... ) игнорируется."""
    text = "(comment\nЭто многострочный\nкомментарий\n)\n[ A => 1.0 ]"
    assert translate(text) == {"A": 1.0}


def test_comment_inside_dictionary():
    """Комментарий можно поставить между элементами словаря."""
    text = "[ A => 1.0, (comment\nпояснение\n) B => 2.0 ]"
    assert translate(text) == {"A": 1.0, "B": 2.0}


def test_unclosed_comment():
    """Незакрытый комментарий — синтаксическая ошибка."""
    with pytest.raises(TranslationError):
        translate("(comment\nбез конца\n[ A => 1.0 ]")
