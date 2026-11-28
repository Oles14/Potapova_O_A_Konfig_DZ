"""Тесты конструкций учебного языка."""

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


def test_dictionary():
    """Проверяет словарь с одной парой."""
    assert parse_config("{PORT = 8080}") == {"PORT": 8080}


def test_mixed_dictionary():
    """Проверяет числа и строки в словаре."""
    text = "{HOST = [[localhost]], PORT = 8080, RATE = -2.5E-2}"
    expected = {"HOST": "localhost", "PORT": 8080, "RATE": -0.025}
    assert parse_config(text) == expected


def test_nested_dictionary():
    """Проверяет несколько уровней вложенности."""
    text = "{SERVER = {DATABASE = {PORT = 5432}}}"
    expected = {"SERVER": {"DATABASE": {"PORT": 5432}}}
    assert parse_config(text) == expected


def test_empty_dictionary():
    """Проверяет пустые словари."""
    assert parse_config("{}") == {}
    assert parse_config("{DATA = {}}") == {"DATA": {}}


def test_trailing_comma():
    """Проверяет запятую перед закрывающей скобкой."""
    assert parse_config("{PORT = 8080,}") == {"PORT": 8080}


def test_valid_names():
    """Проверяет допустимые имена."""
    assert parse_config("{A = 1, MAXSIZE = 10}") == {
        "A": 1, "MAXSIZE": 10
    }


def test_dictionary_comments():
    """Проверяет комментарии внутри словаря."""
    text = '{" Комментарий\nPORT = 8080,\nHOST = [[localhost]]}'
    assert parse_config(text) == {"PORT": 8080, "HOST": "localhost"}


@pytest.mark.parametrize("text", [
    "{port = 8080}",
    "{Port = 8080}",
    "{PORT2 = 8080}",
    "{MAX_SIZE = 10}",
    "{ПОРТ = 8080}",
    "{PORT 8080}",
    "{PORT = 8080 HOST = [[localhost]]}",
    "{PORT = 8080",
    "{PORT = 8080,,}",
    "{PORT =}",
])
def test_invalid_dictionary(text):
    """Проверяет неправильные имена и структуру словаря."""
    with pytest.raises(UnexpectedInput):
        parse_config(text)