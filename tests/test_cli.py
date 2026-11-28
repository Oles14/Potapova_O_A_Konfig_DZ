"""Тесты запуска инструмента командной строки."""

import subprocess
import sys

import yaml


def run_cli(text, output):
    """Запускает программу с передачей текста через stdin."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "src.main",
         "--output", str(output)],
        input=text,
        capture_output=True,
        encoding="utf-8",
    )


def test_yaml_output(tmp_path):
    """Проверяет создание YAML-файла."""
    output = tmp_path / "result.yaml"
    result = run_cli("[[Привет]]", output)

    assert result.returncode == 0
    assert yaml.safe_load(output.read_text(encoding="utf-8")) == "Привет"


def test_syntax_error(tmp_path):
    """Проверяет ошибку и отсутствие выходного файла."""
    output = tmp_path / "result.yaml"
    result = run_cli("[[broken", output)

    assert result.returncode != 0
    assert "Syntax error" in result.stderr
    assert not output.exists()


def test_nested_yaml_output(tmp_path):
    """Проверяет преобразование вложенного словаря в YAML."""
    output = tmp_path / "result.yaml"
    text = "{SERVER = {HOST = [[localhost]], PORT = 8080}}"
    result = run_cli(text, output)

    assert result.returncode == 0
    data = yaml.safe_load(output.read_text(encoding="utf-8"))
    assert data == {"SERVER": {"HOST": "localhost", "PORT": 8080}}


def test_dictionary_error(tmp_path):
    """Проверяет ошибку при неправильном имени."""
    output = tmp_path / "result.yaml"
    result = run_cli("{port = 8080}", output)

    assert result.returncode == 1
    assert "Syntax error" in result.stderr
    assert not output.exists()