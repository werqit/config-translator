"""Разбор текста на учебном языке и вычисление итогового значения.

Текст разбирается Lark по грамматике ``grammar.lark`` в дерево,
затем ``ConfigTransformer`` обходит дерево снизу вверх и превращает его
в обычные значения Python: числа (``float``) и словари (``dict``).
"""

from pathlib import Path

from lark import Lark, Transformer
from lark.exceptions import (
    UnexpectedCharacters,
    UnexpectedInput,
    VisitError,
)

from errors import TranslationError
from operations import apply_operation

GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")
READABLE_TERMINALS = {
    "NUMBER": "число",
    "NAME": "имя",
    "BINARY": "операция ('+', '-', '*', '/', 'pow')",
    "UNARY": "функция 'abs'",
    "$END": "конец текста",
}


def create_parser():
    """Создать LALR-анализатор по грамматике из файла."""
    grammar = GRAMMAR_PATH.read_text(encoding="utf-8")
    return Lark(grammar, parser="lalr", maybe_placeholders=False)


PARSER = create_parser()


class ConfigTransformer(Transformer):
    """Превращает дерево разбора в значения Python.

    Дерево обходится слева направо, поэтому объявления констант
    обрабатываются в порядке их записи: константу можно использовать
    только после её объявления.
    """

    def __init__(self):
        """Создать пустую таблицу констант."""
        super().__init__()
        self.constants = {}

    def start(self, children):
        """Вернуть значение конфигурации (последний элемент программы)."""
        return children[-1]

    def declaration(self, children):
        """Запомнить константу; повторное объявление — ошибка."""
        name, value = children
        if str(name) in self.constants:
            raise TranslationError(
                f"константа {name} уже объявлена",
                name.line,
                name.column,
            )
        self.constants[str(name)] = value
        return name

    def reference(self, children):
        """Подставить значение константы: ``{ИМЯ}``."""
        return self.lookup(children[0])

    def constant(self, children):
        """Подставить значение константы внутри выражения: ``{+ ИМЯ 1.0}``."""
        return self.lookup(children[0])

    def operation(self, children):
        """Вычислить операцию или функцию над уже вычисленными операндами."""
        operator, *arguments = children
        try:
            return apply_operation(str(operator), arguments)
        except ValueError as error:
            raise TranslationError(
                str(error), operator.line, operator.column
            ) from None

    def lookup(self, name):
        """Вернуть значение константы по токену имени."""
        if str(name) not in self.constants:
            raise TranslationError(
                f"неизвестная константа {name}",
                name.line,
                name.column,
            )
        return self.constants[str(name)]

    def number(self, children):
        """Преобразовать токен числа в ``float``."""
        return float(children[0])

    def pair(self, children):
        """Вернуть пару (токен имени, значение) элемента словаря."""
        name, value = children
        return name, value

    def dictionary(self, children):
        """Собрать словарь из пар, запрещая повторяющиеся ключи."""
        result = {}
        for name, value in children:
            if str(name) in result:
                raise TranslationError(
                    f"ключ {name} повторяется в словаре",
                    name.line,
                    name.column,
                )
            result[str(name)] = value
        return result


def describe_terminal(name):
    """Вернуть понятное человеку название терминала грамматики."""
    if name in READABLE_TERMINALS:
        return READABLE_TERMINALS[name]
    pattern = PARSER.get_terminal(name).pattern
    return f"'{pattern.value}'"


def describe_expected(names):
    """Сформировать список ожидаемых элементов через запятую."""
    readable = sorted({describe_terminal(name) for name in names})
    return ", ".join(readable)


def syntax_error(error):
    """Превратить исключение Lark в ``TranslationError`` на русском."""
    if isinstance(error, UnexpectedCharacters):
        message = f"недопустимый символ '{error.char}'"
        expected = error.allowed
    elif error.token.type == "$END":
        message = "неожиданный конец текста"
        expected = error.accepts or error.expected
    else:
        message = f"неожиданный элемент '{error.token}'"
        expected = error.accepts or error.expected
    if expected:
        message += f", ожидалось: {describe_expected(expected)}"
    return TranslationError(message, error.line, error.column)


def translate(text):
    """Разобрать текст и вернуть значение конфигурации.

    При синтаксической или смысловой ошибке выбрасывается
    ``TranslationError`` с указанием места ошибки.
    """
    try:
        tree = PARSER.parse(text)
    except UnexpectedInput as error:
        raise syntax_error(error) from None
    try:
        return ConfigTransformer().transform(tree)
    except VisitError as error:
        if isinstance(error.orig_exc, TranslationError):
            raise error.orig_exc from None
        raise
