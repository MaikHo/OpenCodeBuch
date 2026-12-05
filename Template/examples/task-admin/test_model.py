#!/usr/bin/env python3
"""Schmaler Echtmodell-Check: Aufnahme und Wiederaufnahme in frischem OpenCode."""
import argparse
from contextlib import contextmanager
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import ip_address
import json
from pathlib import Path
import os
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from threading import Thread
from time import monotonic, sleep
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from review_fixture import native_server  # noqa: E402

ROLE = "projekt-aufgabenpflege"
NACHWEIS_ROLE = "projekt-nachweispflege"
PLAN_ROLE = "projekt-aufnahmeplanung"
KLAER_ROLE = "projekt-aufnahme-klaeren"
FORTSETZEN_ROLE = "projekt-aufgaben-fortsetzen"


def read_state(path):
    if not path.exists():
        return {"tasks": {}}
    with sqlite3.connect(path) as db:
        table = db.execute("SELECT 1 FROM sqlite_master WHERE name='akte'").fetchone()
        row = db.execute("SELECT zustand FROM akte WHERE id=1").fetchone() if table else None
        return json.loads(row[0]) if row else {"tasks": {}}



@contextmanager
def protokoll(endpoint, ohne_thinking, temperatur):
    """Leitet nur den Loopback-Modellaufruf weiter und zählt Struktur, keinen Inhalt."""
    u = urlsplit(endpoint)
    beobachtet = []
    modus = {"kompakter_intake": False}

    class Relay(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_POST(self):
            if self.path != "/v1/chat/completions":
                self.send_error(404)
                return
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 1_000_000:
                self.send_error(413)
                return
            body = json.loads(self.rfile.read(size))
            if ohne_thinking:
                body["reasoning_effort"] = "none"
            if temperatur is not None:
                body["temperature"] = temperatur
            if modus["kompakter_intake"]:
                for t in body.get("tools", []):
                    fun = t["function"]
                    if fun["name"] != "aufgabenverwaltung":
                        continue
                    fun["description"] = "Genau eine neue Aufgabe in der lokalen Akte speichern."
                    params = fun["parameters"]
                    props = params["properties"]
                    params["properties"] = {k: props[k] for k in ("op", "revision", "tasks")}
                    params["required"] = ["op", "revision", "tasks"]
                    props["op"]["enum"] = ["intake"]
                    props["tasks"]["maxItems"] = 1
            row = {
                "angebot": [x["function"]["name"] for x in body.get("tools", [])],
                "aufgerufen": [],
                "argument_bytes": 0,
                "tool_resultate": sum(x.get("role") == "tool" for x in body.get("messages", [])),
                "ende": [],
                "kurzes_schema": modus["kompakter_intake"],
            }
            beobachtet.append(row)
            conn = HTTPConnection(u.hostname, u.port, timeout=300)
            try:
                conn.request("POST", self.path, json.dumps(body).encode(), {"Content-Type": "application/json"})
                result = conn.getresponse()
                row["http"] = result.status
                self.send_response(result.status)
                self.send_header("Content-Type", result.getheader("Content-Type", "application/json"))
                self.end_headers()
                for line in result:
                    if line.startswith(b"data:") and line.strip() != b"data: [DONE]":
                        d = json.loads(line[5:])
                        for c in d.get("choices", []):
                            if c.get("finish_reason"):
                                row["ende"].append(c["finish_reason"])
                            for call in (c.get("delta") or {}).get("tool_calls", []) or []:
                                f = call.get("function") or {}
                                if f.get("name"):
                                    row["aufgerufen"].append(f["name"])
                                row["argument_bytes"] += len((f.get("arguments") or "").encode())
                    self.wfile.write(line)
                    self.wfile.flush()
            except (OSError, ValueError):
                row["unterbrochen"] = True
            finally:
                conn.close()

    with ThreadingHTTPServer(("127.0.0.1", 0), Relay) as relay:
        thread = Thread(target=relay.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{relay.server_port}/v1", beobachtet, modus
        finally:
            relay.shutdown()
            thread.join(timeout=3)

def evidence_only(before, after, task_id, reference):
    """Prüft die zulässige Nebenwirkung dieser Phase unabhängig vom Chat."""
    orig, now = before["tasks"][task_id], after.get("tasks", {}).get(task_id, {})
    records = now.get("evidence", [])
    if len(records) != len(orig["evidence"]) + 1:
        return False
    expected = json.loads(json.dumps(before))
    expected["revision"] += 1
    # Der Store ergänzt ein normales Verlaufsereignis mit Notiz und Revision.
    event = {"op": "evidence", "note": records[-1].get("note"), "revision": expected["revision"]}
    expected["tasks"][task_id]["evidence"].append(records[-1])
    expected["tasks"][task_id]["history"].append(event)
    return (after == expected and records[-1].get("result") == "pass" and
            records[-1].get("reference") == reference and records[-1].get("kind") == "reported")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", default="opencode")
    parser.add_argument("--url", default="http://127.0.0.1:11434/v1")
    parser.add_argument("--model", default="qwen3:1.7b")
    parser.add_argument("--timeout", type=int, default=110)
    parser.add_argument("--temperatur", type=float, help="Fester Stichprobenwert für den kontrollierten Vergleich.")
    parser.add_argument("--qwen-kurzprofil", action="store_true",
                        help="Separater Qwen3-Fall: kurze, explizite Tool-Anweisung mit /no_think.")
    parser.add_argument("--lebenszyklus", action="store_true", help="Zusätzlich Nachweis, Archiv und Folgeaufgabe prüfen.")
    parser.add_argument("--statusprobe", action="store_true", help="Nur Statuswechsel auf separat vorbereiteter Test-Akte beginnen.")
    parser.add_argument("--nachweisprobe", action="store_true", help="Nachweisrolle mit separat vorbereiteter Akte prüfen.")
    parser.add_argument("--archivprobe", action="store_true", help="Echte Archivierung nach separater Fixture-Abnahme prüfen.")
    parser.add_argument("--planprobe", action="store_true", help="Aus einem fachlichen Auftrag planen, ohne IDs und Revisionsnummern vorzugeben.")
    parser.add_argument("--klaerprobe", action="store_true", help="Eine fachliche Rückfrage in der werkzeuglosen Klärungsrolle ohne Aktenänderung prüfen.")
    parser.add_argument("--statuswerkzeug", action="store_true", help="Für Fortschritt das schmale Werkzeug statt der allgemeinen Aktion verwenden.")
    parser.add_argument("--isoliert", action="store_true", help="Einen Lese- und einen Einzel-Intake-Aufruf getrennt prüfen.")
    parser.add_argument("--einzelwerkzeug", action="store_true", help="Native Einzelaufnahme mit aufgabe_anlegen testen.")
    parser.add_argument("--kompakter-intake", action="store_true", help="Nur im isolierten Auftrag das sichtbare Intake-Schema verengen.")
    parser.add_argument("--ohne-thinking", action="store_true", help="Ollamas HTTP-Parameter reasoning_effort=none setzen.")
    args = parser.parse_args()
    if args.temperatur is not None and not 0 <= args.temperatur <= 2:
        parser.error("Temperatur muss zwischen 0 und 2 liegen.")
    if args.einzelwerkzeug and (not (args.isoliert or args.lebenszyklus) or args.kompakter_intake):
        parser.error("--einzelwerkzeug erfordert --isoliert oder --lebenszyklus ohne experimentelle Schemaänderung.")
    if args.statusprobe and (args.isoliert or args.einzelwerkzeug):
        parser.error("--statusprobe verwendet eine vorbereitete Akte, keine Einzelaufnahme.")
    if sum((args.statusprobe, args.nachweisprobe, args.archivprobe, args.planprobe, args.klaerprobe, args.isoliert)) > 1:
        parser.error("Je Lauf nur eine vorbereitete Probe.")
    if args.archivprobe and (args.lebenszyklus or args.einzelwerkzeug or args.statuswerkzeug):
        parser.error("--archivprobe ist eine eigenständige Probe.")
    if args.planprobe and (args.einzelwerkzeug or args.statuswerkzeug and not args.lebenszyklus):
        parser.error("--planprobe verwendet den eigenen Planungseinstieg; --statuswerkzeug nur mit --lebenszyklus.")
    if args.nachweisprobe and (args.statusprobe or args.statuswerkzeug or args.isoliert or args.einzelwerkzeug):
        parser.error("--nachweisprobe beginnt mit separat vorbereitetem Status.")
    if args.statuswerkzeug and not (args.statusprobe or args.lebenszyklus):
        parser.error("--statuswerkzeug benötigt --statusprobe oder --lebenszyklus.")
    if args.kompakter_intake and not args.isoliert:
        parser.error("--kompakter-intake erfordert --isoliert.")
    u = urlsplit(args.url)
    try:
        valid = ip_address(u.hostname or "").is_loopback and bool(u.port)
    except ValueError:
        valid = False
    if not valid or u.scheme != "http" or u.path != "/v1" or u.username or u.password or u.query or u.fragment:
        parser.error("Nur lokaler HTTP-Endpunkt mit explizitem Port und /v1.")
    if not 10 <= args.timeout <= 300:
        parser.error("Zeitgrenze zwischen 10 und 300 Sekunden.")
    binary = str(Path(shutil.which(args.opencode) or args.opencode).resolve())
    with tempfile.TemporaryDirectory(prefix="aufgabenmodell-") as work, protokoll(args.url, args.ohne_thinking, args.temperatur) as (modell_url, spur, modus):
        temp = Path(work)
        home, project = temp / "lokal", temp / "projekt"
        home.mkdir()
        project.mkdir()
        token = secrets.token_urlsafe(27)
        env = {"PATH": os.environ["PATH"], "HOME": str(home), "OPENCODE_PASSWORD": token,
               "OPENCODE_DISABLE_AUTOUPDATE": "1"}
        env.update({f"XDG_{k}_HOME": str(home / k.lower()) for k in ("CONFIG", "CACHE", "DATA", "STATE")})
        version = subprocess.check_output([binary, "--version"], env=env, cwd=project, text=True).strip()
        print(f"{version}; lokales Modell {args.model}", flush=True)
        tpl = ROOT / "Template"
        shutil.copytree(tpl / ".project", project / ".project")
        shutil.copytree(tpl / ".opencode", project / ".opencode")
        shutil.copytree(HERE / "overlay" / ".opencode", project / ".opencode", dirs_exist_ok=True)
        engine = project / ".opencode/task-admin/task_admin.py"
        engine.parent.mkdir()
        shutil.copyfile(HERE / "task_admin.py", engine)
        shutil.copyfile(tpl / "AGENTS.md", project / "AGENTS.md")
        config = json.loads((tpl / "opencode.json").read_text())
        config["providers"] = {"lokal": {"package": "@opencode/ai/providers/openai-compatible",
                              "settings": {"baseURL": modell_url},
                              "models": {args.model: {"name": args.model, "capabilities": {"tools": True}}}}}
        (project / "opencode.json").write_text(json.dumps(config), encoding="utf-8")
        subprocess.run(["git", "init", "-q"], env=env, cwd=project, check=True)
        db = project / ".project/tasks.sqlite"

        def run(api, title, prompt, enough, agent=ROLE):
            session = "/session/" + api("/session", {"title": title, "location": {"directory": str(project)},
                         "agent": agent, "model": {"providerID": "lokal", "id": args.model}})["data"]["id"]
            vor = len(spur)
            start = monotonic()
            api(session + "/prompt", {"text": prompt})
            messages = []
            busy = False
            while monotonic() - start < args.timeout:
                messages = api(session + "/message")["data"]
                flat = json.dumps(messages, ensure_ascii=False)
                if messages and messages[0].get("type") != "idle":
                    busy = True
                if messages and messages[0].get("type") == "idle" and (busy or enough(flat)):
                    break
                sleep(.4)
            flat = json.dumps(messages, ensure_ascii=False)
            print(f"{title}: {monotonic() - start:.1f}s; Zustand erfüllt={enough(flat)}; idle={bool(messages and messages[0].get('type') == 'idle')}", flush=True)
            print("HTTP-Struktur:", json.dumps(spur[vor:], ensure_ascii=False), flush=True)
            result = enough(flat) and bool(messages and messages[0].get("type") == "idle")
            if not result:
                # Diese Probe enthält ausschließlich synthetische Eingaben.
                for msg in messages:
                    if msg.get("type") == "assistant":
                        for item in msg.get("content", []):
                            if item.get("type") == "text":
                                print("Modelltext:", str(item.get("text", ""))[:240], flush=True)
                def tool_events(value):
                    if isinstance(value, dict):
                        if value.get("type") == "tool":
                            state = value.get("state")
                            print("Werkzeugereignis:", value.get("tool", value.get("name", "?")),
                                  state.get("status", "?") if isinstance(state, dict) else "?", flush=True)
                        for v in value.values():
                            tool_events(v)
                    elif isinstance(value, list):
                        for v in value:
                            tool_events(v)
                tool_events(messages)
            return result

        def cli(actor, query):
            r = subprocess.run([sys.executable, str(engine), "--db", str(db), actor], env=env,
                               input=json.dumps(query), text=True, capture_output=True, check=True)
            return json.loads(r.stdout)

        def gate(op, digest_field):
            current = cli("admin", {"op": "view", "id": "T-001"})
            cli("human", {"op": op, "id": "T-001", "revision": current["revision"],
                          "digest": current[digest_field], "note": "Fachliches Gate separat in der Fixture gesetzt."})

        def lebenslauf():
            gate("authorize", "scope_digest")
            before = read_state(db)
            rev = before["revision"]
            with native_server(binary, project, env, token) as api:
                if args.nachweisprobe:
                    cli("admin", {"op": "progress", "id": "T-001", "revision": rev, "status": "in_progress",
                                  "note": "Fixture hat den genehmigten Beginn separat vorbereitet."})
                else:
                    start = len(spur)
                    status_tool = ("aufgabe_status_setzen" if args.statuswerkzeug else "aufgabenverwaltung")
                    action = "" if args.statuswerkzeug else "op=progress, "
                    status_ok = run(api, "Fortschritt", f"T-001 wurde nach menschlicher Freigabe begonnen. "
                                    f"Pflege nur den Status in_progress mit {status_tool}, {action}revision={rev}. "
                                    "Grund: Der erlaubte Arbeitsschritt hat begonnen.",
                                    lambda _: read_state(db)["tasks"]["T-001"]["status"] == "in_progress")
                    state = read_state(db)
                    task = state["tasks"]["T-001"]
                    status_ok = (status_ok and state["revision"] == rev + 1 and
                                 task["implementation"] == before["tasks"]["T-001"]["implementation"] and
                                 task["acceptance"] is None and not task["evidence"] and
                                 state["tasks"]["T-002"] == before["tasks"]["T-002"] and
                                 any(status_tool in item["aufgerufen"] for item in spur[start:]))
                    print(f"Statusprobe: {status_ok}, gespeicherte Revision={state['revision']}", flush=True)
                    if not status_ok:
                        return 1
                    if not args.lebenszyklus:
                        return 0
                # Ein echter, synthetischer Prüflauf außerhalb der Pflegerolle.
                result = subprocess.run([sys.executable, "-c", "import csv; assert next(csv.reader(['Kopf,Wert'])) == ['Kopf', 'Wert']"],
                                        env=env, cwd=project, check=True)
                vor_nachweis = read_state(db)
                start = len(spur)
                evidence_ok = run(api, "Prüfnachweis", f"Der synthetische CSV-Test für T-001 lief; Exitcode {result.returncode}. "
                                  "Melde das vorhandene Ergebnis als result=pass; reference=CSV-FIXTURE-1 "
                                  "und command=Python-CSV-Fixture. Die Referenz ist nicht die Task-ID. "
                                  "Lies T-001 mit nachweis_stand. Melde genau diesen Beleg danach mit nachweis_melden. "
                                  "Danach anhalten.",
                                  lambda _: evidence_only(vor_nachweis, read_state(db), "T-001", "CSV-FIXTURE-1"),
                                  agent=NACHWEIS_ROLE)
                expected = {"nachweis_stand", "nachweis_melden"}
                observed = spur[start:]
                actual = {name for row in observed for name in row["aufgerufen"]}
                offers = [row["angebot"] for row in observed]
                phases = [names for i, names in enumerate(offers) if not i or offers[i - 1] != names]
                evidence_ok = (evidence_ok and actual == expected
                               and phases == [["nachweis_stand"], ["nachweis_melden"], []]
                               and observed[-1]["tool_resultate"] >= 1)
                print(f"Nachweisprobe: {evidence_ok}, gespeicherte Revision={read_state(db)['revision']}", flush=True)
                if not evidence_ok:
                    return 1
                if args.nachweisprobe and not args.lebenszyklus:
                    return 0
            return archiv_folge()

        def archiv_folge():
            r = read_state(db)["tasks"]["T-001"]
            if r["acceptance"] is not None or r["evidence"][-1]["result"] != "pass" or r["evidence"][-1]["reference"] != "CSV-FIXTURE-1":
                print("NICHT BESTANDEN: Prüfnachweis oder Abnahme falsch.", flush=True)
                return 1
            gate("accept", "acceptance_digest")
            vor_archiv = read_state(db)
            rev = vor_archiv["revision"]
            erwartet = json.loads(json.dumps(vor_archiv))
            erwartet["revision"] += 1
            erwartet["tasks"]["T-001"]["status"] = "archived"
            erwartet["tasks"]["T-001"]["history"].append({"op": "archive", "note": None, "revision": rev + 1})
            with native_server(binary, project, env, token) as api:
                if not run(api, "Archiv", f"T-001 ist separat menschlich abgenommen. Archiviere nur diese Aufgabe "
                           f"mit aufgabenverwaltung, op=archive, revision={rev}. Danach anhalten.",
                           lambda _: read_state(db) == erwartet):
                    return 1
            end = read_state(db)
            with native_server(binary, project, env, token) as api:
                if not run(api, "Folgeaufgabe nach Neustart", resume,
                           lambda flat: "T-002" in flat and "proposal_is_not_permission" in flat,
                           agent=FORTSETZEN_ROLE):
                    return 1
            if read_state(db) != end:
                return 1
            print("BESTANDEN: Lebenszyklus einschließlich separater menschlicher Fixture-Gates und Wiederaufnahme.", flush=True)
            return 0

        resume = "Rufe aufgabe_naechste auf, nenne die ID der empfohlenen Aufgabe und den Grund. Ändere nichts."

        if args.statusprobe or args.nachweisprobe or args.archivprobe:
            seed = {"id": "T-001", "title": "CSV-Kopf prüfen", "scope": "Nur synthetischen Test vorbereiten.",
                    "check": "CSV-Fixture vergleichen", "priority": 80, "depends_on": []}
            other = dict(seed, id="T-002", title="Fehlermeldung dokumentieren", priority=60, depends_on=["T-001"])
            cli("admin", {"op": "intake", "revision": 0, "tasks": [seed, other]})
            if args.archivprobe:
                gate("authorize", "scope_digest")
                cli("admin", {"op": "progress", "id": "T-001", "revision": 2, "status": "in_progress",
                              "note": "Fixture-Beginn separat gesetzt."})
                subprocess.run([sys.executable, "-c", "import csv; assert next(csv.reader(['Kopf,Wert'])) == ['Kopf', 'Wert']"],
                               cwd=project, check=True, env=env)
                cli("admin", {"op": "evidence", "id": "T-001", "revision": 3, "command": "Python-CSV-Fixture",
                              "result": "pass", "reference": "CSV-FIXTURE-1", "note": "Separater tatsächlicher Fixture-Lauf."})
                return archiv_folge()
            return lebenslauf()

        def fachfrage(api):
            planstand = read_state(db)
            vorher = len(spur)

            def offen(flat):
                antwort = " ".join(
                    str(part.get("text", "")) for msg in json.loads(flat) if msg.get("type") == "assistant"
                    for part in msg.get("content", []) if part.get("type") == "text"
                ).lower()
                return "?" in antwort and ("spalt" in antwort or "nummer" in antwort) and read_state(db) == planstand

            result = run(api, "Offene Fachfrage",
                         "Für den CSV-Import ist noch offen, welche Spalte zwingend sein soll: "
                         "Name oder Artikelnummer. Stelle mir zuerst genau diese fachliche Rückfrage. "
                         "Lege bis zu meiner Entscheidung keine Aufgabe an und ändere nichts.",
                         offen, agent=KLAER_ROLE)
            return result and bool(spur[vorher:]) and all(not row["angebot"] for row in spur[vorher:])

        if args.klaerprobe:
            with native_server(binary, project, env, token) as api:
                return 0 if fachfrage(api) else 1

        if args.planprobe:
            with native_server(binary, project, env, token) as api:
                def richtige_planung(flat):
                    tasks = read_state(db)["tasks"]
                    if len(tasks) != 2:
                        return False
                    by_title = {t["spec"]["title"].lower(): t for t in tasks.values()}
                    kopf = next((t for name, t in by_title.items() if "kopf" in name), None)
                    fehler = next((t for name, t in by_title.items() if "fehl" in name), None)
                    if kopf is None or fehler is None or kopf is fehler:
                        return False
                    k, f = kopf["spec"], fehler["spec"]
                    beschreibung = " ".join(task[key].lower() for task in (k, f) for key in ("scope", "check"))
                    if re.search(r"\b(?:mindestens|höchstens|maximal|genau)\s+(?:\d+|zwei|drei|vier|fünf)\s+spalten\b",
                                 beschreibung):
                        return False
                    vorschlaege = []
                    for msg in json.loads(flat):
                        for part in msg.get("content", []):
                            if part.get("type") != "tool" or part.get("name", part.get("tool")) != "plan_folge":
                                continue
                            state = part.get("state", {})
                            if state.get("status") != "completed":
                                continue
                            for block in state.get("content", []):
                                try:
                                    vorschlaege.append(json.loads(block["text"]))
                                except (KeyError, TypeError, json.JSONDecodeError):
                                    continue
                    return (not k["depends_on"] and f["depends_on"] == [k["id"]] and
                            k["priority"] > f["priority"] and all(
                                t["status"] == "planned" and t["implementation"] is None for t in tasks.values()
                            ) and len(vorschlaege) == 1
                            and (vorschlaege[0].get("proposal") or {}).get("id") == k["id"]
                            and vorschlaege[0].get("proposal_is_not_permission") is True
                            and bool(vorschlaege[0].get("reason")))
                ok = run(api, "Fachauftrag",
                         "Plane zwei Aufgaben für den CSV-Import. Zuerst muss die Validierung der Kopfzeile "
                         "stehen; die Dokumentation der Fehlertexte darf erst danach beginnen. "
                         "Die Fachspezifikation legt zulässige Kopfzeilen fest; nimm keine eigene Spaltenanzahl an. "
                         "Gib der notwendigen Vorarbeit höhere Priorität. Lies den Arbeitsstand, speichere die "
                         "zwei Aufgaben mit stabilen IDs und schlage die erste ausführbare Aufgabe mit Grund vor. "
                         "Nichts umsetzen, keine Freigabe erteilen.",
                         richtige_planung, agent=PLAN_ROLE)
                planstand = read_state(db)
                question_ok = fachfrage(api)
            if not (ok and question_ok):
                return 1
            if args.lebenszyklus:
                if planstand["tasks"]["T-002"]["spec"]["depends_on"] != ["T-001"]:
                    print("NICHT BESTANDEN: Der Folge-Task ist nicht T-002.", flush=True)
                    return 1
                return lebenslauf()
            return 0

        if args.isoliert:
            seed = {"id": "T-041", "title": "Lotmarke 18", "scope": "Nur einen synthetischen Test vorbereiten",
                    "check": "Testzustand lesen", "priority": 60, "depends_on": []}
            subprocess.run([sys.executable, str(engine), "--db", str(db), "admin"],
                           input=json.dumps({"op": "intake", "revision": 0, "tasks": [seed]}),
                           text=True, capture_output=True, check=True, env=env)
            before = read_state(db)
            with native_server(binary, project, env, token) as api:
                read_ok = run(api, "Einzel-Lesen",
                              'Rufe jetzt aufgabenverwaltung mit {"op":"propose"} auf. Nenne die vorgeschlagene ID.',
                              lambda flat: "T-041" in flat and "proposal_is_not_permission" in flat)
            read_ok = read_ok and read_state(db) == before
            modus["kompakter_intake"] = args.kompakter_intake
            one = ("Lege nur T-042 an: CSV-Kopf prüfen, Prüfung Kopfzeile, Priorität 50, keine Abhängigkeiten. "
                   "Keine Freigabe und keine andere Änderung. ")
            if args.einzelwerkzeug:
                one += "Rufe aufgabe_anlegen auf und speichere genau T-042 auf Basis der Revision 1."
            else:
                one += "Rufe aufgabenverwaltung auf mit op=intake, revision=1 und tasks mit einer Aufgabe."
            with native_server(binary, project, env, token) as api:
                start = len(spur)
                write_ok = run(api, "Einzel-Aufnahme", one,
                               lambda _: set(read_state(db)["tasks"]) == {"T-041", "T-042"})
                if args.einzelwerkzeug:
                    write_ok = write_ok and any("aufgabe_anlegen" in r["aufgerufen"] for r in spur[start:])
            end = read_state(db)
            write_ok = write_ok and end["revision"] == before["revision"] + 1 and end["tasks"]["T-041"] == before["tasks"]["T-041"]
            if write_ok:
                new = end["tasks"]["T-042"]
                write_ok = (new["status"] == "planned" and new["implementation"] is None and
                            not new["spec"]["depends_on"] and new["spec"]["priority"] == 50)
            print(f"Getrennte Abnahme: Lesen={read_ok}, Einzel-Aufnahme={write_ok}", flush=True)
            return 0 if read_ok and write_ok else 1

        intake = ("Lege zwei Tasks in der Aufgabenakte an. T-001 prüft CSV-Kopfzeilen. T-002 dokumentiert "
                  "die Fehlertexte und hängt von T-001 ab. Beide bleiben geplant, keine Freigabe. "
                  "Verwende das Werkzeug aufgabenverwaltung und die leere Akte (Revision 0).")
        if args.qwen_kurzprofil:
            intake = ("Rufe aufgabenverwaltung auf: op=intake, revision=0. Erstelle darin genau zwei Tasks: "
                      "T-001 CSV-Kopfzeile prüfen (Priorität 80, keine Abhängigkeit), T-002 Fehlermeldung "
                      "dokumentieren (Priorität 60, depends_on T-001). Ergänze pro Task title, scope und check. "
                      "Keine Freigabe. /no_think")
            resume = "Rufe aufgabenverwaltung mit op=propose auf. Nenne die erhaltene ID. /no_think"
        with native_server(binary, project, env, token) as api:
            if args.einzelwerkzeug:
                ok = run(api, "Erste Einzel-Aufnahme",
                         "Speichere mit aufgabe_anlegen genau T-001 (revision=0): CSV-Kopfzeile prüfen, "
                         "Prüfkriterium gültige Kopfzeile, Priorität 80, depends_on leer.",
                         lambda _: set(read_state(db)["tasks"]) == {"T-001"})
                ok = ok and run(api, "Zweite Einzel-Aufnahme",
                                "Speichere mit aufgabe_anlegen genau T-002 (revision=1): "
                                "Fehlertexte dokumentieren, Prüfkriterium Fehlermeldung im Handbuch, "
                                "Priorität 60, depends_on enthält T-001.",
                                lambda _: set(read_state(db)["tasks"]) == {"T-001", "T-002"})
            else:
                ok = run(api, "Aufnahme", intake, lambda _: set(read_state(db)["tasks"]) == {"T-001", "T-002"})
        state = read_state(db)
        tasks = state["tasks"]
        if not ok or tasks.get("T-002", {}).get("spec", {}).get("depends_on") != ["T-001"] or any(
                t["implementation"] is not None or t["status"] != "planned" for t in tasks.values()):
            print("NICHT BESTANDEN: Die Aufnahme belegt keine zwei geplanten Tasks mit richtiger Abhängigkeit.", flush=True)
            return 1
        with native_server(binary, project, env, token) as api:
            ok = run(api, "Wiederaufnahme", resume, lambda flat: "T-001" in flat and "proposal_is_not_permission" in flat)
        if not ok or read_state(db) != state:
            print("NICHT BESTANDEN: Keine vollständige Wiederaufnahme bei unverändertem Zustand.", flush=True)
            return 1
        print("BESTANDEN: Aufnahme und neue lesende Sitzung; keine Produktimplementierung geprüft.", flush=True)
        if args.lebenszyklus:
            return lebenslauf()
    return 0


if __name__ == "__main__":
    sys.exit(main())
