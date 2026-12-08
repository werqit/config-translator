"""Тесты функций модуля operations без разбора текста."""

import pytest

from operations import OPERATIONS, apply_operation


def test_all_operations_registered():
    """Зарегистрированы все операции и функции варианта 25."""
    assert set(OPERATIONS) == {"+", "-", "*", "/", "abs", "pow"}


@pytest.mark.parametrize(
    "name, arguments, expected",
    [
        ("+", [1.0, 2.0], 3.0),
        ("-", [1.0, 2.0], -1.0),
        ("*", [3.0, 2.0], 6.0),
        ("/", [3.0, 2.0], 1.5),
        ("abs", [-7.5], 7.5),
        ("pow", [2.0, 3.0], 8.0),
    ],
)
def test_apply_operation(name, arguments, expected):
    """apply_operation вызывает нужную функцию."""
    assert apply_operation(name, arguments) == expected


@pytest.mark.parametrize(
    "name, arguments",
    [
        ("/", [1.0, 0.0]),
        ("pow", [-8.0, 0.5]),
        ("pow", [0.0, -1.0]),
        ("*", [1e308, 10.0]),
        ("+", [{}, 1.0]),
    ],
)
def test_apply_operation_errors(name, arguments):
    """Недопустимые аргументы приводят к ValueError."""
    with pytest.raises(ValueError):
        apply_operation(name, arguments)
