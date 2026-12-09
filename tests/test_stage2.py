"""Проверки выходного файла и вывода ассемблера."""

import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "spec.asm"
HEX_LINES = [
    "0x02, 0x6B, 0x01, 0x00, 0x00",
    "0xBC, 0x2B, 0x00",
    "0x14",
    "0x5D",
]
REFERENCE = bytes.fromhex("02 6B 01 00 00 BC 2B 00 14 5D")


def assemble(source, output, *flags):
    return subprocess.run(
        [sys.executable, "-m", "src.assembler", source, output, *flags],
        capture_output=True, text=True, cwd=ROOT,
    )


class EncodingTests(unittest.TestCase):
    def test_reference_bytes_and_count(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "program.bin"
            result = assemble(EXAMPLE, path, "--test")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(path.read_bytes(), REFERENCE)
            self.assertEqual(result.stdout.splitlines(),
                             [*HEX_LINES, "Команд: 4"])

    def test_normal_mode_and_empty_input(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "empty.asm"
            output = source.with_suffix(".bin")
            source.write_text("; пусто", encoding="utf-8")
            result = assemble(source, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), "Команд: 0")
            self.assertEqual(output.read_bytes(), b"")

    def test_maximum_operands(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "max.asm"
            output = source.with_suffix(".bin")
            source.write_text("PUSH 536870911\nREAD 2047", encoding="utf-8")
            result = assemble(source, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            expected = bytes.fromhex("82 FF FF FF 0F BC FF 03")
            self.assertEqual(output.read_bytes(), expected)

    def test_bad_source_preserves_previous_binary(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "bad.asm"
            output = source.with_suffix(".bin")
            source.write_text("WRITE\nREAD -1", encoding="utf-8")
            output.write_bytes(REFERENCE)
            result = assemble(source, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("строка 2", result.stderr)
            self.assertEqual(output.read_bytes(), REFERENCE)
