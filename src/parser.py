"""Синтаксический анализ учебного языка."""

from copy import deepcopy

from lark import Lark, Transformer
from lark.exceptions import VisitError


GRAMMAR = r"""
    start: declaration* value

    declaration: "set" NAME "=" value

    ?value: NUMBER -> number
          | STRING -> string
          | dictionary
          | reference

    reference: "^(" NAME ")"
    dictionary: "{" (pair ("," pair)* ","?)? "}"
    pair: NAME "=" value

    NAME: /[A-Z]+/
    NUMBER: /-?(\d+\.\d*|\.\d+|\d+)([eE][-+]?\d+)?/
    STRING: /\[\[(?s:.*?)\]\]/
    COMMENT: /"[^\r\n]*/

    %import common.WS
    %ignore WS
    %ignore COMMENT
"""

parser = Lark(GRAMMAR, parser="lalr")


class ConfigError(ValueError):
    """Ошибка при работе с константами."""


class ValueTransformer(Transformer):
    """Преобразует дерево разбора в значения Python."""

    def __init__(self):
        """Создаёт таблицу констант."""
        super().__init__()
        self.constants = {}

    def number(self, items):
        """Преобразует числовой литерал в int или float."""
        text = str(items[0])

        if "." in text or "e" in text.lower():
            return float(text)

        return int(text)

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
        name, value = items
        name = str(name)

        if name in self.constants:
            raise ConfigError(f"Constant {name} is already defined")

        self.constants[name] = value

    def reference(self, items):
        """Возвращает значение ранее объявленной константы."""
        name = str(items[0])

        if name not in self.constants:
            raise ConfigError(f"Constant {name} is not defined")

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
        if isinstance(error.orig_exc, ConfigError):
            raise error.orig_exc from None
        raise