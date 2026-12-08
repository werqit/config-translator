"""Формирование XML-документа из значения конфигурации.

Числа записываются элементом ``<number>``, словари — элементом
``<dict>``, каждый элемент словаря — ``<item name="ИМЯ">``.
Корневой элемент документа — ``<config>``.
"""

import xml.etree.ElementTree as ElementTree

XML_DECLARATION = '<?xml version="1.0" encoding="UTF-8"?>'
INDENT = "  "


def format_number(value):
    """Записать число в виде строки, например ``8080.0`` или ``0.25``."""
    return repr(float(value))


def build_element(value):
    """Построить XML-элемент для числа или словаря."""
    if isinstance(value, dict):
        element = ElementTree.Element("dict")
        for name, item_value in value.items():
            item = ElementTree.SubElement(element, "item", name=name)
            item.append(build_element(item_value))
        return element
    element = ElementTree.Element("number")
    element.text = format_number(value)
    return element


def to_xml(value):
    """Вернуть XML-документ (строку) для значения конфигурации."""
    root = ElementTree.Element("config")
    root.append(build_element(value))
    ElementTree.indent(root, space=INDENT)
    body = ElementTree.tostring(root, encoding="unicode")
    return f"{XML_DECLARATION}\n{body}"
