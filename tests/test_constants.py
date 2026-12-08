"""Тесты объявления констант и подстановки их значений."""

import pytest

from errors import TranslationError
from translator import translate

SECOND_LINE = 2


def test_number_constant():
    """Константа-число подставляется в словарь."""
    text = "PORT = 8080.0\n[ SERVER_PORT => {PORT} ]"
    assert translate(text) == {"SERVER_PORT": 8080.0}


def test_dictionary_constant():
    """Константой может быть словарь."""
    text = "DB = [ HOST_ID => 1.0, POOL => 10.0 ]\n[ MAIN => {DB} ]"
    assert translate(text) == {"MAIN": {"HOST_ID": 1.0, "POOL": 10.0}}


def test_constant_as_whole_config():
    """Итоговым значением может быть подстановка константы."""
    assert translate("X = [ A => 1.0 ]\n{X}") == {"A": 1.0}


def test_constant_from_constant():
    """Константа может ссылаться на объявленную ранее."""
    text = "A = 1.5\nB = {A}\nC = [ INNER => {B} ]\n[ RESULT => {C} ]"
    assert translate(text) == {"RESULT": {"INNER": 1.5}}


def test_constant_used_several_times():
    """Одну константу можно подставить несколько раз."""
    text = "T = .5\n[ A => {T}, B => [ C => {T} ] ]"
    assert translate(text) == {"A": 0.5, "B": {"C": 0.5}}


def test_reference_in_nested_dictionary_constant():
    """Подстановка внутри словаря, который сам объявлен константой."""
    text = "X = 2.0\nD = [ A => [ B => {X} ] ]\n{D}"
    assert translate(text) == {"A": {"B": 2.0}}


def test_constants_with_comments():
    """Комментарии допустимы между объявлениями."""
    text = "A = 1.0\n(comment\nпояснение\n)\nB = 2.0\n[ S => {B} ]"
    assert translate(text) == {"S": 2.0}


def test_unknown_constant():
    """Использование необъявленной константы — ошибка с позицией."""
    with pytest.raises(TranslationError) as info:
        translate("A = 1.0\n[ X => {B} ]")
    assert info.value.line == SECOND_LINE
    assert "неизвестная константа B" in info.value.message


def test_constant_used_before_declaration():
    """Константу нельзя использовать до объявления."""
    with pytest.raises(TranslationError):
        translate("A = {B}\nB = 1.0\n{A}")


def test_self_reference():
    """Константа не может ссылаться сама на себя."""
    with pytest.raises(TranslationError):
        translate("A = {A}\n{A}")


def test_redeclaration():
    """Повторное объявление константы — ошибка."""
    with pytest.raises(TranslationError) as info:
        translate("A = 1.0\nA = 2.0\n{A}")
    assert info.value.line == SECOND_LINE
    assert "уже объявлена" in info.value.message


def test_declarations_without_value():
    """После объявлений обязательно итоговое значение."""
    with pytest.raises(TranslationError) as info:
        translate("A = 1.0\nB = 2.0")
    assert "неожиданный конец текста" in info.value.message


def test_declaration_inside_dictionary():
    """Объявлять константы внутри словаря нельзя."""
    with pytest.raises(TranslationError):
        translate("[ A = 1.0 ]")


def test_bare_name_is_not_value():
    """Имя без фигурных скобок не является значением."""
    with pytest.raises(TranslationError):
        translate("A = 1.0\n[ X => A ]")
