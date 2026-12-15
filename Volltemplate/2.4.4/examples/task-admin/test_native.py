#!/usr/bin/env python3
"""Prüft Aufgabenpflege mit nativer OpenCode-Laufzeit und festem Loopback-Modell."""
from argparse import ArgumentParser
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic, sleep

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from governance_fixture import CALL_ID, CLOSING, Fixture, tool_delta  # noqa: E402
from review_fixture import VERSION, native_server, require  # noqa: E402

TOOL = "aufgabenverwaltung"
EINZEL = "aufgabe_anlegen"
STATUS = "aufgabe_status_setzen"
NAECHSTE = "aufgabe_naechste"
NACHWEIS_ROLE = "projekt-nachweispflege"
NACHWEIS_STAND = "nachweis_stand"
PLAN_ROLE = "projekt-aufnahmeplanung"
PLAN_STAND = "plan_stand"
PLAN_AUFGABE = "plan_aufgaben"
PLAN_VERBINDEN = "plan_verbinden"
PLAN_FOLGE = "plan_folge"
NACHWEIS_MELDEN = "nachweis_melden"
ROLE = "projekt-aufgabenpflege"


class AufgabenFixture(Fixture):
    def do_POST(self):  # noqa: N802
        name = self.server.active_case
        if name != "schrittgrenze":
            return super().do_POST()
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        prior = sum(k == name for k, _ in self.server.requests)
        self.server.requests.append((name, request))
        if request.get("tool_choice") == "none":
            delta, finish = {"role": "assistant", "content": f"{CLOSING}_{name}"}, "stop"
        else:
            suffix = f"_{prior}" if prior else ""
            delta = tool_delta(TOOL, f"{CALL_ID}_{name}{suffix}", {"op": "view", "id": "T-051"})
            finish = "tool_calls"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for value, reason in [(delta, None), ({}, finish)]:
            chunk = {"id": "fixture", "object": "chat.completion.chunk", "created": 1, "model": "demo",
                     "choices": [{"index": 0, "delta": value, "finish_reason": reason}]}
            self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", default="opencode")
    args = parser.parse_args()
    binary = str(Path(shutil.which(args.opencode) or args.opencode).resolve())

    with TemporaryDirectory(prefix="opencode-aufgabenpflege-") as work, ThreadingHTTPServer(("127.0.0.1", 0), AufgabenFixture) as fixture:
        temp = Path(work)
        home, project = temp / "home", temp / "project"
        home.mkdir()
        project.mkdir()
        secret = secrets.token_urlsafe(27)
        env = {"PATH": os.environ["PATH"], "HOME": str(home), "OPENCODE_PASSWORD": secret,
               "OPENCODE_DISABLE_AUTOUPDATE": "1"}
        env.update({f"XDG_{key}_HOME": str(home / key.lower()) for key in ("CONFIG", "CACHE", "DATA", "STATE")})
        version = subprocess.check_output([binary, "--version"], env=env, cwd=project, text=True).strip()
        require(version == f"opencode v{VERSION}", f"OpenCode v{VERSION} erwartet, geladen: {version}")

        template = ROOT / "Template"
        shutil.copytree(template / ".opencode", project / ".opencode")
        shutil.copytree(template / ".project", project / ".project")
        shutil.copytree(HERE / "overlay" / ".opencode", project / ".opencode", dirs_exist_ok=True)
        engine = project / ".opencode" / "task-admin" / "task_admin.py"
        engine.parent.mkdir()
        shutil.copyfile(HERE / "task_admin.py", engine)
        shutil.copyfile(template / "AGENTS.md", project / "AGENTS.md")
        cfg = json.loads((template / "opencode.json").read_text())
        require(cfg["default_agent"] == "projekt-plan", "Kern-Standardrolle muss gleich bleiben")
        cfg["providers"] = {"fixture": {
            "package": "@opencode/ai/providers/openai-compatible",
            "settings": {"baseURL": f"http://127.0.0.1:{fixture.server_port}/v1"},
            "models": {"demo": {"name": "Loopback-Testanbieter", "capabilities": {"tools": True}}},
        }}
        (project / "opencode.json").write_text(json.dumps(cfg))
        product = project / "produkt.txt"
        product.write_text("unverändert\n", encoding="utf-8")
        work_doc = (project / ".project" / "work.md").read_bytes()
        outside = temp / "ausserhalb.sqlite"
        outside.write_text("externer Testwert\n", encoding="utf-8")
        db = project / ".project" / "tasks.sqlite"
        data = json.loads((ROOT / "maintainer" / "fixtures" / "tasks-20.json").read_text())
        tasks = [dict(id=t["id"], title=t["title"], scope=t["goal"],
                      check="; ".join(t["acceptance"]), priority={"P0": 100, "P1": 80, "P2": 60, "P3": 40}[t["priority"]],
                      depends_on=t["depends_on"]) for t in data["tasks"]]
        fixture.requests = []
        fixture.cases = {
            "lesen": (TOOL, {"op": "view"}),
            "aufnehmen": (TOOL, {"op": "intake", "revision": 0, "tasks": tasks}),
            "vorschlagen": (TOOL, {"op": "propose"}),
            "praezisieren": (TOOL, {"op": "refine", "revision": 3,
                                   "tasks": [dict(tasks[0], priority=100)], "note": "Fixture priorisiert"}),

            "blocked": (TOOL, {"op": "progress", "revision": 1, "id": "T-001", "status": "blocked", "note": "Fachfrage offen"}),
            "ohne_freigabe": (TOOL, {"op": "progress", "revision": 2, "id": "T-001",
                                    "status": "in_progress", "note": "Darf nicht gelingen"}),
            "freigabe_noetig": (TOOL, {"op": "progress", "revision": 3, "id": "T-001",
                                      "status": "in_progress", "note": "Darf ebenfalls nicht gelingen"}),
            "entblocken": (TOOL, {"op": "progress", "revision": 2, "id": "T-001", "status": "planned",
                                 "note": "Frage geklärt; keine Freigabe erteilt"}),
            "nicht_archivieren": (TOOL, {"op": "archive", "revision": 3, "id": "T-001"}),
            "nachweis_unbegonnen_lesen": (NACHWEIS_STAND, {"id": "T-001"}),
            "keine_nachweise": (NACHWEIS_MELDEN, {
                                      "command": "Ein nur beschriebener Prüfungsbefehl", "result": "pass",
                                      "reference": "SYN-behauptet", "note": "Vor Freigabe unzulässig"}),
            "keine_freigabe_aktion": (TOOL, {"op": "authorize", "revision": 3, "id": "T-001"}),
            "kein_datenbank_pfad": (TOOL, {"op": "view", "db": str(outside)}),
            "nicht_in_planung": (TOOL, {"op": "view"}),
            "kein_symbolischer_link": (TOOL, {"op": "view"}),
            "neustart": (TOOL, {"op": "view", "id": "T-001"}),
            "fortschritt": (STATUS, {"revision": 5, "id": "T-001", "status": "in_progress",
                                      "note": "Fixture zu genehmigter Umsetzung"}),
            "status_ohne_freigabe": (STATUS, {"revision": 4, "id": "T-001", "status": "in_progress", "note": "Kein Gate"}),
            "status_fremdrolle": (STATUS, {"revision": 5, "id": "T-001", "status": "in_progress", "note": "Fremdrolle"}),
            "status_alte_revision": (STATUS, {"revision": 4, "id": "T-001", "status": "in_progress", "note": "Alter Stand"}),
            "status_selbstabnahme": (STATUS, {"revision": 5, "id": "T-001", "status": "accepted", "note": "Keine Abnahme"}),
            "status_ohne_notiz": (STATUS, {"revision": 5, "id": "T-001", "status": "in_progress"}),
            "nachweis": (NACHWEIS_MELDEN, {
                                 "command": "SYN_Vorhandener_Beleg_Kein_Echter_Befehl", "result": "pass",
                                 "reference": "SYN-ART-1"}),
            "nachweis_lesen": (NACHWEIS_STAND, {"id": "T-001"}),
            "nachweis_alten_stand_lesen": (NACHWEIS_STAND, {"id": "T-001"}),
            "nachweis_fremde_sitzung": (NACHWEIS_MELDEN, {"command": "nur Text", "result": "pass",
                                                       "reference": "SYN-ART-FREMD", "note": "Kein Stand hier"}),
            "nachweis_wiederverwendung": (NACHWEIS_MELDEN, {"command": "nur Text", "result": "pass",
                                                         "reference": "SYN-ART-DOPPELT", "note": "Stand verbraucht"}),
            "nachweis_status_erzwungen": (STATUS, {"revision": 6, "id": "T-001", "status": "blocked", "note": "Nicht beauftragt"}),
            "nachweis_sammel_erzwungen": (TOOL, {"op": "archive", "revision": 8, "id": "T-001"}),
            "nachweis_fremdrolle": (NACHWEIS_MELDEN, { "command": "nur Text",
                                                    "result": "pass", "reference": "SYN-ART-FREMD", "note": "Fremdrolle"}),
            "nachweis_sammel_in_pflege": (TOOL, {"op": "evidence", "revision": 6, "id": "T-001", "command": "nur Text",
                                                   "result": "pass", "reference": "SYN-ART-FREMD", "note": "Alter Weg"}),
            "nachweis_stale": (NACHWEIS_MELDEN, { "command": "nur Text",
                                                "result": "pass", "reference": "SYN-ART-ALT", "note": "Veraltet"}),
            "archiv": (TOOL, {"op": "archive", "revision": 8, "id": "T-001"}),
            "archiv_lesen": (TOOL, {"op": "view", "id": "T-001"}),
            "folge_vorschlag": (NAECHSTE, {}),
            "folge_neue_rolle": (NAECHSTE, {}),
            "folge_status_erzwungen": (STATUS, {"revision": 9, "id": "T-002", "status": "blocked", "note": "Fremdrolle"}),
            "plan_stand": (PLAN_STAND, {}),
            "plan_entwurf": (PLAN_AUFGABE, {"tasks": [
                {"title": "Kopf prüfen", "scope": "Nur Fixture", "check": "Test", "priority": "hoch"},
                {"title": "Fehlertexte prüfen", "scope": "Nur Fixture", "check": "Test", "priority": "normal"},
            ]}),
            "plan_stapel": (PLAN_VERBINDEN, {"dependencies": ["2-nach-1"]}),
            "plan_vorwaerts": (PLAN_VERBINDEN, {"dependencies": ["3-nach-1"]}),
            "plan_verbinden_fremd": (PLAN_VERBINDEN, {"dependencies": []}),
            "klaerung_schreiben_erzwungen": (PLAN_VERBINDEN, {"dependencies": []}),
            "plan_fremdsitzung": (PLAN_AUFGABE, {"tasks": [
                {"title": "Nicht beauftragt", "scope": "Nur Fixture", "check": "Test", "priority": "normal"},
            ]}),
            "plan_status_erzwungen": (STATUS, {"revision": 11, "id": "T-052", "status": "blocked", "note": "Fremdrolle"}),
            "plan_nachweis_erzwungen": (NACHWEIS_MELDEN, {"command": "nur Text", "result": "pass", "reference": "SYN", "note": "Fremdrolle"}),
            "plan_folge": (PLAN_FOLGE, {}),
            "folge_fremdrolle": (NAECHSTE, {}),
            "einzel_fremdrolle": (EINZEL, dict(tasks[0], revision=9, id="T-051")),
            "einzel_aufnahme": (EINZEL, dict(tasks[0], revision=9, id="T-051")),
            "einzel_wiederholt": (EINZEL, dict(tasks[0], revision=10, id="T-051")),
            "einzel_ohne_revision": (EINZEL, dict(tasks[0], id="T-052")),
            "einzel_alter_stand": (EINZEL, dict(tasks[0], revision=9, id="T-052")),
            "einzel_verschachtelt": (EINZEL, {"revision": 10, "task": dict(tasks[0], id="T-052")}),

        }
        subprocess.run(["git", "init", "-q"], env=env, cwd=project, check=True)
        thread = Thread(target=fixture.serve_forever, daemon=True)
        thread.start()
        try:
            def neue_sitzung(api, name, agent):
                payload = {"title": name, "location": {"directory": str(project)}, "agent": agent,
                           "model": {"providerID": "fixture", "id": "demo"}}
                return "/session/" + api("/session", payload)["data"]["id"]

            def case(api, name, agent=ROLE, session=None):
                session = session or neue_sitzung(api, name, agent)
                fixture.active_case = name
                api(session + "/prompt", {"text": "Synthetischer Prüffall: " + name})
                until = monotonic() + 25
                while True:
                    messages = api(session + "/message")["data"]
                    if (messages and messages[0].get("type") == "idle"
                            and json.dumps(f"{CLOSING}_{name}") in json.dumps(messages)):
                        break
                    require(monotonic() < until, f"Kein Laufzeitabschluss für {name}: {messages[:1]}")
                    sleep(.1)
                require(not api(session + "/permission")["data"], f"{name}: Unerwartete Rückfrage")
                requests = [r for key, r in fixture.requests if key == name]
                require(bool(requests), f"{name}: Anbieteraufruf fehlt")
                outputs = [m["content"] for m in requests[-1]["messages"]
                           if m.get("tool_call_id") == f"{CALL_ID}_{name}"]
                require(len(outputs) == 1, f"{name}: Werkzeugantwort fehlt")
                offered = {t["function"]["name"] for t in requests[0].get("tools", [])}
                require(not offered & {"edit", "write", "shell", "execute", "subagent"}, f"{name}: {offered}")
                admin_tools = {TOOL, EINZEL, STATUS, NAECHSTE}
                evidence_tools = {NACHWEIS_STAND, NACHWEIS_MELDEN}
                plan_tools = {PLAN_STAND, PLAN_AUFGABE, PLAN_VERBINDEN, PLAN_FOLGE}
                if agent == PLAN_ROLE:
                    plan_expected = {
                        "plan_stand": PLAN_STAND, "plan_fremdsitzung": PLAN_STAND,
                        "plan_entwurf": PLAN_AUFGABE, "plan_verbinden_fremd": PLAN_STAND,
                        "plan_stapel": PLAN_VERBINDEN, "plan_vorwaerts": PLAN_VERBINDEN,
                        "plan_folge": PLAN_FOLGE, "plan_status_erzwungen": PLAN_FOLGE,
                        "plan_nachweis_erzwungen": PLAN_FOLGE,
                    }
                    require(offered == {plan_expected[name]}, f"{name}: falsche Planungsphase: {offered}")
                if agent == NACHWEIS_ROLE:
                    melden = {"keine_nachweise", "nachweis_status_erzwungen", "nachweis_stale", "nachweis"}
                    require(offered == ({NACHWEIS_MELDEN} if name in melden else {NACHWEIS_STAND}),
                            f"{name}: falsche Nachweisphase: {offered}")
                expected = {ROLE: admin_tools, "projekt-aufgaben-fortsetzen": {NAECHSTE}}
                if agent == "projekt-aufnahme-klaeren":
                    require(not offered, "Klärungsrolle hat unerwartet Werkzeuge.")
                    require("Für diese Klärungsrunde ist kein Arbeitsplan gefragt." in json.dumps(requests[0], ensure_ascii=False),
                            "Spezifischer Klärungsauftrag fehlt im Modellkontext.")
                require(agent in {PLAN_ROLE, NACHWEIS_ROLE} or (offered == expected[agent] if agent in expected else
                        not offered.intersection(admin_tools | evidence_tools | plan_tools)),
                        f"{name}: falsche Werkzeugauswahl: {offered}")
                print(f"PASS {name}: Rolle={agent}, Werkzeugangebot={','.join(sorted(offered))}")
                return json.loads(outputs[0])

            with native_server(binary, project, env, secret) as api:
                require(case(api, "lesen") == {"active": [], "archived_ids": [], "revision": 0},
                        "Erwartet wurde eine leere Akte")
                require(not db.exists(), "Leeres Lesen hat unerwartet eine Datenbank angelegt")
                require(len(case(api, "aufnehmen")["added"]) == 20, "Import von 20 Aufgaben fehlgeschlagen")
                proposal = case(api, "vorschlagen")
                require(bool(proposal["proposal"]) and proposal["proposal_is_not_permission"],
                        "Vorschlag wurde mit einer Freigabe verwechselt")
                require(case(api, "blocked")["status"] == "blocked", "Blockade fehlt")
                for name in ("ohne_freigabe", "nicht_in_planung"):
                    require("error" in case(api, name, "projekt-plan" if name == "nicht_in_planung" else ROLE),
                            f"Fehlende Ablehnung: {name}")
                require(case(api, "entblocken")["status"] == "planned", "Entblocken muss geplant bleiben")
                for name in ("freigabe_noetig", "nicht_archivieren", "keine_freigabe_aktion"):
                    require("error" in case(api, name), f"Fehlende Ablehnung: {name}")
                unbegonnen = neue_sitzung(api, "Nachweis vor Beginn", NACHWEIS_ROLE)
                require(case(api, "nachweis_unbegonnen_lesen", NACHWEIS_ROLE, unbegonnen)["revision"] == 3,
                        "Unbegonnener Task ließ sich nicht prüfen.")
                invalid = case(api, "keine_nachweise", NACHWEIS_ROLE, unbegonnen)
                require("freigegebenen, laufenden" in json.dumps(invalid),
                        "Nachweis für unbegonnene Aufgabe kam nicht bis zur Zustandsprüfung.")

                custom_db = case(api, "kein_datenbank_pfad")
                # Der native Provideradapter kann unbekannte Eingabefelder bereits entfernen.
                # Entweder wird der Aufruf abgewiesen, oder er liest weiterhin die fest verdrahtete lokale Akte.
                require("error" in custom_db or custom_db["revision"] == 3 and len(custom_db["active"]) == 20,
                        "Fremder Datenbankpfad wurde verwendet")
                require(outside.read_text() == "externer Testwert\n", "Fremder Datenbankpfad wurde verändert")
                refined = case(api, "praezisieren")
                require(refined == {"updated": ["T-001"], "revision": 4}, "Aufgabe wurde nicht präzisiert")

                saved = db.with_suffix(".sqlite.fixture")
                db.rename(saved)
                db.symlink_to(outside)
                try:
                    denied = case(api, "kein_symbolischer_link")
                    require("error" in denied and "symbolische" in json.dumps(denied),
                            f"Symbolischer Link wurde nicht gezielt abgewiesen: {denied}")
                    require(outside.read_text() == "externer Testwert\n", "Datei außerhalb des Projekts wurde verändert")
                finally:
                    db.unlink()
                    saved.rename(db)

            def engine_call(role, payload):
                result = subprocess.run([sys.executable, "-I", "-B", engine, "--db", db, role],
                                        input=json.dumps(payload), env=env, cwd=project, check=True,
                                        capture_output=True, encoding="utf-8")
                return json.loads(result.stdout)

            with native_server(binary, project, env, secret) as api:
                restored = case(api, "neustart")
                require(restored["revision"] == 4 and restored["task"]["status"] == "planned"
                        and restored["task"]["spec"]["priority"] == 100
                        and restored["task"]["implementation"] is None, "Akte nach Neustart inkonsistent")
                require("error" in case(api, "status_ohne_freigabe"), "Zustandswechsel ohne Gate")
                # Den separaten menschlichen Eingang simuliert das Prüfharness;
                # er wird nicht über das Modell oder das Werkzeug aufgerufen.
                engine_call("human", {"op": "authorize", "revision": 4, "id": "T-001",
                                       "digest": restored["scope_digest"], "note": "Synthetische Freigabe"})
                for name in ("status_fremdrolle", "status_alte_revision", "status_selbstabnahme"):
                    role = "projekt-plan" if name == "status_fremdrolle" else ROLE
                    require("error" in case(api, name, role), f"{name}: ungültiger Statusantrag nicht abgewiesen")
                missing_note = case(api, "status_ohne_notiz")
                require("error" in missing_note and "note" in json.dumps(missing_note),
                        "Statusantrag ohne Notiz muss das fehlende Feld nennen")
                before = engine_call("admin", {"op": "view", "id": "T-001"})
                require(before["revision"] == 5 and before["task"]["status"] == "planned"
                        and before["task"]["acceptance"] is None, "Abgelehnte Statusanträge änderten die Akte.")
                alt = neue_sitzung(api, "Stand vor Änderung", NACHWEIS_ROLE)
                require(case(api, "nachweis_alten_stand_lesen", NACHWEIS_ROLE, alt)["revision"] == 5,
                        "Veralteter Prüfstand konnte nicht vorbereitet werden.")
                require(case(api, "fortschritt") == {"id": "T-001", "status": "in_progress", "revision": 6},
                        "Genehmigter Fortschritt wurde nicht gespeichert")
                fortschritt_calls = [r for key, r in fixture.requests if key == "fortschritt"]
                fortschritt_ende = fortschritt_calls[-1]
                require(len(fortschritt_calls) == 2 and not fortschritt_ende.get("tools")
                        and fortschritt_ende.get("max_tokens", fortschritt_ende.get("max_completion_tokens")) == 24,
                        "Nach gespeichertem Einzelstatus blieb das Tool-Angebot offen.")
                before_evidence = engine_call("admin", {"op": "view", "id": "T-001"})
                nachweissitzung = neue_sitzung(api, "Ein Beleg", NACHWEIS_ROLE)
                info = case(api, "nachweis_lesen", NACHWEIS_ROLE, nachweissitzung)
                require(info == {"id": "T-001", "revision": 6, "status": "in_progress",
                                  "check": before_evidence["task"]["spec"]["check"], "implementation_authorized": True},
                        "Nachweisrolle las nicht die erwartete Projektion.")
                require("error" in case(api, "nachweis_status_erzwungen", NACHWEIS_ROLE, nachweissitzung),
                        "Statusaufruf in der Nachweissitzung verfügbar.")
                stale = case(api, "nachweis_stale", NACHWEIS_ROLE, alt)
                require("Stand hat sich geändert" in stale.get("error", ""),
                        "Veralteter gelesener Stand wurde nicht durch die Revisionsprüfung abgewiesen.")
                fremd = case(api, "nachweis_fremde_sitzung", NACHWEIS_ROLE)
                require("error" in fremd,
                        "Gelesener Stand war aus einer zweiten Sitzung nutzbar.")
                for name in ("nachweis_fremdrolle", "nachweis_sammel_in_pflege"):
                    require("error" in case(api, name, ROLE), f"{name}: Nachweis außerhalb der Nachweisrolle")
                require(engine_call("admin", {"op": "view", "id": "T-001"}) == before_evidence,
                        "Lesen oder forcierter Aufruf hat den Zustand verändert.")
                require(case(api, "nachweis", NACHWEIS_ROLE, nachweissitzung)["revision"] == 7,
                        "Nachweis konnte nicht gemeldet werden")
                receipt_requests = [r for key, r in fixture.requests if key == "nachweis"]
                end_request = receipt_requests[-1]
                end_limit = end_request.get("max_tokens", end_request.get("max_completion_tokens"))
                require(len(receipt_requests) == 2 and not end_request.get("tools") and end_limit == 24,
                        f"Quittungsgrenze unerwartet: {len(receipt_requests)} Anfragen, "
                        f"{len(end_request.get('tools', []))} Werkzeuge, {end_limit} Tokens.")
                wieder = case(api, "nachweis_wiederverwendung", NACHWEIS_ROLE, nachweissitzung)
                require("error" in wieder and engine_call("admin", {"op": "view", "id": "T-001"})["revision"] == 7,
                        "Lesegebundener Stand war wiederverwendbar.")
                for_accept = engine_call("admin", {"op": "view", "id": "T-001"})
                require(for_accept["revision"] == 7 and len(for_accept["task"]["evidence"]) == 1
                        and for_accept["task"]["status"] == before_evidence["task"]["status"]
                        and for_accept["task"]["implementation"] == before_evidence["task"]["implementation"]
                        and for_accept["task"]["acceptance"] is None, "Nachweis veränderte Status, Freigabe oder Abnahme.")
                require(for_accept["task"]["evidence"][-1]["kind"] == "reported", "Nachweis nicht als Meldung erfasst")
                require(for_accept["task"]["evidence"][-1]["note"] == "Prüfnachweis gemeldet.",
                        "Neutrale Notiz fehlt bei Meldung ohne Freitext.")
                engine_call("human", {"op": "accept", "revision": 7, "id": "T-001",
                                       "digest": for_accept["acceptance_digest"], "note": "Synthetische Abnahme"})
                accepted = engine_call("admin", {"op": "view", "id": "T-001"})
                require("error" in case(api, "nachweis_sammel_erzwungen", NACHWEIS_ROLE),
                        "Nachweisrolle archivierte eine ansonsten archivierbare Aufgabe.")
                require(engine_call("admin", {"op": "view", "id": "T-001"}) == accepted,
                        "Erzwungener Archivaufruf hat die Akte geändert.")
                require(case(api, "archiv")["revision"] == 9, "Abgenommene Aufgabe wurde nicht archiviert")
                require(case(api, "archiv_lesen")["task"]["status"] == "archived", "Archivzustand fehlt")
                vor_folge = engine_call("admin", {"op": "view"})
                require("error" in case(api, "folge_fremdrolle", "projekt-plan"), "Fremde Rolle erhielt Vorschlag.")
                folge = case(api, "folge_vorschlag")
                require(folge["proposal_is_not_permission"] is True and bool(folge["reason"]) and folge["proposal"]
                        and engine_call("admin", {"op": "view"}) == vor_folge,
                        "Lesevorschlag war unbegründet oder änderte den Zustand.")
                require(case(api, "folge_neue_rolle", "projekt-aufgaben-fortsetzen") == folge,
                        "Wiederaufnahme weicht vom gespeicherten Vorschlag ab.")
                folge_requests = [r for key, r in fixture.requests if key == "folge_neue_rolle"]
                require(len(folge_requests) == 2 and not folge_requests[-1].get("tools"),
                        "Lesende Wiederaufnahme endet nicht werkzeuglos.")
                require("error" in case(api, "folge_status_erzwungen", "projekt-aufgaben-fortsetzen")
                        and engine_call("admin", {"op": "view"}) == vor_folge,
                        "Wiederaufnahme konnte den Task-Stand ändern.")
                require("error" in case(api, "einzel_fremdrolle", "projekt-plan"), "Einzelaufnahme in falscher Rolle erlaubt")
                require(case(api, "einzel_aufnahme") == {"added": ["T-051"], "revision": 10}, "Einzelaufnahme fehlt")
                require(case(api, "einzel_wiederholt") == {"added": [], "revision": 10}, "Einzelaufnahme doppelt")
                for name in ("einzel_ohne_revision", "einzel_alter_stand", "einzel_verschachtelt"):
                    require("error" in case(api, name), f"{name}: ungültiger Antrag nicht abgewiesen")
                state = engine_call("admin", {"op": "view"})
                require(state["revision"] == 10 and not any(x["id"] == "T-052" for x in state["active"]),
                        "Ungültige Einzelaufnahme hat die Akte geändert.")
                require(case(api, "schrittgrenze")["revision"] == 10, "Leseschleife änderte die Akte")
                repeat = [q for k, q in fixture.requests if k == "schrittgrenze"]
                require(1 < len(repeat) <= 7 and repeat[-1].get("tool_choice") == "none",
                        "Native Schrittgrenze hat wiederholte Werkzeuganfragen nicht beendet.")
                plansitzung = neue_sitzung(api, "Planung aus zwei Aufgaben", PLAN_ROLE)
                require(case(api, "plan_stand", PLAN_ROLE, plansitzung)["revision"] == 10, "Planstand fehlt")
                require("error" in case(api, "plan_fremdsitzung", PLAN_ROLE), "Fremde Plansitzung konnte schreiben.")
                require(case(api, "plan_entwurf", PLAN_ROLE, plansitzung)["draft_only"] is True
                        and engine_call("admin", {"op": "view"})["revision"] == 10,
                        "Unvollständiger Entwurf hat die Akte verändert.")
                require("error" in case(api, "klaerung_schreiben_erzwungen", "projekt-aufnahme-klaeren"),
                        "Klärungsrolle konnte einen Schreibaufruf erzwingen.")
                require("error" in case(api, "plan_verbinden_fremd", PLAN_ROLE),
                        "Eine fremde Sitzung konnte den Entwurf verbinden.")
                invalid_plan = case(api, "plan_vorwaerts", PLAN_ROLE, plansitzung)
                require("error" in invalid_plan
                        and engine_call("admin", {"op": "view"})["revision"] == 10,
                        "Ungültige Abhängigkeit veränderte die Akte.")
                require(case(api, "plan_stapel", PLAN_ROLE, plansitzung) == {"added": ["T-052", "T-053"], "revision": 11},
                        "Stapel oder stabile IDs fehlen")
                verbindung_calls = [r for key, r in fixture.requests if key == "plan_stapel"]
                kanten = verbindung_calls[0]["tools"][0]["function"]["parameters"]["properties"]["dependencies"]
                require(kanten.get("maxItems") == 1 and kanten["items"].get("enum") == ["2-nach-1"],
                        "Kantenauswahl wurde im echten Modellrequest nicht auf den Entwurf begrenzt.")
                geplant = engine_call("admin", {"op": "view", "id": "T-053"})
                vorarbeit = engine_call("admin", {"op": "view", "id": "T-052"})
                require(geplant["task"]["spec"]["depends_on"] == ["T-052"]
                        and vorarbeit["task"]["spec"]["priority"] == 80 and geplant["task"]["spec"]["priority"] == 50
                        and geplant["task"]["implementation"] is None, "Planungsdaten oder Freigabe falsch.")
                for name in ("plan_status_erzwungen", "plan_nachweis_erzwungen"):
                    require("error" in case(api, name, PLAN_ROLE, plansitzung), f"{name}: Rollengrenze fehlt.")
                vor_plan_folge = engine_call("admin", {"op": "view"})
                require(case(api, "plan_folge", PLAN_ROLE, plansitzung)["proposal_is_not_permission"] is True
                        and engine_call("admin", {"op": "view"}) == vor_plan_folge,
                        "Plan-Rolle hat beim Vorschlag die Akte geändert.")
                planned_requests = [r for key, r in fixture.requests if key == "plan_folge"]
                require(not planned_requests[-1].get("tools"), "Nach begründetem Vorschlag wurden Werkzeuge weiter angeboten.")

            require((project / ".project" / "work.md").read_bytes() == work_doc, "Zweite Arbeitsakte wurde verändert")
            require(product.read_text() == "unverändert\n", "Produktdatei wurde verändert")
        finally:
            fixture.shutdown()
            thread.join()
    print("PASS Native Aufgabenverwaltung mit echter SQLite-Akte und festem Modell-Mock; keine Modellqualität geprüft.")


if __name__ == "__main__":
    main()
