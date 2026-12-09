"""Запуск двоичной программы и вывод диапазона памяти в XML."""

import argparse
from pathlib import Path
from xml.etree.ElementTree import Element, ElementTree, SubElement, indent

from .machine import Machine


def write_dump(path, memory, start, end):
    """Сохранить значения всех ячеек заданного включительного диапазона."""
    root = Element("memory", start=str(start), end=str(end))
    for address in range(start, end + 1):
        cell = SubElement(root, "cell", address=str(address))
        cell.text = str(memory.get(address, 0))
    indent(root)
    ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def main():
    """Разобрать аргументы, выполнить программу и записать XML-дамп."""
    cli = argparse.ArgumentParser(description="Интерпретатор УВМ, вариант 11")
    cli.add_argument("binary", type=Path, help="файл машинного кода")
    cli.add_argument("dump", type=Path, help="выходной XML-файл")
    cli.add_argument("start", type=int, help="первый адрес дампа")
    cli.add_argument("end", type=int, help="последний адрес дампа включительно")
    args = cli.parse_args()
    if not 0 <= args.start <= args.end:
        cli.error("неверный диапазон: требуется 0 <= start <= end")
    try:
        machine = Machine(args.binary.read_bytes())
        machine.run()
        write_dump(args.dump, machine.memory, args.start, args.end)
    except (ValueError, OSError) as error:
        cli.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
