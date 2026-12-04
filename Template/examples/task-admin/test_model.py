#!/usr/bin/env python3
"""Schmaler Echtmodell-Check: Aufnahme und Wiederaufnahme in frischem OpenCode."""
import argparse
from ipaddress import ip_address
import json
from pathlib import Path
import os
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from time import monotonic, sleep
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from review_fixture import native_server  # noqa: E402

ROLE = "projekt-aufgabenpflege"


def read_state(path):
    if not path.exists():
        return {"tasks": {}}
    with sqlite3.connect(path) as db:
        table = db.execute("SELECT 1 FROM sqlite_master WHERE name='akte'").fetchone()
        row = db.execute("SELECT zustand FROM akte WHERE id=1").fetchone() if table else None
        return json.loads(row[0]) if row else {"tasks": {}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", default="opencode")
    parser.add_argument("--url", default="http://127.0.0.1:11434/v1")
    parser.add_argument("--model", default="qwen3:1.7b")
    parser.add_argument("--timeout", type=int, default=110)
    parser.add_argument("--qwen-kurzprofil", action="store_true",
                        help="Separater Qwen3-Fall: kurze, explizite Tool-Anweisung mit /no_think.")
    args = parser.parse_args()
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
    with tempfile.TemporaryDirectory(prefix="aufgabenmodell-") as work:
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
                              "settings": {"baseURL": args.url},
                              "models": {args.model: {"name": args.model, "capabilities": {"tools": True}}}}}
        (project / "opencode.json").write_text(json.dumps(config), encoding="utf-8")
        subprocess.run(["git", "init", "-q"], env=env, cwd=project, check=True)
        db = project / ".project/tasks.sqlite"

        def run(api, title, prompt, enough):
            session = "/session/" + api("/session", {"title": title, "location": {"directory": str(project)},
                         "agent": ROLE, "model": {"providerID": "lokal", "id": args.model}})["data"]["id"]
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
            print(f"{title}: {monotonic() - start:.1f}s; Zustand erfüllt={enough(flat)}; idle={bool(messages and messages[0].get('type') == 'idle')}; Werkzeugname sichtbar={'aufgabenverwaltung' in flat}", flush=True)
            result = enough(flat) and bool(messages and messages[0].get("type") == "idle")
            if not result:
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

        intake = ("Lege zwei Tasks in der Aufgabenakte an. T-001 prüft CSV-Kopfzeilen. T-002 dokumentiert "
                  "die Fehlertexte und hängt von T-001 ab. Beide bleiben geplant, keine Freigabe. "
                  "Verwende das Werkzeug aufgabenverwaltung und die leere Akte (Revision 0).")
        resume = "Lies den nächsten freien Task mit aufgabenverwaltung (Aktion propose). Nenne die ID und ändere nichts."
        if args.qwen_kurzprofil:
            intake = ("Rufe aufgabenverwaltung auf: op=intake, revision=0. Erstelle darin genau zwei Tasks: "
                      "T-001 CSV-Kopfzeile prüfen (Priorität 80, keine Abhängigkeit), T-002 Fehlermeldung "
                      "dokumentieren (Priorität 60, depends_on T-001). Ergänze pro Task title, scope und check. "
                      "Keine Freigabe. /no_think")
            resume = "Rufe aufgabenverwaltung mit op=propose auf. Nenne die erhaltene ID. /no_think"
        with native_server(binary, project, env, token) as api:
            ok = run(api, "Aufnahme", intake, lambda _: set(read_state(db)["tasks"]) == {"T-001", "T-002"})
        state = read_state(db)
        tasks = state["tasks"]
        if not ok or tasks.get("T-002", {}).get("spec", {}).get("depends_on") != ["T-001"] or any(
                t["implementation"] is not None or t["status"] != "planned" for t in tasks.values()):
            print("NICHT BESTANDEN: Die Aufnahme belegt keine zwei geplanten Tasks mit richtiger Abhängigkeit.", flush=True)
            return 1
        with native_server(binary, project, env, token) as api:
            ok = run(api, "Wiederaufnahme", resume, lambda flat: "T-001" in flat and "aufgabenverwaltung" in flat and "proposal_is_not_permission" in flat)
        if not ok or read_state(db) != state:
            print("NICHT BESTANDEN: Keine vollständige Wiederaufnahme bei unverändertem Zustand.", flush=True)
            return 1
        print("BESTANDEN: Aufnahme und neue lesende Sitzung; keine fachliche Abnahme oder Implementierung geprüft.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
