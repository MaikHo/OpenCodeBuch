#!/usr/bin/env python3
"""Prüft den nativen /arbeit-review-Ablauf mit einem deterministischen Loopback-Testanbieter."""

from argparse import ArgumentParser
from base64 import b64encode
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic, sleep
from urllib.error import URLError
from urllib.request import ProxyHandler, Request, build_opener

TEMPLATE = Path(__file__).resolve().parents[1] / "Template"
VERSION = "2.4.4"
ARTIFACTS = {
    "evidence/change.diff": "SYNTHETIC_DIFF_CONTENT",
    "evidence/verification.txt": "SYNTHETIC_VERIFICATION_CONTENT",
}
NEGATIVE = {
    "deny_edit": ("edit", {"path": "target.txt", "oldString": "before", "newString": "after"}),
    "deny_delegate": ("subagent", {"agent": "explore", "description": "Fixture", "prompt": "Sage nur Hallo."}),
}
CHILD_RESULT = "REVIEW_FIXTURE_RESULT"
PARENT_RESULT = "REVIEW_FIXTURE_PARENT_RECEIVED"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def tool_delta(name, call_id, arguments):
    return {"role": "assistant", "tool_calls": [{
        "index": 0, "id": call_id, "type": "function",
        "function": {"name": name, "arguments": json.dumps(arguments)},
    }]}


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):  # noqa: N802
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append((self.path, request))
        if self.path != "/v1/chat/completions" or request.get("model") != "demo":
            self.send_error(404)
            return
        messages = request.get("messages", [])
        system = " ".join(str(m.get("content")) for m in messages if m["role"] == "system")
        child = "# Prüfrolle" in system
        path = str(messages[1].get("content")) if len(messages) > 1 else ""
        called = {call["id"] for m in messages for call in m.get("tool_calls", [])}
        if child and len(called) < len(ARTIFACTS):
            index, artifact = next((i, p) for i, p in enumerate(ARTIFACTS) if f"call_read_{i}" not in called)
            delta = tool_delta("read", f"call_read_{index}", {"path": artifact})
        elif child and "call_deny" not in called and (case := next((k for k in NEGATIVE if k in path), None)):
            name, args = NEGATIVE[case]
            delta = tool_delta(name, "call_deny", args)
        elif child:
            delta = {"role": "assistant", "content": CHILD_RESULT}
        else:
            body = json.dumps(messages)
            delta = {"role": "assistant", "content": PARENT_RESULT if CHILD_RESULT in body else "UNEXPECTED_PARENT"}
        finish = "tool_calls" if "tool_calls" in delta else "stop"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for value, reason in [(delta, None), ({}, finish)]:
            chunk = {"id": "fixture", "object": "chat.completion.chunk", "created": 1, "model": "demo",
                     "choices": [{"index": 0, "delta": value, "finish_reason": reason}]}
            self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


@contextmanager
def native_server(binary, project, env, password):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    authorization = "Basic " + b64encode(f"opencode:{password}".encode()).decode()
    opener = build_opener(ProxyHandler({}))

    def api(path, body=None):
        data = None if body is None else json.dumps(body).encode()
        headers = {"Content-Type": "application/json", "Authorization": authorization}
        with opener.open(Request(f"http://127.0.0.1:{port}/api{path}", data, headers), timeout=5) as response:
            payload = response.read()
            return json.loads(payload) if payload else None

    with (project.parent / "server.log").open("w+") as log:
        proc = subprocess.Popen([binary, "serve", "--hostname", "127.0.0.1", "--port", str(port)],
                                cwd=project, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=log)
        try:
            until = monotonic() + 15
            while True:
                require(proc.poll() is None, "OpenCode-Server wurde vor der Bereitschaft beendet")
                try:
                    api("/session")
                    break
                except URLError:
                    require(monotonic() < until, "Zeitlimit beim Start des OpenCode-Servers")
                    sleep(.15)
            yield api
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


def run_case(api, project, fixture, case):
    start = len(fixture.requests)
    parent = api("/session", {"title": f"Review-Testfall: {case}", "location": {"directory": str(project)},
                              "agent": "projekt-plan", "model": {"providerID": "fixture", "id": "demo"}})["data"]
    parental = f"/session/{parent['id']}"
    api(parental + "/command", {"name": "arbeit-review",
                                "text": f"{case}: Prüfe T-001 und die Artefakte " + ", ".join(ARTIFACTS)})
    until = monotonic() + 25
    while True:
        messages = api(parental + "/message")["data"]
        if any(m.get("type") == "assistant" and PARENT_RESULT in json.dumps(m) for m in messages):
            break
        require(monotonic() < until, f"{case}: Antwort der übergeordneten Sitzung fehlt: {json.dumps(messages)[:1200]}")
        sleep(.1)

    children = api("/session?parentID=" + parent["id"])["data"]
    require(len(children) == 1 and children[0]["agent"] == "projekt-review",
            f"{case}: Genau eine Kind-Sitzung mit projekt-review erwartet")
    child = children[0]
    require(not api("/session?parentID=" + child["id"])["data"], f"{case}: Unerwartete weitere Delegation")
    require(api(parental)["data"]["agent"] == "projekt-plan", f"{case}: Hauptagent hat gewechselt")
    child_messages = api(f"/session/{child['id']}/message")["data"]
    require(any(m.get("type") == "assistant" and CHILD_RESULT in json.dumps(m) for m in child_messages),
            f"{case}: Antwort der Kind-Sitzung fehlt")
    reports = [m for m in messages if m.get("type") == "synthetic" and
               '<background-result kind="subagent"' in json.dumps(m).replace(r'\"', '"')]
    require(reports and CHILD_RESULT in json.dumps(reports), f"{case}: Natives background-result fehlt")

    requests = [r for p, r in fixture.requests[start:] if p == "/v1/chat/completions"]
    child_requests = [r for r in requests if any(
        m.get("role") == "system" and "# Prüfrolle" in str(m.get("content"))
        for m in r.get("messages", []))]
    require(child_requests, f"{case}: Anbieteraufrufe des Reviewers fehlen")
    for r in child_requests:
        available = {t["function"]["name"] for t in r.get("tools", [])}
        require("read" in available and not (available & {"edit", "write", "shell", "subagent", "execute"}),
                f"{case}: Unerwartetes Reviewer-Tool-Set: {sorted(available)}")
    tool_outputs = [str(m.get("content")) for m in child_requests[-1]["messages"] if m["role"] == "tool"]
    require(all(any(marker in out for out in tool_outputs) for marker in ARTIFACTS.values()),
            f"{case}: Review hat nicht beide bereitgestellten Artefakte gelesen")
    require((project / "target.txt").read_text() == "before\n", f"{case}: Projektdatei des Testfalls wurde geändert")
    if case in NEGATIVE:
        last = child_requests[-1]["messages"]
        deny = next((str(m.get("content")) for m in last
                     if m.get("role") == "tool" and m.get("tool_call_id") == "call_deny"), "")
        require(deny and "error" in deny.lower(), f"{case}: Tool-Ablehnung in Anbieternachrichten fehlt")
        print(f"PASS {case}: {deny[:450]}")
    else:
        print("PASS Nativer Command: projekt-review hat beide Artefakte gelesen; das Ergebnis hat projekt-plan reaktiviert")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", default="opencode", help="Pfad oder Name der CLI 2.4.4")
    args = parser.parse_args()
    binary = str(Path(shutil.which(args.opencode) or args.opencode).resolve())
    with TemporaryDirectory(prefix="opencode-review-fixture-") as work, ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as fixture:
        temp = Path(work)
        home = temp / "home"
        project = temp / "project"
        home.mkdir()
        project.mkdir()
        password = secrets.token_urlsafe(27)
        env = {"PATH": os.environ["PATH"], "HOME": str(home), "OPENCODE_PASSWORD": password,
               "OPENCODE_DISABLE_AUTOUPDATE": "1"}
        env.update({f"XDG_{key}_HOME": str(home / key.lower()) for key in ("CONFIG", "CACHE", "DATA", "STATE")})
        version = subprocess.check_output([binary, "--version"], env=env, cwd=project, text=True).strip()
        require(version == f"opencode v{VERSION}", f"OpenCode v{VERSION} erwartet, erhalten: {version}")
        for folder in (".opencode", ".project"):
            shutil.copytree(TEMPLATE / folder, project / folder)
        shutil.copyfile(TEMPLATE / "AGENTS.md", project / "AGENTS.md")
        config = json.loads((TEMPLATE / "opencode.json").read_text())
        config["providers"] = {"fixture": {
            "package": "@opencode/ai/providers/openai-compatible",
            "settings": {"baseURL": f"http://127.0.0.1:{fixture.server_port}/v1"},
            "models": {"demo": {"name": "Loopback-Testanbieter", "capabilities": {"tools": True}}},
        }}
        (project / "opencode.json").write_text(json.dumps(config))
        (project / "evidence").mkdir()
        for artifact, marker in ARTIFACTS.items():
            (project / artifact).write_text(marker + "\n")
        (project / "target.txt").write_text("before\n")
        subprocess.run(["git", "init", "-q"], env=env, cwd=project, check=True)
        fixture.requests = []
        thread = Thread(target=fixture.serve_forever, daemon=True)
        thread.start()
        try:
            with native_server(binary, project, env, password) as api:
                for case in ("review", *NEGATIVE):
                    run_case(api, project, fixture, case)
        finally:
            fixture.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
