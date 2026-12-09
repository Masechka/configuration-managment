"""Двоичный формат команд и выборка из общей памяти."""

from .assembly import Instruction, Op

OPCODE_BITS = 7
OPCODE_MASK = (1 << OPCODE_BITS) - 1
BY_CODE = {op.code: op for op in Op}


def encode(instruction):
    """Поместить A в младшие семь бит, B — в следующие биты."""
    word = instruction.op.code
    if instruction.b is not None:
        word |= instruction.b << OPCODE_BITS
    return word.to_bytes(instruction.op.size, byteorder="little")


def decode(memory, pc, end):
    """Прочитать одну инструкцию по адресу pc до границы программы."""
    code = memory[pc] & OPCODE_MASK
    if code not in BY_CODE:
        raise ValueError(f"неизвестный код операции {code}")
    op = BY_CODE[code]
    if pc + op.size > end:
        raise ValueError(f"оборвана команда {op.name}")
    try:
        chunk = bytes(memory[pos] for pos in range(pc, pc + op.size))
    except ValueError:
        raise ValueError("ячейка команды не помещается в байт") from None
    word = int.from_bytes(chunk, byteorder="little")
    if word >> (OPCODE_BITS + op.width):
        raise ValueError("ненулевые резервные биты")
    return Instruction(op, word >> OPCODE_BITS if op.width else None)
