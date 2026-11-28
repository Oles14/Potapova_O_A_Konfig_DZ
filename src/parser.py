"""Синтаксический анализ учебного языка."""

from copy import deepcopy
from math import isfinite

from lark import Lark, Transformer
from lark.exceptions import VisitError


GRAMMAR = r"""
    start: declaration* value

    declaration: _SET NAME "=" value

    ?value: NUMBER -> number
          | STRING -> string
          | dictionary
          | reference

    reference: "^(" NAME ")"
    dictionary: "{" (pair ("," pair)* ","?)? "}"
    pair: NAME "=" value

    _SET: /set(?=\s|")/
    NAME: /[A-Z]+/
    NUMBER: /-?(\d+\.\d*|\.\d+|\d+)([eE][-+]?\d+)?(?=$|[\s,}"])/
    STRING: /\[\[(?s:.*?)\]\]/
    COMMENT: /"[^\r\n]*/

    %import common.WS
    %ignore WS
    %ignore COMMENT
"""

parser = Lark(GRAMMAR, parser="lalr")


class ConfigError(ValueError):
    """Ошибка при работе с константами."""


class NumberError(ValueError):
    """Число невозможно представить в поддерживаемом формате."""


class ValueTransformer(Transformer):
    """Преобразует дерево разбора в значения Python."""

    def __init__(self):
        """Создаёт таблицу констант."""
        super().__init__()
        self.constants = {}

    def number(self, items):
        """Преобразует число и проверяет допустимый диапазон."""
        text = str(items[0])

        try:
            if "." not in text and "e" not in text.lower():
                return int(text)
            value = float(text)
        except ValueError as error:
            raise NumberError("Number is outside supported range") from error

        if not isfinite(value):
            raise NumberError("Number is outside supported range")

        return value

    def string(self, items):
        """Удаляет ограничители строки."""
        return str(items[0])[2:-2]

    def pair(self, items):
        """Возвращает пару из имени и значения."""
        name, value = items
        return str(name), value

    def dictionary(self, items):
        """Создаёт словарь из пар имени и значения."""
        return dict(items)

    def declaration(self, items):
        """Сохраняет объявленную константу."""
        token, value = items
        name = str(token)

        if name in self.constants:
            raise ConfigError(
                f"Constant {name} is already defined "
                f"(line {token.line}, column {token.column})"
            )

        self.constants[name] = value

    def reference(self, items):
        """Возвращает значение ранее объявленной константы."""
        token = items[0]
        name = str(token)

        if name not in self.constants:
            raise ConfigError(
                f"Constant {name} is not defined "
                f"(line {token.line}, column {token.column})"
            )

        return deepcopy(self.constants[name])

    def start(self, items):
        """Возвращает итоговое значение конфигурации."""
        return items[-1]


def parse_config(text):
    """Разбирает исходный текст и возвращает значение Python."""
    tree = parser.parse(text)

    try:
        return ValueTransformer().transform(tree)
    except VisitError as error:
        if isinstance(error.orig_exc, (ConfigError, NumberError)):
            raise error.orig_exc from None
        raise