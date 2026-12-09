"""Проверки языка и режима показа внутреннего представления."""

import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.assembly import parse

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "spec.asm"
FIELDS = ["A=2, B=726", "A=60, B=87", "A=20", "A=93"]


class AssemblyTests(unittest.TestCase):
    def test_reference_program_fields(self):
        instructions = parse(EXAMPLE.read_text(encoding="utf-8"))
        self.assertEqual([item.fields() for item in instructions], FIELDS)

    def test_whitespace_comments_case_and_hex(self):
        source = "; заголовок\n\tpush  0x2D6 ; число\n\n  wRiTe\t"
        self.assertEqual([i.fields() for i in parse(source)], FIELDS[::2])

    def test_unsigned_operand_limits(self):
        for name, width in (("PUSH", 29), ("READ", 11)):
            for value in (0, (1 << width) - 1):
                with self.subTest(name=name, value=value):
                    self.assertEqual(parse(f"{name} {value}")[0].b, value)
            for value in (-1, 1 << width):
                with self.subTest(name=name, value=value):
                    with self.assertRaisesRegex(ValueError, "строка 2"):
                        parse(f"\n{name} {value}")

    def test_invalid_instructions_report_source_line(self):
        for line in ("POP", "PUSH", "READ xx", "WRITE 1", "POW 1", "PUSH 1 2"):
            with self.subTest(line=line):
                with self.assertRaisesRegex(ValueError, "строка 3"):
                    parse(f"; первая\n\n{line}")

    def test_empty_program(self):
        self.assertEqual(parse("; комментарий\n"), [])

    def test_cli_displays_reference_fields(self):
        with TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, "-m", "src.assembler",
                 str(EXAMPLE), str(Path(tmp) / "out.bin"), "--test"],
                capture_output=True, text=True, check=True,
            )
        self.assertEqual(result.stdout.splitlines()[:len(FIELDS)], FIELDS)
