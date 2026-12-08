"""Тесты константных выражений в префиксной форме."""

import math

import pytest

from errors import TranslationError
from translator import translate

SECOND_LINE = 2


@pytest.mark.parametrize(
    "text, expected",
    [
        ("{+ 1.5 2.0}", 3.5),
        ("{- 1.0 3.0}", -2.0),
        ("{* 2.5 4.0}", 10.0),
        ("{/ 1.0 4.0}", 0.25),
        ("{abs {- 1.0 3.5}}", 2.5),
        ("{abs 2.0}", 2.0),
        ("{pow 2.0 10.0}", 1024.0),
        ("{pow 9.0 .5}", 3.0),
        ("{pow 2.0 {- 0.0 1.0}}", 0.5),
    ],
)
def test_operations(text, expected):
    """Каждая операция и функция вычисляется правильно."""
    assert translate(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("X = 2.0\n{+ X 1.0}", 3.0),
        ("{- 10.0 4.0}", 6.0),
        ("{/ 10.0 4.0}", 2.5),
        ("{pow 3.0 2.0}", 9.0),
    ],
)
def test_example_and_operand_order(text, expected):
    """Пример из задания {+ имя 1} и порядок операндов в - / pow."""
    assert translate(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [("{+ {* 2.0 3.0} {/ {pow 2.0 3.0} {abs {- 0.0 4.0}}}}", 8.0)],
)
def test_nested_expressions(text, expected):
    """Выражения можно вкладывать друг в друга."""
    assert translate(text) == expected


def test_constants_in_expressions():
    """Операнд может быть именем константы или подстановкой {ИМЯ}."""
    text = "A = 3.0\nB = {* A 2.0}\n[ X => {+ A {B}}, Y => {- B A} ]"
    assert translate(text) == {"X": 9.0, "Y": 3.0}


def test_expression_in_nested_dictionary():
    """Выражение внутри вложенного словаря."""
    text = "R = 2.0\n[ CIRCLE => [ AREA => {* 3.0 {pow R 2.0}} ] ]"
    assert translate(text) == {"CIRCLE": {"AREA": 12.0}}


def test_expression_inside_dictionary_constant():
    """Словарь-константа с выражениями внутри."""
    text = "N = 4.0\nCFG = [ HALF => {/ N 2.0} ]\n[ C => {CFG} ]"
    assert translate(text) == {"C": {"HALF": 2.0}}


def test_irrational_result():
    """Результат может быть дробным и иррациональным."""
    assert math.isclose(translate("{pow 2.0 .5}"), math.sqrt(2.0))


def error_for(text):
    """Вернуть ошибку трансляции для заведомо неверного текста."""
    with pytest.raises(TranslationError) as info:
        translate(text)
    return info.value


def test_division_by_zero():
    """Деление на ноль — ошибка с позицией операции."""
    error = error_for("A = 0.0\n[ X => {/ 1.0 A} ]")
    assert error.line == SECOND_LINE
    assert "деление на ноль" in error.message


def test_pow_complex_result():
    """Дробная степень отрицательного числа — ошибка."""
    error = error_for("{pow {- 0.0 4.0} .5}")
    assert "не является действительным" in error.message


def test_pow_zero_negative_exponent():
    """Ноль в отрицательной степени — ошибка."""
    error = error_for("{pow 0.0 {- 0.0 1.0}}")
    assert "отрицательную степень" in error.message


def test_overflow():
    """Слишком большой результат — ошибка."""
    assert "слишком большой" in error_for("{pow 10.0 1000.0}").message


def test_dictionary_operand():
    """Словарь нельзя использовать в арифметике."""
    error = error_for("D = [ A => 1.0 ]\n{+ D 1.0}")
    assert "только к числам" in error.message


def test_unknown_constant_in_expression():
    """Неизвестная константа внутри выражения."""
    error = error_for("{+ B 1.0}")
    assert "неизвестная константа B" in error.message


@pytest.mark.parametrize(
    "text",
    [
        "{+ 1.0}",
        "{+ 1.0 2.0 3.0}",
        "{abs 1.0 2.0}",
        "{pow 2.0}",
        "{% 1.0 2.0}",
        "{sqrt 4.0}",
        "{1.0 + 2.0}",
        "{+ 1.0 [ A => 1.0 ]}",
        "{+ 1.0 2.0",
    ],
)
def test_invalid_expressions(text):
    """Неверное число аргументов, неизвестная операция, инфиксная запись."""
    with pytest.raises(TranslationError):
        translate(text)


def test_wrong_arity_message():
    """Лишний аргумент abs: сообщается, что ожидалась '}'."""
    error = error_for("{abs 1.0 2.0}")
    assert "неожиданный элемент '2.0'" in error.message
    assert "'}'" in error.message
