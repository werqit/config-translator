"""Тесты формирования XML."""

import xml.etree.ElementTree as ElementTree

from xml_output import format_number, to_xml


def test_number_document():
    """Число записывается элементом <number> внутри <config>."""
    assert to_xml(2.5) == (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<config>\n"
        "  <number>2.5</number>\n"
        "</config>"
    )


def test_dictionary_document():
    """Элементы словаря записываются как <item name="...">."""
    root = ElementTree.fromstring(to_xml({"A": 1.0, "B": {"C": 2.0}}))
    items = root.find("dict").findall("item")
    assert [item.get("name") for item in items] == ["A", "B"]
    assert items[0].find("number").text == "1.0"
    nested = items[1].find("dict/item")
    assert nested.get("name") == "C"
    assert nested.find("number").text == "2.0"


def test_empty_dictionary_document():
    """Пустой словарь — пустой элемент <dict>."""
    root = ElementTree.fromstring(to_xml({}))
    assert not list(root.find("dict"))


def test_format_number():
    """Числа всегда записываются с дробной частью."""
    assert format_number(3.0) == "3.0"
    assert format_number(0.125) == "0.125"
    assert format_number(-4.5) == "-4.5"
