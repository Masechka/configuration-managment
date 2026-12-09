"""Командная строка ассемблера."""

import argparse
from pathlib import Path

from .assembly import parse


def main():
    """Прочитать программу и вывести поля по запросу."""
    cli = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 11")
    cli.add_argument("source", type=Path, help="исходный файл .asm")
    cli.add_argument("output", type=Path, help="путь для машинного кода")
    cli.add_argument("--test", action="store_true", help="показать поля")
    args = cli.parse_args()
    try:
        program = parse(args.source.read_text(encoding="utf-8"))
        if args.test:
            for item in program:
                print(item.fields())
    except (OSError, ValueError) as error:
        cli.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
