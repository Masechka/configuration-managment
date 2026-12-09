"""Выполнение базовых команд в общей памяти команд и данных."""

from .assembly import Op
from .codec import decode


class Machine:
    """Стек, разреженная память и счётчик команд в байтовых адресах."""

    def __init__(self, binary):
        self.memory = dict(enumerate(binary))
        self.end = len(binary)
        self.pc = 0
        self.stack = []

    def execute(self, instruction):
        """Применить команду, соблюдая порядок снятия операндов."""
        if instruction.op is Op.PUSH:
            self.stack.append(instruction.b)
        elif instruction.op is Op.READ:
            address = self.stack.pop() + instruction.b
            self.stack.append(self.memory.get(address, 0))
        elif instruction.op is Op.WRITE:
            value = self.stack.pop()
            address = self.stack.pop()
            self.memory[address] = value
        else:
            raise ValueError("исполнение POW относится к этапу 4")

    def run(self):
        """Выбирать каждую команду из текущего состояния общей памяти."""
        while self.pc < self.end:
            try:
                instruction = decode(self.memory, self.pc, self.end)
                self.execute(instruction)
            except IndexError:
                raise ValueError(f"адрес {self.pc}: пустой стек") from None
            except ValueError as error:
                raise ValueError(f"адрес {self.pc}: {error}") from error
            self.pc += instruction.op.size
