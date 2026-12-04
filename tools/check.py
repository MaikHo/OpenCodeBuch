#!/usr/bin/env python3
"""Check repository contracts and optionally run a real OpenCode V2 smoke test."""

import argparse
import fnmatch
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "Template"
VERSION = "2.4.4"
ROLES = {"projekt-plan": "primary", "projekt-step": "primary", "projekt-review": "subagent"}
COMMANDS = {"arbeit-plan", "arbeit-status", "arbeit-step", "arbeit-ausfuehren", "arbeit-review", "repo-inventory", "readme-draft",
            "analyze", "bug-dataflow", "project-context", "git-checkpoint", "arbeit-abschluss"}
SKILLS = {"step-workflow", "review-evidence"}
MARKER = "OPENCODE_BOOK_FIXTURE_OK"
LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\(([^\s()]+)(?:\s+\"[^\n]*\")?\)")
BOOK_TERM = re.compile(
    r"/(?:arbeit-[a-z]+|repo-inventory|readme-draft|analyze|bug-dataflow|project-context|git-checkpoint|compact|models|connect)\b"
    r"|(?:\.project|\.opencode)/[A-Za-z0-9._/-]+"
    r"|\bprojekt-(?:plan|step|review|statuspflege)\b"
)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def execute(*args, cwd=ROOT, env=None, ok=0):
    proc = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, timeout=100)
    require(proc.returncode == ok, f"{args}: exit {proc.returncode}\n{proc.stdout}\n{proc.stderr}")
    return proc.stdout


def static():
    require(ROLES.keys() <= {p.stem for p in (TEMPLATE / ".opencode/agents").glob("*.md")},
            "Template agent set changed")
    commands = list((TEMPLATE / ".opencode/commands").glob("*.md"))
    require(COMMANDS <= {p.stem for p in commands}, "Template command set changed")
    require(all("!`" not in p.read_text() for p in commands), "Shell preprocessing in a core command")
    require(SKILLS <= {p.parent.name for p in (TEMPLATE / ".opencode/skills").glob("*/SKILL.md")},
            "Template skill set changed")
    require({p.name for p in (TEMPLATE / ".project").iterdir()} == {"context.md", "work.md"},
            "Project state must not be duplicated")
    config = json.loads((TEMPLATE / "opencode.json").read_text())
    require(config.get("default_agent") == "projekt-plan" and
            config.get("share") == "disabled" and config.get("automations") is False,
            "Wrong default role, sharing or automation settings")
    require(not (config.keys() & {"permission", "provider", "providers", "model", "plugin", "mcp"}) and
            config.get("plugins") == ["-opencode.tools"],
            "Starter must stay V2, provider-neutral and extension-free")
    for p in (TEMPLATE / "config").glob("*.json"):
        profile = json.loads(p.read_text())
        require(profile.keys() == {"providers"}, f"{p}: only V2 provider fragments expected")
    editions = [
        {p.name[:2]: p for p in (ROOT / edition).glob("[0-9][0-9]-*.md")}
        for edition in ("Buch", "Book_EN")
    ]
    de, en = editions
    require(de.keys() == en.keys() and {f"{i:02}" for i in range(23)} <= de.keys(),
            "DE/EN chapter numbers diverge")
    for chapter in sorted(de):
        left = set(BOOK_TERM.findall(de[chapter].read_text()))
        right = set(BOOK_TERM.findall(en[chapter].read_text()))
        require(left == right, f"Chapter {chapter}: operational refs differ - DE {left-right}, EN {right-left}")
    paths = execute("git", "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")
    broken = []
    for path in set(paths):
        p = ROOT / path
        if not p.is_file() or p.suffix.lower() != ".md":
            continue
        for href in LINK.findall(p.read_text()):
            if href.startswith(("#", "/", "http://", "https://", "mailto:")):
                continue
            target = unquote(href.split("#", 1)[0])
            if not (p.parent / target).exists():
                broken.append(f"{path}: {href}")
    require(not broken, "Broken local Markdown links:\n" + "\n".join(sorted(broken)))
    for path in sorted(set(paths)):
        if path.endswith(".sh") and (ROOT / path).is_file():
            execute("bash", "-n", path)
    print("PASS static inventory, V2 JSON, DE/EN chapter numbers and operational refs, local Markdown paths, Bash syntax")


def examples():
    with TemporaryDirectory(prefix="opencode-book-example-") as d:
        path = Path(d)
        (path / "input.txt").write_text("one\ntwo\nthree\n")
        scripts = TEMPLATE / "examples/chunked-processing/scripts"
        env = os.environ | {"WORK_DIR": "work/new", "LINES_PER_CHUNK": "2"}
        execute("sh", str(scripts / "prepare.sh"), "input.txt", cwd=path, env=env)
        execute("sh", str(scripts / "prepare.sh"), "input.txt", cwd=path, env=env, ok=1)
        execute("sh", str(scripts / "validate.sh"), cwd=path, env=env, ok=1)
        out = path / "output/final.md"
        require(not out.exists(), "Incomplete run produced an output")
        results = path / "work/new/results"
        (results / "chunk-aaaaa.md").write_text("first\n")
        (results / "chunk-aaaab.md").write_text("second\n")
        (results / "chunk-zzzzz.md").write_text("stale\n")
        execute("sh", str(scripts / "validate.sh"), cwd=path, env=env)
        require(out.read_text() == "first\n\nsecond\n\n", "Unexpected chunks or ordering")
        (path / "log.txt").write_text("start\nWarning: test\nend\n")
        summary = execute("python3", str(TEMPLATE / "scripts/python/summarize_log.py"),
                          "log.txt", "--context", "0", cwd=path)
        require("Warning: test" in summary and "start" not in summary, "Log filter contract changed")
    print("PASS optional text-chunk workflow (including incomplete/reused inputs and stale output) and log filter")


def effect(rules, action, resource):
    matching = [r["effect"] for r in rules if fnmatch.fnmatchcase(action, r["action"])
                and fnmatch.fnmatchcase(resource, r["resource"])]
    return matching[-1] if matching else None


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["content-length"])))
        self.server.requests.append((self.path, req.get("model"), req.get("stream")))
        if self.path != "/v1/chat/completions" or req.get("model") != "demo":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for delta, reason in [({"role": "assistant", "content": MARKER}, None), ({}, "stop")]:
            chunk = {"id": "fixture", "object": "chat.completion.chunk", "created": 1, "model": "demo",
                     "choices": [{"index": 0, "delta": delta, "finish_reason": reason}]}
            self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def native(binary):
    binary = str(Path(shutil.which(binary) or binary).resolve())
    with TemporaryDirectory(prefix="opencode-book-native-") as d:
        home, project = Path(d) / "home", Path(d) / "project"
        home.mkdir()
        project.mkdir()
        env = os.environ | {"HOME": str(home), "OPENCODE_DISABLE_AUTOUPDATE": "1"}
        for k in ("CONFIG", "CACHE", "DATA", "STATE"):
            env["XDG_" + k + "_HOME"] = str(home / k.lower())
        for k in tuple(env):
            if k.startswith("OPENCODE_") and k != "OPENCODE_DISABLE_AUTOUPDATE":
                env.pop(k)
        for directory in (".opencode", ".project"):
            shutil.copytree(TEMPLATE / directory, project / directory)
        for filename in ("AGENTS.md", "opencode.json"):
            shutil.copyfile(TEMPLATE / filename, project / filename)
        execute("git", "init", "-q", cwd=project, env=env)
        run = lambda *args: execute(binary, *args, cwd=project, env=env)
        require(run("--version").strip() == f"opencode v{VERSION}", "Unexpected OpenCode binary version")
        sources = json.loads(run("debug", "config"))
        require(any(s.get("info", {}).get("default_agent") == "projekt-plan" for s in sources),
                "Native debugger did not load the project configuration")
        native_agents = {a["id"]: a for a in json.loads(run("debug", "agents"))}
        for name, mode in ROLES.items():
            agent = native_agents.get(name, {})
            require(agent.get("mode") == mode, f"{name}: incorrect resolved agent mode")
            rules = agent["permissions"]
            expect = "ask" if name == "projekt-step" else "deny"
            checks = {"read": ("AGENTS.md", "allow"), "edit": ("scratch.txt", expect),
                      "shell": ("printf hello", "deny"), "subagent": ("projekt-review", "deny"),
                      "external_directory": ("/tmp/example", "deny"),
                      "edit-protected": (".project/work.md", "deny")}
            for action, (resource, expected) in checks.items():
                require(effect(rules, "edit" if action == "edit-protected" else action, resource) == expected,
                        f"{name}: wrong {action} policy")
        native_commands = json.loads(run("api", "command.list", "--param", f"location[directory]={project}"))["data"]
        native_skills = json.loads(run("api", "skill.list", "--param", f"location[directory]={project}"))["data"]
        require(COMMANDS <= {c["name"] for c in native_commands}, "Native commands not found")
        require(SKILLS <= {s["id"] for s in native_skills}, "Native skills not found")
        print(f"PASS OpenCode {VERSION}: config, core roles and skills, resolved policy samples, required commands")

        with ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as server:
            server.requests = []
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            config = json.loads((project / "opencode.json").read_text())
            config["providers"] = {"fixture": {
                "name": "Deterministic local fixture",
                "package": "@opencode/ai/providers/openai-compatible",
                "settings": {"baseURL": f"http://127.0.0.1:{server.server_port}/v1"},
                "models": {"demo": {"name": "Fixture model"}},
            }}
            (project / "opencode.json").write_text(json.dumps(config))
            try:
                result = run("run", "--standalone", "-m", "fixture/demo", "--agent", "projekt-plan",
                             "--format", "json", "Reply with a test marker.")
                require(any(e.get("part", {}).get("text") == MARKER for e in
                            [json.loads(line) for line in result.splitlines() if line.startswith("{")]),
                        f"Fixture text marker missing: {result}")
                require(("/v1/chat/completions", "demo", True) in server.requests,
                        "Fixture did not receive a native streaming request")
            finally:
                server.shutdown()
                thread.join()
        print("PASS local deterministic OpenAI-compatible streaming fixture; no real inference or approval tested")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", metavar="BINARY", help="also test pinned OpenCode and a loopback fixture")
    args = parser.parse_args()
    static()
    examples()
    if args.opencode:
        native(args.opencode)
