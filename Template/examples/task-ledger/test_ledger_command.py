#!/usr/bin/env python3
"""Verify the optional Ledger command and ordinary chat in native v2.4.4."""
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

from governance_fixture import Fixture  # noqa: E402
from review_fixture import VERSION, native_server, require  # noqa: E402


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", default="opencode")
    args = parser.parse_args()
    binary = str(Path(shutil.which(args.opencode) or args.opencode).resolve())

    with TemporaryDirectory(prefix="opencode-ledger-command-") as work, ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as fixture:
        temp = Path(work)
        home, project = temp / "home", temp / "project"
        home.mkdir()
        project.mkdir()
        secret = secrets.token_urlsafe(27)
        env = {"PATH": os.environ["PATH"], "HOME": str(home), "OPENCODE_PASSWORD": secret,
               "OPENCODE_DISABLE_AUTOUPDATE": "1"}
        env.update({f"XDG_{key}_HOME": str(home / key.lower()) for key in ("CONFIG", "CACHE", "DATA", "STATE")})
        version = subprocess.check_output([binary, "--version"], env=env, cwd=project, text=True).strip()
        require(version == f"opencode v{VERSION}", f"Expected OpenCode v{VERSION}; got {version}")

        template = ROOT / "Template"
        shutil.copytree(template / ".opencode", project / ".opencode")
        (project / "AGENTS.md").write_text("Ledger-only sample: no competing work.md.\n")
        shutil.copyfile(HERE / "arbeit-ledger.md", project / ".opencode" / "commands" / "arbeit-ledger.md")
        cfg = json.loads((template / "opencode.json").read_text())
        cfg["providers"] = {"fixture": {
            "package": "@opencode/ai/providers/openai-compatible",
            "settings": {"baseURL": f"http://127.0.0.1:{fixture.server_port}/v1"},
            "models": {"demo": {"name": "Loopback fixture", "capabilities": {"tools": True}}},
        }}
        (project / "opencode.json").write_text(json.dumps(cfg))
        ledger = project / ".project" / "tasks.json"
        ledger.parent.mkdir()
        shutil.copyfile(ROOT / "maintainer" / "fixtures" / "tasks-20.json", ledger)
        projection = subprocess.check_output([sys.executable, HERE / "ledger.py", "--file", ledger, "resume"],
                                             encoding="utf-8").strip()
        data = json.loads(projection)
        require(data["suggested_step"] == "T-010-S02" and data["authorized"] is False, "wrong fixture projection")
        fixture.requests = []
        fixture.cases = {"optional_command": None, "plain_projection": None}
        subprocess.run(["git", "init", "-q"], env=env, cwd=project, check=True)

        def snapshot():
            return {p.relative_to(project): p.read_bytes() for p in project.rglob("*")
                    if p.is_file() and ".git" not in p.parts}

        before = snapshot()
        thread = Thread(target=fixture.serve_forever, daemon=True)
        thread.start()
        try:
            with native_server(binary, project, env, secret) as api:
                sid = api("/session", {"title": "Ledger resume inventory", "location": {"directory": str(project)},
                                       "model": {"providerID": "fixture", "id": "demo"}})["data"]["id"]
                session = "/session/" + sid
                for case, route, payload, expected in (
                    ("optional_command", "/command", {"name": "arbeit-ledger", "text": ""}, "keine Tools"),
                    ("plain_projection", "/prompt", {"text": projection}, projection),
                ):
                    fixture.active_case = case
                    api(session + route, payload)
                    until = monotonic() + 20
                    while True:
                        msgs = api(session + "/message")["data"]
                        if (msgs and msgs[0].get("type") == "idle"
                                and f"GATE_FIXTURE_DONE_{case}" in json.dumps(msgs)):
                            break
                        require(monotonic() < until, f"fixture did not complete {case}: {json.dumps(msgs)[:1000]}")
                        sleep(.1)
                    requests = [r for key, r in fixture.requests if key == case]
                    require(requests, f"missing model request: {case}")
                    require(any(expected in str(m.get("content")) for m in requests[0]["messages"]),
                            f"missing expected prompt data: {case}")
                    require(api(session)["data"]["agent"] == "plan", f"wrong agent: {case}")
                    for r in requests:
                        offered = {t["function"]["name"] for t in r.get("tools", [])}
                        require(not offered & {"edit", "write", "shell", "subagent", "execute"},
                                f"mutating tools offered in opt-in Ledger view: {offered}")
                    require(api(session + "/permission")["data"] == [], f"unexpected approval: {case}")
                    print(f"PASS {case}: plan agent, expected input, no write/shell/delegation tools or approval")
                require(snapshot() == before, "project content changed")
        finally:
            fixture.shutdown()
            thread.join()
    print("PASS optional Ledger dispatch and plain projection in native OpenCode; no real model judgment tested")


if __name__ == "__main__":
    main()
