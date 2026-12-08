"""Тесты запуска из командной строки (stdin -> stdout / stderr)."""

import io

import main


def run(monkeypatch, capsys, text):
    """Запустить main с текстом на stdin и вернуть (код, stdout, stderr)."""
    monkeypatch.setattr("sys.stdin", io.StringIO(text))
    code = main.main([])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_success(monkeypatch, capsys):
    """Корректный ввод: XML в stdout, код 0, stderr пуст."""
    code, out, err = run(monkeypatch, capsys, "[ A => 1.0 ]")
    assert code == main.EXIT_OK
    assert '<item name="A">' in out
    assert err == ""


def test_error(monkeypatch, capsys):
    """Ошибка: сообщение в stderr, код 1, stdout пуст."""
    code, out, err = run(monkeypatch, capsys, "[ A => 1 ]")
    assert code == main.EXIT_ERROR
    assert out == ""
    assert err.startswith("Ошибка (строка 1, столбец 8)")
