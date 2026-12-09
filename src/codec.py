"""Упаковка полей команд в двоичный формат варианта 11."""

OPCODE_BITS = 7


def encode(instruction):
    """Поместить A в младшие семь бит, B — в следующие биты."""
    word = instruction.op.code
    if instruction.b is not None:
        word |= instruction.b << OPCODE_BITS
    return word.to_bytes(instruction.op.size, byteorder="little")
