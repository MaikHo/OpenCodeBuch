#!/usr/bin/env python3
"""Prüft die Importvorschau und die genaue Import-Schnittstelle des Aufgabenbuchs (#4) mit temporären Testdaten."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

EXAMPLE = Path(__file__).resolve().parent
LEDGER = EXAMPLE.parent / "task-ledger" / "ledger.py"


class Intake(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        for label in ("ledger", "links", "candidates"):
            (self.root / (label + ".json")).write_bytes((EXAMPLE / "fixtures" / (label + ".json")).read_bytes())
        self.rows = self.load("candidates")
        self.links = self.load("links")
        self.ledger = self.load("ledger")

    def load(self, label):
        return json.loads((self.root / (label + ".json")).read_text())

    def save(self, label, value):
        (self.root / (label + ".json")).write_text(json.dumps(value))

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.root.iterdir()}

    def run_preview(self, expected=0, error=None):
        original = self.snapshot()
        result = subprocess.run(
            [sys.executable, str(EXAMPLE / "preview.py"), "--ledger", str(self.root / "ledger.json"),
             "--links", str(self.root / "links.json"), "--candidates", str(self.root / "candidates.json")],
            cwd=self.root, capture_output=True, text=True, timeout=5,
        )
        self.assertEqual(self.snapshot(), original, "Probelauf hat Dateien verändert")
        self.assertEqual(result.returncode, expected, result.stderr)
        if expected:
            self.assertEqual(result.stdout, "", "Abgewiesene Sammelprüfung hat einen Teilimport ausgegeben")
            self.assertIn(error, result.stderr)
            return None
        return json.loads(result.stdout)

    def test_split_preview_dedupes_and_resolves_dependencies(self):
        report = self.run_preview()
        self.assertTrue(report["dry_run"])
        self.assertEqual(report["authorization"], "none")
        self.assertEqual(report["results"][0]["matched_by"], ["stable source", "normalized title/scope"])
        rows = report["ledger_import_proposal"]
        self.assertEqual([x["id"] for x in rows], ["T-002", "T-003"])
        self.assertEqual([x["depends_on"] for x in rows], [["T-001"], ["T-002"]])
        self.assertTrue(all(x["status"] == "proposed" and x["completion_evidence"] is None for x in rows))
        self.assertTrue(all(x["actual_verification"] == "not_run" for x in report["review_notes"].values()))

    def test_normalization_can_catch_changed_source_reference(self):
        self.rows[0]["sources"] = ["SECOND-SPEC#header"]
        self.rows[0]["title"] = "ｃｓｖ-ＫＯＰＦ   PRÜFEN"
        self.rows[0]["scope"] = [" validierung  AM csv-eingang "]
        self.save("candidates", self.rows)
        result = self.run_preview()["results"][0]
        self.assertEqual(result["task_id"], "T-001")
        self.assertEqual(result["matched_by"], ["normalized title/scope"])

    def test_matching_source_but_renamed_scope_is_rejected(self):
        self.rows[0]["scope"] = ["Datenbankmigration"]
        self.save("candidates", self.rows)
        self.run_preview(2, "Gleicher Quellbezug, aber anderer Titel oder Umfang")

    def test_stable_and_normalized_matches_to_different_tasks_fail_closed(self):
        existing = copy.deepcopy(self.ledger["tasks"][0])
        existing.update(id="T-002", title="Importdiagnose begrenzen")
        self.ledger["tasks"].append(existing)
        self.links["T-002"] = {
            "scope": ["CSV-Importdiagnose"], "sources": ["OTHER#diagnostics"], "external_url": None,
        }
        candidate = self.rows[1]
        candidate.update(sources=["REQ-CSV-004#header"], depends_on=[])
        self.save("ledger", self.ledger)
        self.save("links", self.links)
        self.save("candidates", [candidate])
        self.run_preview(2, "Quellbezug widerspricht normalisiertem Titel und Umfang")

    def test_changed_goal_and_batch_dupe_fail_closed(self):
        self.rows[0]["goal"] = "Den Import vollständig ersetzen"
        self.save("candidates", self.rows)
        self.run_preview(2, "ein anderes Ziel")
        duplicate = copy.deepcopy(self.rows[1])
        duplicate["key"] = "D-OTHER-DIAG"
        self.rows.append(duplicate)
        self.save("candidates", self.rows)
        self.run_preview(2, "Mögliche Dublette in derselben Eingabe")

    def test_missing_provenance_and_invalid_graph_fail_closed(self):
        self.save("links", {})
        self.run_preview(2, "Gleicher Titel ohne belegten Umfang oder Quellbezug")
        self.save("links", self.links)
        self.rows[1]["depends_on"] = ["D-REGRESSION"]
        self.save("candidates", self.rows)
        self.run_preview(2, "Zyklus in den Abhängigkeiten")
        self.rows[1]["depends_on"] = ["D-ABSENT"]
        self.save("candidates", self.rows)
        self.run_preview(2, "Unbekannte Abhängigkeit")

    def test_status_is_never_copied_from_external_metadata(self):
        self.links["T-001"]["status"] = "closed"
        self.save("links", self.links)
        self.run_preview(2, "Verknüpfungsfelder müssen scope, sources und external_url sein")
        self.links["T-001"].pop("status")
        self.links["T-001"]["external_url"] = "https://user:test@example.invalid/team/project/-/issues/17"
        self.save("links", self.links)
        self.run_preview(2, "Ungültiger Umfang, Quellbezug oder Ticket-URL")

    def test_manually_approved_synthetic_import_and_repeat_preview(self):
        report = self.run_preview()
        import_json = self.root / "human-reviewed-import.json"
        import_json.write_text(json.dumps(report["ledger_import_proposal"]))
        subprocess.run(
            [sys.executable, str(LEDGER), "--file", str(self.root / "ledger.json"), "import",
             "--expect", report["ledger_revision"], str(import_json)],
            capture_output=True, text=True, timeout=5, check=True,
        )
        self.save("links", self.links | report["link_proposal"])
        checked = self.run_preview()
        self.assertTrue(all(result["result"] == "already_known" for result in checked["results"]))
        self.assertEqual(checked["ledger_import_proposal"], [])
        self.assertEqual(self.load("ledger")["selected_task"], None)


if __name__ == "__main__":
    unittest.main()
