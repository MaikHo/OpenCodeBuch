#!/usr/bin/env python3
"""Prüft echte CLI-Aufrufe mit temporären Aufgabenbüchern und einer Testdatei mit 20 Aufgaben."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
FIXTURE = HERE.parents[2] / "maintainer" / "fixtures" / "tasks-20.json"


def proposed(key, *deps):
    return dict(id=key, title="Synthetische Task", goal="Fixture prüfen", acceptance=["Ergebnis stimmt"],
                depends_on=list(deps), priority="P2", status="proposed", blocker=None, completion_evidence=None)


class LedgerCLI(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.path = self.root / "tasks.json"

    def run_cli(self, *args, error=None):
        proc = subprocess.run([sys.executable, HERE / "ledger.py", "--file", self.path, *args],
                              capture_output=True, text=True, encoding="utf-8", timeout=5)
        if error is not None:
            self.assertEqual(proc.returncode, 2, proc)
            self.assertIn(error, proc.stderr)
            return
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def revise(self, *args, error=None):
        return self.run_cli(*args, "--expect", self.run_cli("validate")["revision"], error=error)

    def input(self, filename, data):
        p = self.root / filename
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    def import_rows(self, rows, error=None):
        return self.revise("import", self.input("incoming.json", rows), error=error)

    def test_existing_fixture_readiness_and_fresh_resume(self):
        shutil.copyfile(FIXTURE, self.path)
        before = self.path.read_bytes()
        self.assertEqual(self.run_cli("validate")["task_count"], 20)
        page = self.run_cli("list", "--limit", "3", "--offset", "1")
        self.assertEqual((page["total"], len(page["tasks"])), (20, 3))
        self.assertEqual([x["id"] for x in self.run_cli("list", "--ready")["tasks"]], ["T-003", "T-010"])
        self.assertEqual(self.run_cli("show", "T-012")["task"]["status"], "blocked")
        self.assertIsNone(self.run_cli("show", "T-013")["suggested_step"])
        for _ in range(2):  # Je ein neuer Prozess; keine OpenCode-Sitzung beteiligt.
            resume = self.run_cli("resume")
            self.assertEqual(resume["task"]["id"], "T-010")
            self.assertEqual(resume["suggested_step"], "T-010-S02")
            self.assertFalse(resume["authorized"])
        self.assertEqual(self.path.read_bytes(), before)

    def test_lifecycle_and_explicit_next_selection(self):
        self.run_cli("init")
        self.run_cli("init", error="existiert bereits")
        created = self.revise("create", "--title", "Start", "--goal", "Testdaten prüfen",
                              "--acceptance", "Drei Ergebnisse stimmen")
        self.assertEqual(created["task_id"], "T-001")
        self.import_rows([proposed("T-020", "T-001"), proposed("T-010", "T-020")])
        self.assertEqual(self.revise("create", "--title", "Neu", "--goal", "Mehr testen",
                                     "--acceptance", "Testdatei lesbar")["task_id"], "T-021")
        plan = self.input("steps.json", [{"scope": "Kleine Änderung", "verify": "Fixture vergleichen"},
                                        {"scope": "Doku ergänzen", "verify": "Link prüfen"}])
        for key in ("T-001", "T-020"):
            self.revise("plan", key, plan)
        self.revise("select", "T-020")
        self.assertIsNone(self.run_cli("resume")["suggested_step"])
        self.revise("record-step", "T-020", "T-020-S01", "--evidence", "unzulässig", error="derzeit nicht zulässig")
        self.revise("select", "T-001")
        self.revise("block", "T-001", "--reason", "Stakeholder-Entscheid fehlt")
        self.assertIsNone(self.run_cli("resume")["suggested_step"])
        self.revise("record-step", "T-001", "T-001-S01", "--evidence", "unzulässig", error="derzeit nicht zulässig")
        self.revise("unblock", "T-001")
        self.assertEqual(self.run_cli("resume")["suggested_step"], "T-001-S01")
        self.revise("record-step", "T-001", "T-001-S02", "--evidence", "übersprungen", error="derzeit nicht zulässig")
        for idx in (1, 2):
            self.revise("complete", "T-001", "--evidence", "noch nicht vollständig", error="Abschluss erfordert")
            result = self.revise("record-step", "T-001", f"T-001-S{idx:02d}", "--evidence", f"SYN-E{idx}")
            self.assertFalse(result["authorized"])
        self.revise("complete", "T-001", "--evidence", "SYN-Task-Akzeptanz")
        after = self.run_cli("resume")
        self.assertEqual(after["task"]["id"], "T-001")
        self.assertEqual(after["task"]["status"], "done")
        self.assertIsNone(after["suggested_step"])
        self.assertEqual([x["id"] for x in self.run_cli("list", "--ready")["tasks"]], ["T-020"])

    def test_refused_import_is_unchanged(self):
        self.run_cli("init")
        self.import_rows([proposed("T-001")])
        before = self.path.read_bytes()
        for rows, error in [
            ([proposed("T-001")], "Doppelte Aufgaben-ID"),
            ([proposed("T-006"), proposed("T-006")], "Doppelte Aufgaben-ID"),
            ([proposed("T-002", "T-999")], "Unbekannte Abhängigkeit oder Selbstbezug"),
            ([proposed("T-002", "T-002")], "Unbekannte Abhängigkeit oder Selbstbezug"),
            ([proposed("T-002", "T-003"), proposed("T-003", "T-002")], "Zyklus in den Abhängigkeiten"),
            ([proposed("T-002", "T-001", "T-001")], "Ungültige oder doppelte Abhängigkeiten"),
            ([dict(proposed("T-002"), status="done")], "Reguläre Importe müssen den Status proposed haben"),
            ([dict(proposed("T-003"), approved=True)], "Fehlende oder unbekannte Aufgabenfelder"),
        ]:
            with self.subTest(error=error):
                self.import_rows(rows, error=error)
                self.assertEqual(self.path.read_bytes(), before)

    def test_stale_writes_lock_and_invalid_plan(self):
        self.run_cli("init")
        revision = self.run_cli("validate")["revision"]
        self.import_rows([proposed("T-002")])
        before = self.path.read_bytes()
        self.run_cli("select", "T-002", "--expect", revision, error="Veraltete Aufgabenbuch-Revision")
        lock = self.path.with_name(self.path.name + ".lock")
        lock.write_text("Testsperre", encoding="utf-8")
        self.revise("select", "T-002", error="Aufgabenbuch gesperrt")
        self.assertEqual(lock.read_text(encoding="utf-8"), "Testsperre")
        lock.unlink()
        self.revise("plan", "T-002", self.input("bad.json", [{"scope": "x", "verify": ""}]),
                    error="Schrittumfang und vorgesehene Prüfung sind erforderlich")
        self.assertEqual(self.path.read_bytes(), before)

    def test_resume_after_interrupted_implementation_does_not_replay(self):
        shutil.copyfile(FIXTURE, self.path)
        ledger_before = self.path.read_bytes()
        product = self.root / "synthetic-importer.txt"
        product.write_text("before\n", encoding="utf-8")
        worker = subprocess.run(
            [sys.executable, "-c",
             "from pathlib import Path; import os, sys; "
             "Path(sys.argv[1]).write_text('after\\n', encoding='utf-8'); os._exit(17)",
             str(product)], timeout=5,
        )
        self.assertEqual(worker.returncode, 17)
        self.assertEqual(product.read_text(encoding="utf-8"), "after\n")
        # Ein neuer Prozess liest nur das Aufgabenbuch. Er leitet aus einer
        # möglichen Produktänderung keine Prüfung ab und wiederholt den Auftrag nicht.
        recovered = self.run_cli("resume")
        self.assertEqual(recovered["task"]["id"], "T-010")
        self.assertEqual(recovered["suggested_step"], "T-010-S02")
        self.assertFalse(recovered["authorized"])
        self.assertEqual(self.path.read_bytes(), ledger_before)
        self.assertEqual(product.read_text(encoding="utf-8"), "after\n")

    def test_resume_does_not_restore_authorization_from_saved_metadata(self):
        doc = json.loads(FIXTURE.read_bytes())
        broken = copy.deepcopy(doc)
        but = next(t for t in broken["tasks"] if t["id"] == "T-010")
        but["steps"][1]["approved"] = True
        self.path.write_text(json.dumps(broken), encoding="utf-8")
        self.run_cli("resume", error="Ungültige Schrittfelder")
        self.path.write_text(json.dumps(doc), encoding="utf-8")
        self.assertFalse(self.run_cli("resume")["authorized"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
