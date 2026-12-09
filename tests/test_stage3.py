"""Сквозные проверки интерпретатора через файлы .asm, .bin и .xml."""

import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree.ElementTree import parse

from tests.test_stage2 import ROOT, assemble


class MachineTests(unittest.TestCase):
    def prepare_files(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "input.asm"
        self.binary = self.source.with_suffix(".bin")
        self.dump = self.source.with_suffix(".xml")

    def run_vm(self, start, end):
        return subprocess.run(
            [sys.executable, "-m", "src.interpreter", self.binary, self.dump,
             str(start), str(end)], cwd=ROOT, capture_output=True, text=True,
        )

    def read_dump(self, start, end):
        result = self.run_vm(start, end)
        self.assertEqual(result.returncode, 0, result.stderr)
        root = parse(self.dump).getroot()
        self.assertEqual(root.tag, "memory")
        cells = root.findall("cell")
        addresses = [int(cell.attrib["address"]) for cell in cells]
        self.assertEqual(addresses, list(range(start, end + 1)))
        return [int(cell.text) for cell in cells]

    def build(self, text):
        self.source.write_text(text, encoding="utf-8")
        result = assemble(self.source, self.binary)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_copy_array_preserves_source_and_gap(self):
        self.prepare_files()
        result = assemble(ROOT / "examples" / "copy.asm", self.binary)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = [7, 300, 42]
        self.assertEqual(self.read_dump(100, 112), data + [0] * 7 + data)

    def test_read_instruction_memory_as_data(self):
        self.prepare_files()
        self.build("PUSH 100\nPUSH 0\nREAD 0\nWRITE")
        self.assertEqual(self.read_dump(100, 100), [2])

    def test_fetch_updated_operand_from_shared_memory(self):
        self.prepare_files()
        self.build("PUSH 17\nPUSH 1\nWRITE\nPUSH 100\nPUSH 0\nWRITE")
        self.assertEqual(self.read_dump(100, 100), [2])

    def test_empty_program_dumps_zeroes(self):
        self.prepare_files()
        self.binary.write_bytes(b"")
        self.assertEqual(self.read_dump(50, 52), [0, 0, 0])

    def test_read_from_unwritten_address_with_maximum_offset(self):
        self.prepare_files()
        self.build("PUSH 100\nPUSH 536870911\nREAD 2047\nWRITE")
        self.assertEqual(self.read_dump(100, 100), [0])

    def test_invalid_binary_and_stack_errors(self):
        self.prepare_files()
        cases = [
            ("7F", "код операции"), ("02 00", "оборвана"),
            ("94", "резервные биты"), ("14", "стек"),
            ("3C 00 00", "стек"), ("02 00 00 00 00 14", "стек"),
            ("5D", "этапу 4"),
        ]
        for hex_code, message in cases:
            with self.subTest(hex_code=hex_code):
                self.binary.write_bytes(bytes.fromhex(hex_code))
                result = self.run_vm(0, 4)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertFalse(self.dump.exists())

    def test_invalid_dump_range(self):
        self.prepare_files()
        self.binary.write_bytes(b"")
        for bounds in [(-1, 0), (4, 2)]:
            with self.subTest(bounds=bounds):
                result = self.run_vm(*bounds)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("диапазон", result.stderr)
                self.assertFalse(self.dump.exists())
