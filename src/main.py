"""Точка входа: конфигурация из stdin, XML в stdout, ошибки в stderr."""

import argparse
import sys

from errors import TranslationError
from translator import translate
from xml_output import to_xml

EXIT_OK = 0
EXIT_ERROR = 1
DESCRIPTION = (
    "Транслятор учебного конфигурационного языка (вариант 25) в XML. "
    "Текст конфигурации читается из стандартного ввода, "
    "XML печатается в стандартный вывод."
)
EPILOG = "Пример: python3 src/main.py < examples/web_server.conf"


def parse_args(argv):
    """Разобрать аргументы командной строки (поддерживается только -h)."""
    parser = argparse.ArgumentParser(description=DESCRIPTION, epilog=EPILOG)
    return parser.parse_args(argv)


def use_utf8():
    """Включить UTF-8 для стандартных потоков (важно для Windows)."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def main(argv=None):
    """Выполнить трансляцию и вернуть код завершения."""
    parse_args(argv)
    use_utf8()
    text = sys.stdin.read()
    try:
        value = translate(text)
    except TranslationError as error:
        print(error, file=sys.stderr)
        return EXIT_ERROR
    print(to_xml(value))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
