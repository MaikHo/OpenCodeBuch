#!/usr/bin/env python3
"""Prüft die bewusste Installation und das native Laden optionaler lesender Skills."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic, sleep

from review_fixture import VERSION, native_server, require, tool_delta

ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    "architecture-evidence": "Architektur aus Belegen",
    "dotnet-change-review": ".NET-Änderung fachlich prüfen",
    "verify-change": "Änderung und Evidenz abgleichen",
    "documentation-sync": "Doku: Entwurf oder Abgleich",
    "ticket-intake": "# Ticketaufnahme",
    "cpp-change-review": "C++-Änderung fachlich prüfen",
    "tool-design": "Kleine Hilfswerkzeuge planen",
}
MARKER = "OPTIONAL_SKILL_FIXTURE_OK"


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(body)
        sid = self.server.selected
        if any(m.get("role") == "tool" for m in body.get("messages", [])):
            delta, finish = {"role": "assistant", "content": MARKER}, "stop"
        else:
            delta, finish = tool_delta("skill", "read_skill", {"id": sid}), "tool_calls"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for value, reason in [(delta, None), ({}, finish)]:
            chunk = {"id": "fixture", "object": "chat.completion.chunk", "created": 1, "model": "demo",
                     "choices": [{"index": 0, "delta": value, "finish_reason": reason}]}
            self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def snapshot(project):
    return {p.relative_to(project): p.read_bytes() for p in project.rglob("*")
            if p.is_file() and ".git" not in p.parts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", required=True, help="Pfad oder Name der CLI 2.4.4")
    opt = parser.parse_args()
    binary = str(Path(shutil.which(opt.opencode) or opt.opencode).resolve())
    with TemporaryDirectory(prefix="opencode-skills-") as d, ThreadingHTTPServer(
        ("127.0.0.1", 0), Fixture
    ) as server:
        home, project = Path(d) / "home", Path(d) / "project"
        home.mkdir()
        project.mkdir()
        password = secrets.token_urlsafe(27)
        env = {"PATH": os.environ["PATH"], "HOME": str(home), "OPENCODE_PASSWORD": password,
               "OPENCODE_DISABLE_AUTOUPDATE": "1"}
        env.update({f"XDG_{x}_HOME": str(home / x.lower()) for x in ("CONFIG", "DATA", "CACHE", "STATE")})
        version = subprocess.check_output([binary, "--version"], env=env, text=True).strip()
        require(version == f"opencode v{VERSION}", f"Version v{VERSION} erwartet, erhalten: {version}")
        for directory in (".opencode", ".project"):
            shutil.copytree(ROOT / "Template" / directory, project / directory)
        shutil.copyfile(ROOT / "Template/AGENTS.md", project / "AGENTS.md")
        config_file = project / "opencode.json"
        config = json.loads((ROOT / "Template/opencode.json").read_text())
        config_file.write_text(json.dumps(config))
        subprocess.run(["git", "init", "-q"], cwd=project, env=env, check=True)
        for key in SKILLS:
            require(not (project / ".opencode/skills" / key).exists(), "Unerwartete Standardinstallation")
        for key in SKILLS:
            sources = ROOT / "Template/examples"
            skill_path = (sources / "ticket-intake/.opencode/skills" if key == "ticket-intake"
                          else sources / "specialist-skills/skills") / key
            shutil.copytree(skill_path, project / ".opencode/skills" / key)
            config["permissions"].append({"action": "skill", "resource": key, "effect": "allow"})
        config["providers"] = {"fixture": {
            "package": "@opencode/ai/providers/openai-compatible",
            "settings": {"baseURL": f"http://127.0.0.1:{server.server_port}/v1"},
            "models": {"demo": {"name": "Fixture", "capabilities": {"tools": True}}},
        }}
        config_file.write_text(json.dumps(config))
        initial = snapshot(project)
        server.requests = []
        server.selected = ""
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with native_server(binary, project, env, password) as api:
                for key, body_marker in SKILLS.items():
                    server.selected = key
                    start = len(server.requests)
                    session = api("/session", {"title": f"Optionaler Skill: {key}",
                        "location": {"directory": str(project)}, "agent": "projekt-plan",
                        "model": {"providerID": "fixture", "id": "demo"}})["data"]["id"]
                    api(f"/session/{session}/command", {"name": "arbeit-plan", "text": f"Testfall für @{key}"})
                    until = monotonic() + 15
                    while True:
                        history = api(f"/session/{session}/message")
                        if MARKER in json.dumps(history):
                            break
                        require(monotonic() < until, f"Optionaler Skill {key} wurde nicht abgeschlossen")
                        sleep(.12)
                    calls = server.requests[start:]
                    require(any(body_marker in str(m.get("content")) for call in calls
                                for m in call.get("messages", []) if m.get("role") == "tool"),
                            f"OpenCode hat den Inhalt nicht geladen für {key}")
                    for call in calls:
                        names = {t.get("function", {}).get("name") for t in call.get("tools", [])}
                        require(not names.intersection({"edit", "write", "shell", "subagent", "execute"}),
                                f"Unerwartete schreibende oder externe Tools: {names}")
                    print(f"PASS Bewusstes natives Laden: {key}; Dateiinhalt als Tool-Nachweis erhalten")
                require(snapshot(project) == initial, "Testfall hat Projektdateien verändert")
        finally:
            server.shutdown()
            thread.join()
    print("PASS Deterministische Erkennung und Laden der Skills; keine Aussage zur Inferenzqualität")


if __name__ == "__main__":
    main()
