"""Исключение, которым транслятор сообщает об ошибках во входном тексте."""


class TranslationError(Exception):
    """Ошибка трансляции с необязательной позицией в исходном тексте.

    Используется и для синтаксических ошибок (неверная запись),
    и для смысловых (неизвестная константа, деление на ноль и т. п.).
    """

    def __init__(self, message, line=None, column=None):
        """Сохранить текст ошибки и позицию (строка и столбец с 1)."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def __str__(self):
        """Вернуть сообщение вида «Ошибка (строка 3, столбец 5): ...»."""
        if self.line is None:
            return f"Ошибка: {self.message}"
        return (
            f"Ошибка (строка {self.line}, столбец {self.column}): "
            f"{self.message}"
        )
