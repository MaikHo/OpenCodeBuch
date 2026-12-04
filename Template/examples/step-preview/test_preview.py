#!/usr/bin/env python3
"""Run the optional Step projection against synthetic work files."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
HEADER = (
    "| Step ID | Änderung und Scope / Change and scope | Prüfung / Expected verification "
    "| Status | Beleg / Actual evidence |\n|---|---|---|---|---|\n"
)


class Preview(unittest.TestCase):
    def invoke(self, contents, step="T-001", expected=0):
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "work.md"
            raw = contents.encode("utf-8")
            file.write_bytes(raw)
            result = subprocess.run(
                [sys.executable, HERE / "preview.py", step, "--file", file],
                capture_output=True, encoding="utf-8", timeout=5,
            )
            self.assertEqual(result.returncode, expected, result.stderr)
            self.assertEqual(file.read_bytes(), raw)
            return result

    def test_exact_row_and_no_approval(self):
        clean = (
            "# Test\n\n- **Akzeptanz / Acceptance:** Kopfzeile A,B,C.\n\n"
            + HEADER + "| T-001 | Nur src/header.txt | Prüfe gegen tests/header.txt | planned | — |\n"
        )
        out = json.loads(self.invoke(clean).stdout)
        self.assertEqual(out["change_scope_verbatim"], "Nur src/header.txt")
        self.assertEqual(out["expected_verification_verbatim"], "Prüfe gegen tests/header.txt")
        self.assertFalse(out["authorized"])
        self.assertEqual(out["source_line"], 7)
        self.assertEqual(out["source_revision_sha256"], hashlib.sha256(clean.encode()).hexdigest())

    def test_missing_and_blocked_do_not_yield_partial_preview(self):
        tests = [
            ("| T-002 | Scope | Check | planned | — |", "no matching row"),
            ("| T-001 | Scope | — | planned | — |", "missing scope"),
            ("| T-001 | Scope | Check | blocked | — |", "do not treat as executable"),
            ("| T-001 | Scope | Check | verified | — |", "do not treat as executable"),
        ]
        for row, error in tests:
            with self.subTest(row=row):
                out = self.invoke(HEADER + row, expected=2)
                self.assertIn(error, out.stderr)
                self.assertEqual(out.stdout, "")

    def test_duplicate_and_ambiguous_fail_closed(self):
        row = "| T-001 | Scope | Check | planned | — |\n"
        for text, error in [
            (HEADER + row + row, "duplicate"),
            (HEADER + row + "\n" + HEADER + row, "exactly one"),
            (HEADER + "| T-001 | scope | extra | Check | planned | — |", "ambiguous"),
        ]:
            with self.subTest(error=error):
                out = self.invoke(text, expected=2)
                self.assertIn(error, out.stderr)
                self.assertEqual(out.stdout, "")

    def test_ignore_example_table_in_code_fence(self):
        dummy = "| T-001 | wrong | wrong | planned | — |\n"
        real = "| T-001 | right | real test | planned | — |\n"
        data = "```md\n" + HEADER + dummy + "```\n\n" + HEADER + real
        self.assertEqual(json.loads(self.invoke(data).stdout)["expected_verification_verbatim"], "real test")


if __name__ == "__main__":
    unittest.main(verbosity=2)
