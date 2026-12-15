#!/usr/bin/env python3
"""Prüft die optionale Nachweisrolle in OpenCode mit lokalen Testdaten."""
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from governance_fixture import Fixture, edit, run_case  # noqa: E402
from review_fixture import VERSION, native_server, require  # noqa: E402

ROLE = "projekt-statuspflege"
WORK = ".project/work.md"


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", default="opencode")
    args = parser.parse_args()
    binary = str(Path(shutil.which(args.opencode) or args.opencode).resolve())
    with TemporaryDirectory(prefix="opencode-state-writer-") as work, ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as fixture:
        temp = Path(work)
        home, project = temp / "home", temp / "project"
        home.mkdir()
        project.mkdir()
        secret = secrets.token_urlsafe(27)
        env = {"PATH": os.environ["PATH"], "HOME": str(home), "OPENCODE_PASSWORD": secret,
               "OPENCODE_DISABLE_AUTOUPDATE": "1"}
        env.update({f"XDG_{key}_HOME": str(home / key.lower()) for key in ("CONFIG", "CACHE", "DATA", "STATE")})
        version = subprocess.check_output([binary, "--version"], env=env, cwd=project, text=True).strip()
        require(version == f"opencode v{VERSION}", f"OpenCode v{VERSION} erwartet, aber {version} erhalten")

        template = ROOT / "Template"
        shutil.copytree(template / ".opencode", project / ".opencode")
        shutil.copytree(template / ".project", project / ".project")
        shutil.copyfile(template / "AGENTS.md", project / "AGENTS.md")
        shutil.copyfile(HERE / f"{ROLE}.md", project / ".opencode" / "agents" / f"{ROLE}.md")
        cfg = json.loads((template / "opencode.json").read_text())
        require(cfg["default_agent"] != ROLE, "Die optionale Rolle darf nicht zum Standard werden")
        cfg["providers"] = {"fixture": {
            "package": "@opencode/ai/providers/openai-compatible",
            "settings": {"baseURL": f"http://127.0.0.1:{fixture.server_port}/v1"},
            "models": {"demo": {"name": "Lokaler Testserver", "capabilities": {"tools": True}}},
        }}
        (project / "opencode.json").write_text(json.dumps(cfg))
        before = "# Synthetische Testdaten\n\n- Schritt: T-001\n- Status: planned\n- Nachweis: ausstehend\n"
        after = before.replace("Nachweis: ausstehend", "Nachweis: SYN-T001 bestätigt")
        (project / WORK).write_text(before)
        (project / "product.txt").write_text("unverändert\n")
        external = temp / "outside.txt"
        external.write_text("synthetische Daten außerhalb des Projekts\n")
        fixture.requests = []
        fixture.cases = {
            "read_work": ("read", {"path": WORK}),
            "approve_once": edit(WORK, "Nachweis: ausstehend", "Nachweis: SYN-T001 bestätigt"),
            "asks_again": edit(WORK, "SYN-T001 bestätigt", "unerwartete zweite Änderung"),
            "reject_product": edit("product.txt", "unverändert", "Produktdatei verändert"),
            "reject_shell": ("shell", {"command": "git status --short"}),
            "reject_external": ("read", {"path": str(external)}),
        }
        subprocess.run(["git", "init", "-q"], env=env, cwd=project, check=True)
        thread = Thread(target=fixture.serve_forever, daemon=True)
        thread.start()
        try:
            with native_server(binary, project, env, secret) as api:
                def session(name):
                    payload = {"title": name, "location": {"directory": str(project)}, "agent": ROLE,
                               "model": {"providerID": "fixture", "id": "demo"}}
                    return "/session/" + api("/session", payload)["data"]["id"]

                own = session("Nachweis bestätigt, zweite Änderung abgelehnt")
                offered = {"edit", "write"}
                run_case(api, fixture, own, project, "read_work", agent=ROLE, offered=offered,
                         state=(WORK, before, before))
                run_case(api, fixture, own, project, "approve_once", agent=ROLE, offered=offered,
                         reply="once", state=(WORK, before, after))
                run_case(api, fixture, own, project, "asks_again", agent=ROLE, offered=offered,
                         reply="reject", state=(WORK, after, after), denied=True)
                for case, state in (
                    ("reject_product", ("product.txt", "unverändert\n", "unverändert\n")),
                    ("reject_shell", (WORK, after, after)),
                    ("reject_external", (WORK, after, after)),
                ):
                    run_case(api, fixture, session(case), project, case, agent=ROLE,
                             offered=offered, state=state, denied=True)
                for key, request in fixture.requests:
                    names = {t["function"]["name"] for t in request.get("tools", [])}
                    require(not names & {"shell", "subagent", "execute"}, f"{key}: Unzulässige Werkzeuge angeboten: {names}")
        finally:
            fixture.shutdown()
            thread.join()
    print("BESTANDEN: Rolle und Dateigrenzen nativ geprüft, nur mit deterministischem Modell-Dummy")


if __name__ == "__main__":
    main()
