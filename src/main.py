"""Инструмент преобразования конфигурационного языка в YAML."""

import argparse
import sys
from pathlib import Path

import yaml
from lark.exceptions import LarkError

from src.parser import ConfigError, NumberError, parse_config


def main():
    """Читает stdin и сохраняет результат в YAML-файл."""
    cli = argparse.ArgumentParser(description="Config to YAML")
    cli.add_argument("--output", required=True, type=Path)
    args = cli.parse_args()

    try:
        text = sys.stdin.read()
        data = parse_config(text)
        result = yaml.safe_dump(data, allow_unicode=True, sort_keys=False)
        args.output.write_text(result, encoding="utf-8")

    except ConfigError as error:
        print(f"Constant error: {error}", file=sys.stderr)
        return 1

    except NumberError as error:
        print(f"Number error: {error}", file=sys.stderr)
        return 1

    except LarkError as error:
        print(f"Syntax error: {error}", file=sys.stderr)
        return 1

    except (OSError, UnicodeError) as error:
        print(f"File error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())