#!/usr/bin/env python3
"""Exercise the optional state writer on native OpenCode with loopback fixtures."""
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
        require(version == f"opencode v{VERSION}", f"Expected OpenCode v{VERSION}; got {version}")

        template = ROOT / "Template"
        shutil.copytree(template / ".opencode", project / ".opencode")
        shutil.copytree(template / ".project", project / ".project")
        shutil.copyfile(template / "AGENTS.md", project / "AGENTS.md")
        shutil.copyfile(HERE / f"{ROLE}.md", project / ".opencode" / "agents" / f"{ROLE}.md")
        cfg = json.loads((template / "opencode.json").read_text())
        require(cfg["default_agent"] != ROLE, "optional role must not become the default")
        cfg["providers"] = {"fixture": {
            "package": "@opencode/ai/providers/openai-compatible",
            "settings": {"baseURL": f"http://127.0.0.1:{fixture.server_port}/v1"},
            "models": {"demo": {"name": "Loopback fixture", "capabilities": {"tools": True}}},
        }}
        (project / "opencode.json").write_text(json.dumps(cfg))
        before = "# Synthetic fixture\n\n- Step: T-001\n- Status: planned\n- Evidence: pending\n"
        after = before.replace("Evidence: pending", "Evidence: SYN-T001 confirmed")
        (project / WORK).write_text(before)
        (project / "product.txt").write_text("untouched\n")
        external = temp / "outside.txt"
        external.write_text("synthetic outside data\n")
        fixture.requests = []
        fixture.cases = {
            "read_work": ("read", {"path": WORK}),
            "approve_once": edit(WORK, "Evidence: pending", "Evidence: SYN-T001 confirmed"),
            "asks_again": edit(WORK, "SYN-T001 confirmed", "unexpected second edit"),
            "reject_product": edit("product.txt", "untouched", "product changed"),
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

                own = session("approved evidence and denial of a second edit")
                offered = {"edit", "write"}
                run_case(api, fixture, own, project, "read_work", agent=ROLE, offered=offered,
                         state=(WORK, before, before))
                run_case(api, fixture, own, project, "approve_once", agent=ROLE, offered=offered,
                         reply="once", state=(WORK, before, after))
                run_case(api, fixture, own, project, "asks_again", agent=ROLE, offered=offered,
                         reply="reject", state=(WORK, after, after), denied=True)
                for case, state in (
                    ("reject_product", ("product.txt", "untouched\n", "untouched\n")),
                    ("reject_shell", (WORK, after, after)),
                    ("reject_external", (WORK, after, after)),
                ):
                    run_case(api, fixture, session(case), project, case, agent=ROLE,
                             offered=offered, state=state, denied=True)
                for key, request in fixture.requests:
                    names = {t["function"]["name"] for t in request.get("tools", [])}
                    require(not names & {"shell", "subagent", "execute"}, f"{key}: unsafe tools offered: {names}")
        finally:
            fixture.shutdown()
            thread.join()
    print("PASS optional state-writer native role/scoping test; fixed mock provider only")


if __name__ == "__main__":
    main()
