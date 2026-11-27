"""Тесты базовых конструкций языка."""

import pytest
from lark.exceptions import UnexpectedInput

from src.parser import parse_config


@pytest.mark.parametrize("text, expected", [
    ("42", 42),
    ("-15", -15),
    ("0", 0),
    ("3.14", 3.14),
    (".5", 0.5),
    ("2.", 2.0),
    ("-.5", -0.5),
    ("1e3", 1000.0),
    ("-2.5E-2", -0.025),
    ("1e+2", 100.0),
])
def test_number(text, expected):
    """Проверяет допустимые форматы чисел."""
    assert parse_config(text) == expected


def test_string():
    """Проверяет строковое значение."""
    assert parse_config("[[Привет, мир!]]") == "Привет, мир!"


def test_empty_string():
    """Проверяет пустую строку."""
    assert parse_config("[[]]") == ""


def test_comment():
    """Проверяет игнорирование комментария."""
    assert parse_config('" Комментарий\n42 " Еще комментарий') == 42


def test_quote_inside_string():
    """Проверяет кавычку внутри строки."""
    assert parse_config('[[A " B]]') == 'A " B'


@pytest.mark.parametrize("text", ["abc", "[[hello", "1.2.3", "+5", ""])
def test_invalid_input(text):
    """Проверяет выявление синтаксических ошибок."""
    with pytest.raises(UnexpectedInput):
        parse_config(text)