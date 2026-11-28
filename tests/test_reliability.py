"""Дополнительные проверки надёжности транслятора."""

import subprocess
import sys

import pytest
import yaml
from lark.exceptions import UnexpectedInput

from src.parser import ConfigError, NumberError, parse_config


@pytest.mark.parametrize("text", [
    "setA = 1\n^(A)",
    "set A = 1.2.3",
    "set A = 1e2.3",
    "set A = 1-2",
    "{A = 1e}",
    "{A = 1e+}",
    "{A = 1_000}",
    '" Only comment',
])
def test_invalid_syntax(text):
    """Проверяет дополнительные синтаксические ошибки."""
    with pytest.raises(UnexpectedInput):
        parse_config(text)


@pytest.mark.parametrize("text", ["1e999", "-1e999"])
def test_number_overflow(text):
    """Проверяет числа вне диапазона float."""
    with pytest.raises(NumberError):
        parse_config(text)


@pytest.mark.parametrize("text, expected", [
    ("set A = 1\n^(A)", 1),
    ('{A = 1," comment\nB = .5}', {"A": 1, "B": 0.5}),
    ("{A = 1, A = 2}", {"A": 2}),
    ("[[first\nsecond]]", "first\nsecond"),
    ("{A = [[^(MISSING)]], B = [[set A = 1]]}",
     {"A": "^(MISSING)", "B": "set A = 1"}),
])
def test_edge_values(text, expected):
    """Проверяет корректные пограничные конструкции."""
    assert parse_config(text) == expected


@pytest.mark.parametrize("text, message", [
    ("set A = 1\n{B = ^(UNKNOWN)}",
     "Constant UNKNOWN is not defined (line 2, column 8)"),
    ("set A = 1\nset A = 2\n^(A)",
     "Constant A is already defined (line 2, column 5)"),
])
def test_constant_error_position(text, message):
    """Проверяет строку и столбец семантической ошибки."""
    with pytest.raises(ConfigError) as error:
        parse_config(text)
    assert str(error.value) == message


def run_program(args, text=""):
    """Запускает CLI с указанными аргументами и входными данными."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "src.main", *args],
        input=text,
        capture_output=True,
        encoding="utf-8",
    )


@pytest.mark.parametrize("args, code, message", [
    ([], 2, "--output"),
    (["--output", "result.yaml", "--unknown"], 2, "--unknown"),
    (["--help"], 0, "--output"),
])
def test_cli_arguments(args, code, message):
    """Проверяет обработку аргументов командной строки."""
    result = run_program(args)
    assert result.returncode == code
    assert message in result.stdout + result.stderr


@pytest.mark.parametrize("target", ["missing/result.yaml", "."])
def test_file_error(tmp_path, target):
    """Проверяет несуществующую папку и запись в каталог."""
    output = tmp_path / target
    result = run_program(["--output", str(output)], "42")
    assert result.returncode == 1
    assert "File error:" in result.stderr


@pytest.mark.parametrize("text, message", [
    ("[[broken", "Syntax error:"),
    ("^(UNKNOWN)", "Constant error:"),
    ("1e999", "Number error:"),
])
def test_preserve_output(tmp_path, text, message):
    """Проверяет сохранность старого файла при ошибке трансляции."""
    output = tmp_path / "result.yaml"
    output.write_text("OLD: 1\n", encoding="utf-8")
    result = run_program(["--output", str(output)], text)
    assert result.returncode == 1
    assert message in result.stderr
    assert output.read_text(encoding="utf-8") == "OLD: 1\n"


def test_overwrite_output(tmp_path):
    """Проверяет замену старых данных при успешной трансляции."""
    output = tmp_path / "result.yaml"
    output.write_text("OLD: 1\n", encoding="utf-8")
    result = run_program(["--output", str(output)], "{NEW = 2}")
    assert result.returncode == 0
    assert yaml.safe_load(output.read_text(encoding="utf-8")) == {"NEW": 2}


def test_yaml_types(tmp_path):
    """Проверяет сохранение строк, чисел и имён в YAML."""
    output = tmp_path / "result.yaml"
    text = "{YES = [[true]], NO = [[42]], A = 42, B = 2.5}"
    result = run_program(["--output", str(output)], text)
    assert result.returncode == 0
    data = yaml.safe_load(output.read_text(encoding="utf-8"))
    assert data == {"YES": "true", "NO": "42", "A": 42, "B": 2.5}
    assert type(data["A"]) is int
    assert type(data["B"]) is float


def test_unicode_path(tmp_path):
    """Проверяет кириллицу и пробелы в имени файла."""
    output = tmp_path / "мой результат.yaml"
    result = run_program(["--output", str(output)], "[[Лес]]")
    assert result.returncode == 0
    assert yaml.safe_load(output.read_text(encoding="utf-8")) == "Лес"