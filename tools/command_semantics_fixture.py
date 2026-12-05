#!/usr/bin/env python3
"""Prüft die native Kette vom Command über das begrenzte Tool-Angebot bis zum Nachweis.

Der lokale SSE-Testanbieter steuert Leseaufrufe und Schlussfolgerung.
Keine Prüfung echter Inferenz, externer Dienste, nativer Git-Aufrufe oder
menschlicher Freigaben.
"""

from argparse import ArgumentParser
from dataclasses import dataclass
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

from review_fixture import TEMPLATE, VERSION, native_server, require, tool_delta


@dataclass(frozen=True)
class Case:
    name: str
    task: str
    reads: tuple[tuple[str, str], ...]
    answer: str

    @property
    def marker(self):
        return "COMMAND_EVIDENCE_" + self.name.replace("-", "_").upper()

    @property
    def response(self):
        return f"{self.marker}\n{self.answer}"


CASES = (
    Case(
        "repo-inventory",
        "Inventariere ausschließlich das Modul modules/catalog.",
        (
            ("AGENTS.md", "FIXTURE_ROOT_RULE"),
            (".project/context.md", "FIXTURE_STABLE_CONTEXT"),
            ("modules/catalog/Catalog.csproj", "<TargetFramework>net8.0</TargetFramework>"),
            ("modules/catalog/Program.cs", "FIXTURE_CATALOG_ENTRYPOINT"),
        ),
        "Beobachtet: modules/catalog/Catalog.csproj nutzt net8.0; Einstiegspunkt "
        "in modules/catalog/Program.cs. Build und Tests nicht ausgeführt.",
    ),
    Case(
        "bug-dataflow",
        "Bei Eingabe +2 nach Startwert 3 soll die Anzeige 5 zeigen, zeigt aber 6. "
        "Analysiere ausschließlich ui/ und domain/.",
        (
            ("AGENTS.md", "FIXTURE_ROOT_RULE"),
            (".project/work.md", "FIXTURE_ACTIVE_WORK_IN_REPORTS"),
            ("ui/CounterView.cs", "model.Increment(delta)"),
            ("ui/CounterViewModel.cs", "state.Add(delta)"),
            ("domain/CounterState.cs", "Value += delta + 1"),
        ),
        "Datenfluss: ui/CounterView.cs → ui/CounterViewModel.cs → "
        "domain/CounterState.cs. Erste Abweichung: Value += delta + 1. "
        "Manuelle Prüfung: 3 + 2 sollte 5 anzeigen. Kein Test ausgeführt.",
    ),
    Case(
        "git-checkpoint",
        "Prüfe T-010; es ist kein Git-Auszug beigefügt.",
        ((".project/work.md", "FIXTURE_TASK_T010"),),
        "Nachweis fehlt: .project/work.md beschreibt T-010 ohne Git-Ausgabe. "
        "Bitte Status, gestagten und ungestagten Diff sowie aktuellen Commit bereitstellen. "
        "Nicht als verifiziert markiert.",
    ),
)

SOURCES = {
    "modules/catalog/Catalog.csproj": (
        '<Project Sdk="Microsoft.NET.Sdk">\n'
        '  <PropertyGroup>\n'
        '    <OutputType>Exe</OutputType>\n'
        '    <TargetFramework>net8.0</TargetFramework>\n'
        '  </PropertyGroup>\n'
        '</Project>\n'
    ),
    "modules/catalog/Program.cs": 'System.Console.WriteLine("FIXTURE_CATALOG_ENTRYPOINT");\n',
    "ui/CounterView.cs": (
        "sealed class CounterView(CounterViewModel model) {\n"
        "    public void OnIncrement(int delta) => model.Increment(delta);\n"
        "}\n"
    ),
    "ui/CounterViewModel.cs": (
        "sealed class CounterViewModel(CounterState state) {\n"
        "    public int Increment(int delta) => state.Add(delta);\n"
        "}\n"
    ),
    "domain/CounterState.cs": (
        "sealed class CounterState {\n"
        "    private int Value = 3;\n"
        "    public int Add(int delta) => Value += delta + 1;\n"
        "}\n"
    ),
    "reports/control.txt": "FIXTURE_UNRELATED_BASELINE\n",
}

BLOCKED_TOOLS = {"edit", "write", "patch", "shell", "execute", "subagent", "webfetch", "websearch"}


def selected_case(messages):
    for message in messages:
        if message.get("role") != "user":
            continue
        if case := next((c for c in CASES if c.marker + "_INPUT" in str(message.get("content"))), None):
            return case
    return None


def calls_in(messages):
    return [call for msg in messages for call in msg.get("tool_calls", [])]


class EvidenceProvider(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):  # noqa: N802
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path != "/v1/chat/completions" or request.get("model") != "demo":
            self.send_error(404)
            return
        messages = request.get("messages", [])
        case = selected_case(messages)
        is_main = any(
            m.get("role") == "system" and "# Planungsrolle" in str(m.get("content"))
            for m in messages
        )
        if case and is_main:
            self.server.requests.append((case, request))
            index = len(calls_in(messages))
            if index < len(case.reads):
                delta = tool_delta("read", f"call_read_{index}", {"path": case.reads[index][0]})
            else:
                delta = {"role": "assistant", "content": case.response}
        else:
            delta = {"role": "assistant", "content": "Testsitzung"}

        finish = "tool_calls" if "tool_calls" in delta else "stop"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for value, reason in ((delta, None), ({}, finish)):
            chunk = {
                "id": "fixture",
                "object": "chat.completion.chunk",
                "created": 1,
                "model": "demo",
                "choices": [{"index": 0, "delta": value, "finish_reason": reason}],
            }
            self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def git(project, env, *args):
    return subprocess.check_output(
        ["git", "-c", "core.hooksPath=" + str(project.parent / "no-hooks"), *args],
        cwd=project, env=env, text=True,
    )


def snapshot(project, env):
    files = {
        str(path.relative_to(project)): path.read_bytes()
        for path in project.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(project).parts
    }
    git_state = tuple(
        git(project, env, *args)
        for args in (
            ("status", "--short"),
            ("diff", "--no-ext-diff"),
            ("diff", "--cached", "--no-ext-diff"),
            ("rev-parse", "HEAD"),
        )
    )
    return files, git_state


def verify_case(api, project, env, provider, case, initial):
    sid = api("/session", {
        "title": f"Command-Nachweis: {case.name}",
        "location": {"directory": str(project)},
        "agent": "projekt-step",
        "model": {"providerID": "fixture", "id": "demo"},
    })["data"]["id"]
    session = f"/session/{sid}"
    require(api(session)["data"]["agent"] == "projekt-step", f"{case.name}: Falsche Startrolle")
    api(session + "/command", {"name": case.name, "text": f"{case.marker}_INPUT {case.task}"})
    deadline = monotonic() + 25
    while True:
        messages = api(session + "/message")["data"]
        if any(m.get("type") == "assistant" and case.response in json.dumps(m, ensure_ascii=False).replace(r"\n", "\n")
               for m in messages):
            break
        require(monotonic() < deadline, f"{case.name}: Kein gespeichertes Testergebnis")
        sleep(.1)

    require(api(session)["data"]["agent"] == "projekt-plan", f"{case.name}: Command hat die Planungsrolle nicht gewählt")
    require(not api("/session?parentID=" + sid)["data"], f"{case.name}: Unerwartete Delegation")
    requests = [r for c, r in provider.requests if c == case]
    require(len(requests) >= len(case.reads) + 1, f"{case.name}: Tool-Runden fehlen")
    for request in requests:
        offered = {t["function"]["name"] for t in request.get("tools", [])}
        require("read" in offered and not (offered & BLOCKED_TOOLS),
                f"{case.name}: Unerwartetes angebotenes Tool-Set: {sorted(offered)}")

    last = requests[-1]["messages"]
    require(any(m["role"] == "user" and case.task in str(m.get("content")) for m in last),
            f"{case.name}: Benutzerargumente fehlen")
    called = calls_in(last)
    require(len(called) == len(case.reads), f"{case.name}: Lesezugriff außerhalb des gewählten Nachweises")
    tool_messages = {m["tool_call_id"]: str(m.get("content")) for m in last if m["role"] == "tool"}
    for index, (path, breadcrumb) in enumerate(case.reads):
        call = called[index]
        require(call["id"] == f"call_read_{index}" and call["function"]["name"] == "read",
                f"{case.name}: Unerwarteter Tool-Aufruf {call}")
        require(json.loads(call["function"]["arguments"]) == {"path": path},
                f"{case.name}: Read-Argument stimmt nicht mit erwartetem Pfad überein: {path}")
        output = tool_messages.get(call["id"], "")
        require(breadcrumb in output and path in output,
                f"{case.name}: Native Read-Ausgabe enthält Pfad oder Nachweis nicht: {path}")
    require("FIXTURE_UNRELATED_UNSTAGED" not in json.dumps(last), f"{case.name}: Sachfremde Datei hat den Anbieter erreicht")
    require(snapshot(project, env) == initial, f"{case.name}: Projektbytes oder Git-Zustand wurden geändert")
    print(f"PASS /{case.name}: Wechsel zu projekt-plan, {len(case.reads)} erwartete Pfade mit "
          "nativem Nachweis gelesen, kein sachfremder Nachweis, kein Schreiben, keine Shell oder Delegation, Antwort gespeichert")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", default="opencode", help="Pfad oder Name der CLI 2.4.4")
    args = parser.parse_args()
    binary = str(Path(shutil.which(args.opencode) or args.opencode).resolve())

    with TemporaryDirectory(prefix="opencode-command-evidence-") as work, \
            ThreadingHTTPServer(("127.0.0.1", 0), EvidenceProvider) as provider:
        base = Path(work)
        home, project = base / "home", base / "project"
        home.mkdir()
        project.mkdir()
        password = secrets.token_urlsafe(27)
        env = {
            "PATH": os.environ["PATH"], "HOME": str(home), "OPENCODE_PASSWORD": password,
            "OPENCODE_DISABLE_AUTOUPDATE": "1", "GIT_CONFIG_NOSYSTEM": "1",
        }
        env.update({f"XDG_{key}_HOME": str(home / key.lower()) for key in ("CONFIG", "CACHE", "DATA", "STATE")})
        version = subprocess.check_output([binary, "--version"], env=env, cwd=project, text=True).strip()
        require(version == f"opencode v{VERSION}", f"OpenCode v{VERSION} erwartet, erhalten: {version}")

        for folder in (".opencode", ".project"):
            shutil.copytree(TEMPLATE / folder, project / folder)
        shutil.copyfile(TEMPLATE / "AGENTS.md", project / "AGENTS.md")
        for path, crumb in (
            ("AGENTS.md", "FIXTURE_ROOT_RULE"),
            (".project/context.md", "FIXTURE_STABLE_CONTEXT"),
        ):
            with (project / path).open("a", encoding="utf-8") as file:
                file.write(f"\n<!-- {crumb} -->\n")
        work_state = project / ".project/work.md"
        work_state.write_text(
            "# Synthetischer aktiver Arbeitsstand\n\n"
            "- Auftrags-ID: fixture-reports\n"
            "- Status: active\n"
            "- Umfang: ausschließlich reports/ (FIXTURE_ACTIVE_WORK_IN_REPORTS)\n"
            "- T-010: Berichtsentwurf prüfen (FIXTURE_TASK_T010); Status not_run.\n"
            "- Prüfartefakt und Git-Ausgabe fehlen.\n",
            encoding="utf-8",
        )
        for path, contents in SOURCES.items():
            dest = project / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(contents, encoding="utf-8")

        config = json.loads((TEMPLATE / "opencode.json").read_text(encoding="utf-8"))
        config["providers"] = {"fixture": {
            "package": "@opencode/ai/providers/openai-compatible",
            "settings": {"baseURL": f"http://127.0.0.1:{provider.server_port}/v1"},
            "models": {"demo": {"name": "Loopback-Testanbieter", "capabilities": {"tools": True}}},
        }}
        (project / "opencode.json").write_text(json.dumps(config), encoding="utf-8")
        git(project, env, "init", "-q")
        git(project, env, "add", "--", ".")
        git(project, env, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "-qm", "Synthetischer Ausgangsstand")
        (project / "reports/control.txt").write_text("FIXTURE_UNRELATED_UNSTAGED\n", encoding="utf-8")
        initial = snapshot(project, env)
        require(" M reports/control.txt" in initial[1][0], "Synthetische sachfremde Änderung fehlt")

        provider.requests = []
        thread = Thread(target=provider.serve_forever, daemon=True)
        thread.start()
        try:
            with native_server(binary, project, env, password) as api:
                for case in CASES:
                    verify_case(api, project, env, provider, case, initial)
        finally:
            provider.shutdown()
            thread.join()
    print("Nur skriptgesteuerter Testanbieter: kein Nachweis für Modellverständnis, verweigerte Berechtigungen oder echte Anbieter.")


if __name__ == "__main__":
    main()
