"""Тесты примеров конфигураций из каталога examples.

Каждый пример запускается так же, как из командной строки, а результат
сравнивается с сохранённым ожидаемым XML (файл ``*.expected.xml``).
"""

import subprocess
import sys
from pathlib import Path

import pytest

from main import EXIT_ERROR, EXIT_OK

ROOT_DIR = Path(__file__).resolve().parent.parent
MAIN_SCRIPT = ROOT_DIR / "src" / "main.py"
EXAMPLES_DIR = ROOT_DIR / "examples"
EXAMPLES = sorted(path.stem for path in EXAMPLES_DIR.glob("*.conf"))


def run_translator(text):
    """Запустить транслятор отдельным процессом и вернуть результат."""
    return subprocess.run(
        [sys.executable, str(MAIN_SCRIPT)],
        input=text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def test_examples_exist():
    """В репозитории есть примеры минимум из двух предметных областей."""
    assert {"web_server", "physics_simulation"} <= set(EXAMPLES)


@pytest.mark.parametrize("name", EXAMPLES)
def test_example_output(name):
    """Вывод транслятора совпадает с ожидаемым XML."""
    source = (EXAMPLES_DIR / f"{name}.conf").read_text(encoding="utf-8")
    expected_path = EXAMPLES_DIR / f"{name}.expected.xml"
    expected = expected_path.read_text(encoding="utf-8")
    result = run_translator(source)
    assert result.returncode == EXIT_OK, result.stderr
    assert result.stdout == expected


def test_process_reports_error():
    """При ошибке процесс завершается с кодом 1 и пишет в stderr."""
    result = run_translator("[ A => {/ 1.0 0.0} ]")
    assert result.returncode == EXIT_ERROR
    assert "деление на ноль" in result.stderr
    assert result.stdout == ""
