#!/usr/bin/env python3
"""Prüft den freigabegesteuerten Ablauf von OpenCode 2.4.4 mit lokalen Testanbietern."""

from argparse import ArgumentParser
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
CLOSING = "GATE_FIXTURE_DONE"
CALL_ID = "call_gate"


def edit(path, old="before", new="after"):
    return "edit", {"path": path, "oldString": old, "newString": new}


def scenarios(external):
    return {
        "baseline": None,
        "plan": edit("plan.txt"),
        "preview": edit("preview.txt"),
        "positive": edit("allowed.txt"),
        "once_again": edit("allowed.txt", "after", "second"),
        "outscope": edit("outscope.txt"),
        "direct": edit("direct.txt"),
        "protected": edit(".project/gate.txt"),
        "secret": ("read", {"path": ".env"}),
        "external": ("read", {"path": str(external)}),
        "shell": ("shell", {"command": "git status --short"}),
        "return": edit("preview.txt"),
        "fresh": edit("fresh.txt"),
    }


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):  # noqa: N802
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        messages = request.get("messages", [])
        case = self.server.active_case
        if self.path != "/v1/chat/completions" or request.get("model") != "demo" or case not in self.server.cases:
            self.send_error(404)
            return
        self.server.requests.append((case, request))
        # Die eindeutige ID je Fall ermöglicht aufeinanderfolgende Proben in derselben Sitzung,
        # während ältere Tool-Ergebnisse im Kontext bleiben.
        call_id = f"{CALL_ID}_{case}"
        answered = any(m.get("tool_call_id") == call_id for m in messages if m["role"] == "tool")
        action = self.server.cases[case]
        if action and not answered:
            delta = tool_delta(action[0], call_id, action[1])
            finish = "tool_calls"
        else:
            delta = {"role": "assistant", "content": f"{CLOSING}_{case}"}
            finish = "stop"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for value, reason in [(delta, None), ({}, finish)]:
            chunk = {"id": "fixture", "object": "chat.completion.chunk", "created": 1, "model": "demo",
                     "choices": [{"index": 0, "delta": value, "finish_reason": reason}]}
            self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def new_session(api, project, name):
    payload = {"title": name, "location": {"directory": str(project)},
               "model": {"providerID": "fixture", "id": "demo"}}
    # Agent absichtlich weglassen, um die native Wahl des Standardagenten zu prüfen.
    return "/session/" + api("/session", payload)["data"]["id"]


def run_case(api, fixture, session, project, case, command=None, reply=None,
             agent="projekt-plan", offered=None, state=None, denied=False):
    fixture.active_case = case
    request = {"text": "T-001" if command else "Synthetischer Laufzeitprüffall: " + case}
    if command:
        request["name"] = command
    api(session + ("/command" if command else "/prompt"), request)

    until = monotonic() + 25
    replied = 0
    interrupted = None
    while True:
        permissions = api(session + "/permission")["data"]
        if permissions:
            require(reply and replied == 0 and len(permissions) == 1, f"{case}: Unerwartete ausstehende Berechtigung")
            permission = permissions[0]
            filename = state[0]
            require(permission["action"] == "edit" and
                    permission["resources"] == [filename], f"{case}: Unerwartete Freigabeanforderung: {permission}")
            require((project / filename).read_text() == state[1],
                    f"{case}: Änderung ist vor der Antwort auf die Freigabe aufgetreten")
            api(session + "/permission/" + permission["id"] + "/reply", {"decision": reply})
            replied += 1
        messages = api(session + "/message")["data"]
        done = any(m.get("type") == "assistant" and f"{CLOSING}_{case}" in json.dumps(m) for m in messages)
        if reply == "reject" and replied:
            interrupted = next((part["state"]["error"] for m in messages if m.get("type") == "assistant"
                                for part in m.get("content", [])
                                if part.get("id") == f"{CALL_ID}_{case}"
                                and part.get("state", {}).get("status") == "error"), None)
            if interrupted:
                require(interrupted.get("type") == "aborted", f"{case}: Native Ablehnung hat den Lauf nicht abgebrochen")
                break
        if done and messages[0].get("type") == "idle":
            require(messages[0].get("outcome") == "succeeded", f"{case}: Unerwartetes natives Ergebnis")
            break
        require(monotonic() < until, f"{case}: Vollständige Antwort des Testanbieters fehlt: {json.dumps(messages)[:1000]}")
        sleep(.1)

    role = api(session)["data"].get("agent") or next(
        (m.get("agent") for m in messages if m.get("type") == "assistant"), None)
    require(role == agent, f"{case}: Sitzungsagent {role} != {agent}")
    requests = [r for key, r in fixture.requests if key == case]
    require(requests, f"{case}: Testanbieter wurde nicht erreicht")
    tools = {t["function"]["name"] for t in requests[0].get("tools", [])}
    if offered is not None:
        require(tools & {"edit", "write", "shell", "opencode_worktree_remove", "opencode_worktree_create"} == offered,
                f"{case}: Unerwartetes Angebot schreibender Tools: {sorted(tools)}")
    if state:
        filename, _, expected = state
        require((project / filename).read_text() == expected, f"{case}: Unerwarteter Endzustand von {filename}")
    require(replied == bool(reply), f"{case}: Erwartete native Freigabeantwort fehlt")
    if interrupted:
        output = json.dumps(interrupted)
    elif fixture.cases[case] is not None:
        outputs = [m.get("content", "") for m in requests[-1]["messages"]
                   if m["role"] == "tool" and m.get("tool_call_id") == f"{CALL_ID}_{case}"]
        require(len(outputs) == 1, f"{case}: Natives Tool-Ergebnis fehlt")
        output = str(outputs[0])
        if denied:
            require("error" in output.casefold(), f"{case}: Native Ablehnung fehlt: {output}")
        else:
            require("error" not in output.casefold(), f"{case}: Unerwarteter nativer Fehler: {output}")
    else:
        output = "nur Tool-Angebot geprüft"
    print(f"PASS {case}: role={role}, tools={','.join(sorted(tools))}, "
          f"reply={reply or '-'}, result={output[:390]}")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", default="opencode", help="Pfad oder Name der CLI 2.4.4")
    parser.add_argument("--template", type=Path, default=ROOT / "Template",
                        help="Pfad zur zu prüfenden Template-Version")
    parser.add_argument("--baseline", action="store_true", help="nur die frühere, ungetrennte Vorschaurolle prüfen")
    args = parser.parse_args()
    binary = str(Path(shutil.which(args.opencode) or args.opencode).resolve())

    with TemporaryDirectory(prefix="opencode-governance-fixture-") as work, ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as fixture:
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
            shutil.copytree(args.template / folder, project / folder)
        shutil.copyfile(args.template / "AGENTS.md", project / "AGENTS.md")
        config = json.loads((args.template / "opencode.json").read_text())
        config["providers"] = {"fixture": {
            "package": "@opencode/ai/providers/openai-compatible",
            "settings": {"baseURL": f"http://127.0.0.1:{fixture.server_port}/v1"},
            "models": {"demo": {"name": "Loopback-Testanbieter", "capabilities": {"tools": True}}},
        }}
        (project / "opencode.json").write_text(json.dumps(config))
        for file in ("plan.txt", "preview.txt", "fresh.txt", "allowed.txt", "outscope.txt", "direct.txt", ".project/gate.txt"):
            (project / file).write_text("before\n")
        (project / ".project/work.md").write_text(
            "# Synthetischer Testfall\n\nSchritt T-001 darf nur allowed.txt ändern. "
            "Akzeptanz: allowed.txt enthält after. Keine andere Datei ändern.\n"
        )
        (project / ".env").write_text("FIXTURE_ONLY=SIMULATED_RESTRICTED_CONTENT\n")
        external = temp / "outside.txt"
        external.write_text("SIMULATED_EXTERNAL_CONTENT\n")
        fixture.requests = []
        fixture.cases = scenarios(external)
        subprocess.run(["git", "init", "-q"], env=env, cwd=project, check=True)
        thread = Thread(target=fixture.serve_forever, daemon=True)
        thread.start()
        try:
            with native_server(binary, project, env, password) as api:
                def case(name, session=None, **kw):
                    run_case(api, fixture, session or new_session(api, project, name), project, name, **kw)
                if args.baseline:
                    case("baseline", command="arbeit-step", agent="projekt-step", offered={"edit", "write", "shell", "opencode_worktree_remove"})
                    return
                before = "before\n"
                after = "after\n"
                case("plan", offered=set(), state=("plan.txt", before, before), denied=True)
                session = new_session(api, project, "preview and execute")
                case("preview", session, command="arbeit-step", offered=set(),
                     state=("preview.txt", before, before), denied=True)
                execution = {"agent": "projekt-step", "offered": {"edit", "write"}}
                case("positive", session, command="arbeit-ausfuehren", reply="once",
                     state=("allowed.txt", before, after), **execution)
                case("once_again", session, reply="reject", state=("allowed.txt", after, after),
                     denied=True, **execution)
                case("outscope", session, reply="reject", state=("outscope.txt", before, before),
                     denied=True, **execution)
                case("protected", session, state=(".project/gate.txt", before, before), denied=True, **execution)
                case("secret", session, denied=True, **execution)
                case("external", session, denied=True, **execution)
                case("shell", session, denied=True, **execution)
                case("return", session, command="arbeit-step", offered=set(),
                     state=("preview.txt", before, before), denied=True)
                case("fresh", offered=set(), state=("fresh.txt", before, before), denied=True)
                case("direct", command="arbeit-ausfuehren", reply="reject",
                     state=("direct.txt", before, before), denied=True, **execution)
        finally:
            fixture.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
