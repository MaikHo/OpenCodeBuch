#!/usr/bin/env python3
"""Abnahme über die echte CLI mit separatem Prozess je Antrag."""
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("task_admin.py")


def spec(n, deps=(), priority=20):
    return {"id": f"T-{n:03}", "title": f"Teilaufgabe {n}", "scope": f"Nur Anwendungsdatei {n}",
            "check": f"Prüfung {n}", "priority": priority, "depends_on": list(deps)}


class Arbeitsakte(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.db = self.root / "tasks.sqlite"
        self.product = self.root / "produkt.txt"
        self.product.write_text("unverändert\n", encoding="utf-8")

    def raw(self, q, actor="admin"):
        return subprocess.run([sys.executable, str(SCRIPT), "--db", str(self.db), actor],
                              input=json.dumps(q).encode(), capture_output=True, timeout=9)

    def call(self, op, actor="admin", fail=False, **kwargs):
        p = self.raw({"op": op, **kwargs}, actor)
        answer = json.loads(p.stdout)
        self.assertEqual(p.returncode, 2 if fail else 0, (answer, p.stderr))
        self.assertEqual("error" in answer, fail, answer)
        return answer

    def change(self, op, actor="admin", **kwargs):
        return self.call(op, actor, revision=self.call("view")["revision"], **kwargs)

    def decision(self, op, id="T-001", **kw):
        v = self.call("view", id=id)
        field = "acceptance_digest" if op == "accept" else "scope_digest"
        params = {"digest": v[field], "note": "Fachlich am geprüften Stand bestätigt.", **kw}
        return self.call(op, "human", revision=v["revision"], id=id, **params)

    def vorbereite_arbeitsplan(self, *, extra=False):
        projekt = self.root / ".project"
        projekt.mkdir()
        self.db = projekt / "tasks.sqlite"
        work = projekt / "work.md"
        shutil.copyfile(SCRIPT.parents[2] / ".project" / "work.md", work)
        self.change("intake", tasks=[spec(1), spec(2)] if extra else [spec(1)])
        return work

    def authorize_mit_plan(self, id="T-001", target="produkt.txt"):
        if os.name != "posix":
            self.skipTest("Interaktive Bestätigung über Pseudoterminal nur auf POSIX geprüft.")
        import pty

        master, slave = pty.openpty()
        try:
            with subprocess.Popen([sys.executable, str(SCRIPT), "human", "authorize", id,
                                   "--arbeitsplan", "--datei", target], cwd=self.root, stdin=slave,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as proc:
                os.write(master, (id + "\nFachlich als Fixture bestätigt.\n").encode())
                try:
                    output = proc.communicate(timeout=10)[0].decode()
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
                    raise
                return proc.returncode, output
        finally:
            os.close(slave)
            os.close(master)

    def test_handoff_after_terminal_approval_is_readable_without_new_permission(self):
        work = self.vorbereite_arbeitsplan()
        returncode, output = self.authorize_mit_plan()
        self.assertEqual(returncode, 0, output)
        self.assertIn("Vorgesehene Änderung in .project/work.md", output)
        self.assertIsNotNone(self.call("view", id="T-001")["task"]["implementation"])
        preview = SCRIPT.parents[1] / "step-preview" / "preview.py"
        result = subprocess.run([sys.executable, str(preview), "T-001", "--file", str(work)],
                                capture_output=True, check=True, timeout=10)
        data = json.loads(result.stdout)
        self.assertFalse(data["authorized"])
        self.assertIn("produkt.txt", data["change_scope_verbatim"])
        self.assertEqual(data["expected_verification_verbatim"], "Prüfung 1")
        self.assertEqual(self.product.read_text(), "unverändert\n")

    def test_handoff_rejects_manual_work_without_approval_side_effect(self):
        work = self.vorbereite_arbeitsplan()
        own = b"# Bewusst manuell bearbeitete Arbeitsakte\n"
        work.write_bytes(own)
        returncode, output = self.authorize_mit_plan()
        self.assertEqual(returncode, 2, output)
        self.assertIn("manuell gepflegte", output)
        self.assertEqual(work.read_bytes(), own)
        self.assertIsNone(self.call("view", id="T-001")["task"]["implementation"])

    def test_handoff_rejects_path_escape_and_protected_paths(self):
        work = self.vorbereite_arbeitsplan()
        empty = work.read_bytes()
        for target in (".", "../extern.txt", ".project/work.md", "src/.env.local", "src/.git/config"):
            returncode, output = self.authorize_mit_plan(target=target)
            self.assertEqual(returncode, 2, output)
        self.assertEqual(work.read_bytes(), empty)
        self.assertIsNone(self.call("view", id="T-001")["task"]["implementation"])

    def test_handoff_replaces_only_a_completed_unchanged_generated_plan(self):
        work = self.vorbereite_arbeitsplan(extra=True)
        returncode, output = self.authorize_mit_plan()
        self.assertEqual(returncode, 0, output)
        before = work.read_bytes()
        returncode, output = self.authorize_mit_plan(id="T-002")
        self.assertEqual(returncode, 2, output)
        self.assertEqual(before, work.read_bytes())
        self.change("progress", id="T-001", status="in_progress", note="Separat begonnen")
        self.change("evidence", id="T-001", command="Fixture", result="pass", reference="Test", note="Ergebnis vorhanden")
        self.decision("accept")
        returncode, output = self.authorize_mit_plan(id="T-002")
        self.assertEqual(returncode, 0, output)
        self.assertIn("| T-002 |", work.read_text())

    def test_model_channel_cannot_request_handoff_flag(self):
        work = self.vorbereite_arbeitsplan()
        before = work.read_bytes()
        denied = subprocess.run([sys.executable, str(SCRIPT), "admin", "--arbeitsplan", "--datei", "produkt.txt"],
                                input=b"{}", cwd=self.root, capture_output=True, timeout=10)
        self.assertEqual(denied.returncode, 2)
        self.assertEqual(before, work.read_bytes())
        self.assertIsNone(self.call("view", id="T-001")["task"]["implementation"])

    def run_to_evidence(self):
        self.change("intake", tasks=[spec(1), spec(2, ["T-001"], 95)])
        self.decision("authorize")
        self.change("progress", id="T-001", status="in_progress", note="Freigegebenen Step begonnen.")
        return dict(id="T-001", command="python3 prüfe.py", reference="Diff A; Protokoll B", note="Exitcode laut Protokoll")

    def test_20_tasks_prio_and_fresh_resume_then_archive_unlocks(self):
        tasks = [spec(1, priority=60), spec(2, ["T-001"], 100), spec(3, priority=59)] + [
            spec(i, [f"T-{i-1:03}"], 90) for i in range(4, 21)]
        self.assertEqual(len(self.change("intake", tasks=tasks)["added"]), 20)
        self.assertEqual(len(self.call("view")["active"]), 20)
        self.assertEqual(self.call("propose")["proposal"]["id"], "T-001")
        self.decision("authorize")
        self.change("progress", id="T-001", status="in_progress", note="Beginn nach Freigabe.")
        self.assertEqual(self.call("propose")["proposal"]["status"], "in_progress")
        self.change("evidence", id="T-001", command="python3 prüfe.py", result="pass",
                    reference="Git-Diff A + Protokoll B", note="Gemeldeter Exitcode 0")
        self.assertEqual(self.call("propose")["awaiting_acceptance"], ["T-001"])
        self.assertEqual(self.call("propose")["proposal"]["id"], "T-003")
        self.decision("accept")
        self.change("archive", id="T-001")
        self.assertEqual(self.call("view")["archived_ids"], ["T-001"])
        self.assertEqual(self.call("propose")["proposal"]["id"], "T-002")
        self.assertEqual(self.call("view", id="T-001")["task"]["evidence"][0]["kind"], "reported")
        self.assertEqual(self.product.read_text(), "unverändert\n")

    def test_reject_unknown_dependencies_and_cycles_atomically(self):
        self.change("intake", fail=True, tasks=[spec(1), spec(2, ["T-009"])])
        self.change("intake", fail=True, tasks=[spec(1, ["T-002"]), spec(2, ["T-001"])])
        self.assertEqual(self.call("view")["active"], [])
        self.assertEqual(self.call("view")["revision"], 0)

    def test_admin_cannot_forge_gates_or_archive(self):
        self.change("intake", tasks=[spec(1)])
        v = self.call("view", id="T-001")
        for op, d in [("authorize", v["scope_digest"]), ("accept", v["acceptance_digest"]), ("revoke", v["scope_digest"])]:
            self.call(op, revision=v["revision"], id="T-001", digest=d, note="unecht", fail=True)
        self.change("progress", id="T-001", status="in_progress", note="nicht erlaubt", fail=True)
        self.change("evidence", id="T-001", command="touch produkt.txt", result="pass",
                    reference="falsch", note="falsch", fail=True)
        self.change("archive", id="T-001", fail=True)
        self.change("progress", id="T-001", status="accepted", note="nicht erlaubt", fail=True)

    def test_review_checks_revision_checksum_and_latest_result(self):
        e = self.run_to_evidence()
        v = self.call("view", id="T-001")
        self.change("evidence", result="fail", **e)
        self.call("accept", "human", id="T-001", revision=v["revision"],
                  digest=v["acceptance_digest"], note="Stand veraltet", fail=True)
        self.decision("accept", fail=True)
        self.change("evidence", result="pass", **e)
        self.decision("accept", digest="falsch", fail=True)
        self.decision("accept")
        self.change("evidence", result="pass", fail=True, **e)

    def test_repeat_and_stale_mutations_do_not_duplicate_history(self):
        specs = [spec(1)]
        first = self.change("intake", tasks=specs)
        self.assertEqual(self.change("intake", tasks=specs), {"revision": first["revision"], "added": []})
        self.call("intake", revision=0, tasks=[spec(2)], fail=True)
        self.change("intake", tasks=[spec(1, priority=50), spec(2)], fail=True)
        self.assertEqual([x["id"] for x in self.call("view")["active"]], ["T-001"])
        self.assertEqual(len(self.call("view", id="T-001")["task"]["history"]), 1)

    def test_concurrent_updates_only_one_revision_wins(self):
        with tempfile.TemporaryFile() as x, tempfile.TemporaryFile() as y:
            children = []
            for n, file in [(1, x), (2, y)]:
                p = subprocess.Popen([sys.executable, str(SCRIPT), "--db", str(self.db), "admin"],
                                     stdin=subprocess.PIPE, stdout=file, stderr=subprocess.PIPE)
                p.stdin.write(json.dumps({"op": "intake", "revision": 0, "tasks": [spec(n)]}).encode())
                p.stdin.close()
                children.append(p)
            codes = []
            for child in children:
                codes.append(child.wait(timeout=10))
                child.stderr.close()
            self.assertEqual(sorted(codes), [0, 2])
        self.assertEqual(len(self.call("view")["active"]), 1)

    def test_block_reopen_and_revocation_require_a_new_authorization(self):
        e = self.run_to_evidence()
        self.change("evidence", result="pass", **e)
        self.decision("revoke")
        self.assertIsNone(self.call("propose")["proposal"])
        self.change("progress", id="T-001", status="planned", note="Hindernis geklärt.")
        self.change("progress", id="T-001", status="in_progress", note="Frühstart", fail=True)
        self.decision("authorize")
        self.change("progress", id="T-001", status="in_progress", note="Neuer genehmigter Versuch.")
        self.decision("accept", fail=True)
        self.assertEqual(self.call("view", id="T-001")["task"]["history"][-5]["op"], "prior_evidence")

    def test_evidence_is_data_not_a_command(self):
        e = self.run_to_evidence()
        e["command"] = f"rm {self.product}"
        self.change("evidence", result="not_run", **e)
        self.assertTrue(self.product.exists())
        self.decision("accept", fail=True)
        self.assertEqual(self.call("view", id="T-001")["task"]["evidence"][0]["command"], e["command"])

    def test_refine_unapproved_tasks_and_prevent_changes_after_approval(self):
        self.change("intake", tasks=[spec(1), spec(2)])
        self.change("refine", note="Schnittstelle zuerst", tasks=[spec(2, ["T-001"], 95)])
        self.assertEqual(self.call("propose")["proposal"]["id"], "T-001")
        self.change("refine", fail=True, note="Zyklus", tasks=[spec(1, ["T-002"])])
        self.assertEqual(self.call("view", id="T-001")["task"]["spec"], spec(1))
        self.decision("authorize")
        self.change("refine", fail=True, note="Scope bleibt gebunden", tasks=[spec(1, priority=80)])

    def test_archive_replay_keeps_revision(self):
        e = self.run_to_evidence()
        self.change("evidence", result="pass", **e)
        self.decision("accept")
        first = self.change("archive", id="T-001")
        self.assertEqual(first, self.change("archive", id="T-001"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
