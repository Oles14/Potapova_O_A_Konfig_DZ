"""Синтаксический анализ учебного языка."""

from lark import Lark, Transformer


GRAMMAR = r"""
    ?start: value

    ?value: NUMBER -> number
          | STRING -> string
          | dictionary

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


class ValueTransformer(Transformer):
    """Преобразует дерево разбора в значения Python."""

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


def parse_config(text):
    """Разбирает исходный текст и возвращает значение Python."""
    tree = parser.parse(text)
    return ValueTransformer().transform(tree)