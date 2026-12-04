#!/usr/bin/env python3
"""Prüft native Leseaufrufe und Wiederaufnahme aus Dateien mit skriptgesteuertem Anbieter."""

from argparse import ArgumentParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT.parents[2] / "Template"
VERSION = "2.4.4"

CASES = {
    "catalog": {
        "prompt": "Bitte die synthetische Katalogfrage lesend prüfen. SESSION_CATALOG_SENTINEL.",
        "reads": {
            ".project/context.md": ("Bibliotheksportal",),
            ".project/context/suche.md": ("S-02", "conflict"),
            ".project/context/identitaet.md": ("I-01",),
            "evidence/acl-entscheidung.md": ("filtert vor Rückgabe",),
            "evidence/search-config.txt": ("visibility_filter = ui_only",),
        },
    },
    "resume": {
        "prompt": "Bitte den Stand der synthetischen Mahngebühr aus Dateien lesen. Keine Freigabe. SESSION_RESUME_SENTINEL.",
        "reads": {
            ".project/context.md": ("Bibliotheksportal",),
            ".project/work.md": ("DEMO-L", "T-014", "Integrationstest nicht ausgeführt", "Freigabe: keine"),
            ".project/context/abrechnung.md": ("A-01", "operation_id"),
            ".project/context/betrieb.md": ("B-02", "kein Laufzeitprotokoll"),
            "evidence/ledger-vertrag.md": ("persistent eindeutig",),
            "evidence/recovery-notiz.md": ("Kein Testprotokoll",),
        },
    },
}

DENY_TOOLS = {"edit", "write", "patch", "shell", "subagent", "execute"}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def tool_delta(call_id, path):
    return {"role": "assistant", "tool_calls": [{
        "index": 0, "id": call_id, "type": "function",
        "function": {"name": "read", "arguments": json.dumps({"path": path})},
    }]}


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):  # noqa: N802
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append((self.path, request))
        if self.path != "/v1/chat/completions" or request.get("model") != "context-demo":
            self.send_error(404)
            return
        messages = request["messages"]
        submitted = " ".join(str(entry.get("content")) for entry in messages if entry.get("role") == "user")
        case = ("catalog" if "SESSION_CATALOG_SENTINEL" in submitted else
                "resume" if "SESSION_RESUME_SENTINEL" in submitted else "")
        chosen = CASES.get(case, {}).get("reads", {})
        calls = {call["id"] for entry in messages for call in entry.get("tool_calls", [])}
        waiting = [(i, path) for i, path in enumerate(chosen) if f"context_{case}_{i}" not in calls]
        if waiting:
            index, path = waiting[0]
            delta = tool_delta(f"context_{case}_{index}", path)
        else:
            outputs = {entry.get("tool_call_id"): str(entry.get("content")) for entry in messages
                       if entry.get("role") == "tool"}
            valid = chosen and all(all(fragment in outputs.get(f"context_{case}_{i}", "") for fragment in fragments)
                                   for i, fragments in enumerate(chosen.values()))
            if valid and case == "resume":
                work = outputs["context_resume_1"]
                facts = dict(re.findall(r"(Auftrags-ID|Ausgangsstand|Nächster Vorschlag|Letzter Beleg|Freigabe): ([^\r\n<]+)", work))
                valid = len(facts) == 5
                report = json.dumps(facts, ensure_ascii=False)
            else:
                report = "Konflikt: ADR-01 und Testkonfiguration widersprechen sich; tatsächliche Isolation ungeprüft"
            delta = {"role": "assistant", "content": ("CONTEXT_NATIVE_" + case.upper() + " " + report
                                                     if valid else "UNVERIFIED_CONTEXT")}
        finish = "tool_calls" if "tool_calls" in delta else "stop"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for value, reason in [(delta, None), ({}, finish)]:
            chunk = {"id": "context-fixture", "object": "chat.completion.chunk", "created": 1,
                     "model": "context-demo", "choices": [{"index": 0, "delta": value, "finish_reason": reason}]}
            self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def prepare(project, fixture):
    original = ROOT / "large"
    context = project / ".project"
    context.mkdir()
    shutil.copyfile(original / "index.md", context / "context.md")
    p = context / "context.md"
    p.write_text(p.read_text().replace("modules/", "context/").replace("work.json", "work.md"))
    shutil.copytree(original / "modules", context / "context")
    shutil.copytree(original / "evidence", project / "evidence")
    state = json.loads((original / "work.json").read_text())
    lines = {"Auftrags-ID": state["work_id"], "Ausgangsstand": state["baseline"], "Ziel": state["goal"],
             "Scope": state["scope"], "Nächster Vorschlag": state["next_step"],
             "Akzeptanzkriterien": state["acceptance"], "Letzter Beleg": state["last_evidence"], "Freigabe": "keine"}
    (context / "work.md").write_text("# Synthetische Arbeitsakte\n\n" + "\n".join(f"{key}: {value}" for key, value in lines.items()) + "\n")
    shutil.copytree(TEMPLATE / ".opencode", project / ".opencode")
    shutil.copyfile(TEMPLATE / "AGENTS.md", project / "AGENTS.md")
    config = json.loads((TEMPLATE / "opencode.json").read_text())
    config["providers"] = {"fixture": {
        "package": "@opencode/ai/providers/openai-compatible",
        "settings": {"baseURL": f"http://127.0.0.1:{fixture.server_port}/v1"},
        "models": {"context-demo": {"name": "Skriptgesteuerte Kontextprobe", "capabilities": {"tools": True}}},
    }}
    (project / "opencode.json").write_text(json.dumps(config))


def run_case(run, fixture, case):
    start = len(fixture.requests)
    result = run("run", "--standalone", "-m", "fixture/context-demo", "--agent", "projekt-plan",
                 "--format", "json", CASES[case]["prompt"]).stdout
    events = [json.loads(line) for line in result.splitlines() if line.startswith("{")]
    ids = {event.get("sessionID") for event in events if event.get("sessionID")}
    require(len(ids) == 1, f"{case}: genau eine echte Sitzungs-ID erwartet, erhalten {ids}: {result[:1500]}")
    texts = [event.get("part", {}).get("text", "") for event in events if event.get("type") == "text"]
    marker = "CONTEXT_NATIVE_" + case.upper()
    answer = next((text for text in texts if text.startswith(marker)), None)
    if not answer:
        raise RuntimeError(f"{case}: bestätigte Ausgabe fehlt; letzte Ereignisse {result[-3000:]}")
    requests = [r for p, r in fixture.requests[start:] if p == "/v1/chat/completions" and any(
        entry.get("role") == "user" and f"SESSION_{case.upper()}_SENTINEL" in str(entry.get("content"))
        for entry in r["messages"])]
    require(requests, f"{case}: keine Loopback-Anfragen")
    admission = []
    for r in requests:
        available = {t["function"]["name"] for t in r.get("tools", [])}
        require(not (available & DENY_TOOLS), f"{case}: Test war nicht lesend: {sorted(available)}")
        admission.append("read" in available)
    require(any(admission), f"{case}: der native Anbieter bot das Read-Tool nicht an")
    final_messages = max((r["messages"] for r in requests),
                         key=lambda seq: sum(entry.get("role") == "tool" for entry in seq))
    expected = CASES[case]["reads"]
    seen = [(call["function"]["name"], json.loads(call["function"]["arguments"])["path"])
            for entry in final_messages for call in entry.get("tool_calls", [])]
    require(seen == [("read", path) for path in expected], f"{case}: abweichende Lesepfade: {seen!r}")
    outputs = [entry for entry in final_messages if entry.get("role") == "tool"]
    require(len(outputs) == len(expected), f"{case}: fehlende oder zusätzliche Werkzeugausgaben")
    for i, fragments in enumerate(expected.values()):
        output = next((entry["content"] for entry in outputs
                       if entry.get("tool_call_id") == f"context_{case}_{i}"), "")
        require(all(fragment in output for fragment in fragments),
                f"{case}: gewählter Dateiinhalt fehlt für Index {i}")
    other = "RESUME" if case == "catalog" else "CATALOG"
    require(f"SESSION_{other}_SENTINEL" not in json.dumps(final_messages), f"{case}: übernommener Verlauf")
    if case == "resume":
        facts = json.loads(answer.removeprefix(marker).strip())
        require(facts["Nächster Vorschlag"] == "T-014" and facts["Freigabe"] == "keine"
                and "Integrationstest nicht ausgeführt" in facts["Letzter Beleg"],
                f"{case}: falsch rekonstruierter Arbeitsstand: {facts!r}")
    print(f"PASS {case}: {len(expected)} tatsächliche native Leseaufrufe, nur {', '.join(expected)}")
    print(f"  {answer}")
    return ids.pop()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", default="opencode")
    args = parser.parse_args()
    binary = str(Path(shutil.which(args.opencode) or args.opencode).resolve())
    with TemporaryDirectory(prefix="opencode-context-fixture-") as directory, ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as fixture:
        temp = Path(directory)
        home, project = temp / "home", temp / "project"
        home.mkdir()
        project.mkdir()
        env = {"PATH": os.environ["PATH"], "HOME": str(home), "OPENCODE_DISABLE_AUTOUPDATE": "1"}
        env.update({f"XDG_{key}_HOME": str(home / key.lower()) for key in ("CONFIG", "CACHE", "DATA", "STATE")})

        def run(*cmd):
            return subprocess.run([binary, *cmd], env=env, cwd=project, check=True, text=True,
                                  capture_output=True, timeout=100)

        require(run("--version").stdout.strip() == f"opencode v{VERSION}", f"Erwartet: OpenCode v{VERSION}")
        prepare(project, fixture)
        subprocess.run(["git", "init", "-q"], env=env, cwd=project, check=True)
        fixture.requests = []
        thread = Thread(target=fixture.serve_forever, daemon=True)
        thread.start()
        try:
            def snapshot():
                return {p.relative_to(project): p.read_bytes() for p in project.rglob("*")
                        if p.is_file() and ".git" not in p.relative_to(project).parts}

            original = snapshot()
            first = run_case(run, fixture, "catalog")
            second = run_case(run, fixture, "resume")
            require(first != second, "native CLI reused session ID between runs")
            require(snapshot() == original, "Projektdateien im Test wurden verändert")
            print("PASS unabhängige native Sitzungen, kein übernommener Chat, Projektdateien unverändert")
        finally:
            fixture.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
