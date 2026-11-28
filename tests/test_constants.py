"""Тесты объявления и вычисления констант."""

import pytest
from lark.exceptions import UnexpectedInput

from src.parser import ConfigError, parse_config


@pytest.mark.parametrize("text, expected", [
    ("set A = 42\n^(A)", 42),
    ("set A = -2.5E-2\n^(A)", -0.025),
    ("set A = [[Лес]]\n^(A)", "Лес"),
    ("set A = {PORT = 8080}\n^(A)", {"PORT": 8080}),
    ("set A = {}\n^(A)", {}),
])
def test_constant_values(text, expected):
    """Проверяет допустимые типы констант."""
    assert parse_config(text) == expected


def test_multiple_constants():
    """Проверяет несколько объявлений."""
    text = "set A = 10\nset B = [[Hello]]\n{X = ^(A), Y = ^(B)}"
    assert parse_config(text) == {"X": 10, "Y": "Hello"}


def test_constant_reference():
    """Проверяет использование ранее объявленной константы."""
    text = "set A = 42\nset B = ^(A)\n^(B)"
    assert parse_config(text) == 42


def test_nested_reference():
    """Проверяет обращение внутри вложенного словаря."""
    text = "set A = 42\n{SERVER = {DATA = ^(A)}}"
    assert parse_config(text) == {"SERVER": {"DATA": 42}}


def test_reference_in_declaration():
    """Проверяет обращение внутри константы-словаря."""
    text = "set A = 42\nset B = {DATA = ^(A)}\n^(B)"
    assert parse_config(text) == {"DATA": 42}


def test_repeated_dictionary_reference():
    """Проверяет независимые копии константы-словаря."""
    text = "set A = {X = 1}\n{B = ^(A), C = ^(A)}"
    result = parse_config(text)
    assert result == {"B": {"X": 1}, "C": {"X": 1}}
    assert result["B"] is not result["C"]


def test_constant_comment():
    """Проверяет комментарии рядом с объявлениями."""
    text = '" Comment\nset A = 42 " Comment\n^(A)'
    assert parse_config(text) == 42


@pytest.mark.parametrize("text", [
    "^(UNKNOWN)",
    "{DATA = ^(UNKNOWN)}",
    "set A = ^(B)\nset B = 10\n^(A)",
    "set A = ^(A)\n^(A)",
    "set A = 1\nset A = 2\n^(A)",
])
def test_invalid_constant(text):
    """Проверяет семантические ошибки констант."""
    with pytest.raises(ConfigError):
        parse_config(text)


def test_constant_scope():
    """Проверяет независимость разных трансляций."""
    assert parse_config("set A = 42\n^(A)") == 42
    with pytest.raises(ConfigError):
        parse_config("^(A)")


@pytest.mark.parametrize("text", [
    "set port = 42\n42",
    "set PORT2 = 42\n42",
    "set MAX_SIZE = 42\n42",
    "set A 42\n^(A)",
    "set A =",
    "set A = 42\n^(A",
    "^(a)",
    "set A = 42",
])
def test_invalid_constant_syntax(text):
    """Проверяет синтаксические ошибки констант."""
    with pytest.raises(UnexpectedInput):
        parse_config(text)