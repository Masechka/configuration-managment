"""Текстовый язык и промежуточное представление программы."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Op(Enum):
    """Код операции, длина в байтах и ширина поля B."""

    PUSH = (2, 5, 29)
    READ = (60, 3, 11)
    WRITE = (20, 1, 0)
    POW = (93, 1, 0)

    def __init__(self, code, size, width):
        self.code = code
        self.size = size
        self.width = width


@dataclass(frozen=True)
class Instruction:
    """Поля одной уже разобранной команды."""

    op: Op
    b: Optional[int] = None

    def fields(self):
        """Показать поля A и B в обозначениях задания."""
        result = f"A={self.op.code}"
        return result if self.b is None else f"{result}, B={self.b}"


def parse_instruction(words):
    """Проверить мнемонику, число аргументов и разрядность операнда."""
    try:
        op = Op[words[0].upper()]
    except KeyError:
        raise ValueError(f"неизвестная команда {words[0]}") from None
    args = words[1:]
    if len(args) != int(bool(op.width)):
        raise ValueError(f"{op.name}: неверное число операндов")
    if not args:
        return Instruction(op)
    token = args[0]
    base = 16 if token.lower().startswith("0x") else 10
    try:
        value = int(token, base)
    except ValueError:
        raise ValueError(f"ожидалось целое число, получено {token}") from None
    if not 0 <= value < (1 << op.width):
        raise ValueError(f"значение вне диапазона поля B ({op.width} бит)")
    return Instruction(op, value)


def parse(source):
    """Разобрать непустые строки и привязать ошибку к строке исходника."""
    program = []
    for number, line in enumerate(source.splitlines(), start=1):
        words = line.partition(";")[0].split()
        if words:
            try:
                program.append(parse_instruction(words))
            except ValueError as error:
                raise ValueError(f"строка {number}: {error}") from error
    return program
