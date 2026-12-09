"""Командная строка ассемблера."""

import argparse
from pathlib import Path

from .assembly import parse
from .codec import encode


def main():
    """Записать машинный код и показать выбранное представление."""
    cli = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 11")
    cli.add_argument("source", type=Path, help="исходный файл .asm")
    cli.add_argument("output", type=Path, help="выходной файл .bin")
    cli.add_argument("--ir", action="store_true", help="показать поля команд")
    cli.add_argument("--test", action="store_true", help="показать байты")
    args = cli.parse_args()
    try:
        program = parse(args.source.read_text(encoding="utf-8"))
        chunks = [encode(item) for item in program]
        args.output.write_bytes(b"".join(chunks))
        if args.ir:
            for item in program:
                print(item.fields())
        if args.test:
            for chunk in chunks:
                print(", ".join(f"0x{byte:02X}" for byte in chunk))
        print(f"Команд: {len(program)}")
    except (OSError, ValueError) as error:
        cli.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
