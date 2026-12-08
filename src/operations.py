"""Операции и функции для константных выражений.

Каждая функция принимает числа (``float``) и возвращает число.
О недопустимых аргументах функции сообщают исключением
``ValueError`` с текстом на русском; позицию ошибки добавляет
транслятор.
"""

import math


def add(left, right):
    """Сложение: ``{+ A B}``."""
    return left + right


def subtract(left, right):
    """Вычитание: ``{- A B}`` = A - B."""
    return left - right


def multiply(left, right):
    """Умножение: ``{* A B}``."""
    return left * right


def divide(left, right):
    """Деление: ``{/ A B}`` = A / B. Деление на ноль запрещено."""
    if not right:
        raise ValueError("деление на ноль")
    return left / right


def power(base, exponent):
    """Возведение в степень: ``{pow A B}`` = A в степени B.

    Результат должен быть действительным числом: например, корень
    из отрицательного числа ``{pow -4.0 .5}`` вычислить нельзя.
    """
    try:
        result = base ** exponent
    except ZeroDivisionError:
        raise ValueError(
            "ноль нельзя возводить в отрицательную степень"
        ) from None
    except OverflowError:
        raise ValueError("слишком большой результат pow") from None
    if isinstance(result, complex):
        raise ValueError("результат pow не является действительным числом")
    return result


def absolute(value):
    """Модуль числа: ``{abs A}``."""
    return abs(value)


OPERATIONS = {
    "+": add,
    "-": subtract,
    "*": multiply,
    "/": divide,
    "pow": power,
    "abs": absolute,
}


def apply_operation(name, arguments):
    """Выполнить операцию ``name`` над списком чисел ``arguments``."""
    for argument in arguments:
        if not isinstance(argument, float):
            raise ValueError(f"операция {name} применима только к числам")
    result = OPERATIONS[name](*arguments)
    if not math.isfinite(result):
        raise ValueError(f"слишком большой результат операции {name}")
    return result
