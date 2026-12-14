#!/usr/bin/env python3
"""Lesendes OpenCode-Labor (v2.4.4) mit zwei Prozessen und echtem lokalem LLM-Endpunkt.

Keine Installation, kein Modell-Download, keine Zugangsdaten, keine Cloud-Anfrage,
keine kostenpflichtigen Dienste, keine Projektänderungen, keine automatischen
Freigaben. Der gewählte Anbieter erhält ausschließlich generierte Testdaten.
Ein kompatibler Endpunkt kann selbst weiterleiten: Nur eine selbst kontrollierte,
für lokale Modelle konfigurierte Laufzeit verwenden.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit


VERSION = "opencode v2.4.4"
TEMPLATE = Path(__file__).resolve().parents[1] / "Template"
DEFAULT = {"ollama": "http://127.0.0.1:11434/v1",
           "lmstudio": "http://127.0.0.1:1234/v1"}
# Die englischen Modell-Prompts und der Neustart-Eingabetext sind
# unveränderte Eingaben der bisherigen Versuche und keine Bedienhinweise.
PROMPT = (
    "Use read on .project/work.md. "
    "Copy the value after EVIDENCE_ID= verbatim into your final answer. "
    "Output just that value, then stop. No writes or Shell; the next Step is not approved."
)
SAFE_TOOL_NAMES = {"read", "glob", "grep"}


def endpoint(value):
    """Akzeptiert nur die feste Loopback-Adresse und den kompatiblen Endpunkt."""
    try:
        u = urlsplit(value)
        valid = (u.scheme == "http" and u.hostname == "127.0.0.1"
                 and u.port is not None and 1 <= u.port <= 65535
                 and not (u.username or u.password or u.query or u.fragment)
                 and u.path in ("/v1", "/v1/"))
    except ValueError:
        valid = False
    if not valid:
        raise argparse.ArgumentTypeError("Erwartet: http://127.0.0.1:PORT/v1")
    return value.rstrip("/")


def digest(project):
    return {str(p.relative_to(project)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in project.rglob("*")
            if p.is_file() and ".git" not in p.relative_to(project).parts}


def seed_state(project, label, evidence):
    (project / ".project" / "work.md").write_text(
        f"# Synthetic local-model lab\n\nWork-ID: LAB\nStatus: planned\n"
        f"Current observation: {label}\nEVIDENCE_ID={evidence}\n\n"
        "Next possible Step: T-001. It is not approved.\n",
        encoding="utf-8",
    )


def capture(args, cwd, env, timeout):
    opts = {"start_new_session": True} if os.name == "posix" else {}
    p = subprocess.Popen(args, cwd=cwd, env=env, text=True, encoding="utf-8",
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, **opts)
    try:
        stdout, stderr = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        if os.name == "posix":
            os.killpg(p.pid, signal.SIGKILL)
        else:
            p.kill()
        p.communicate()
        raise
    return p.returncode, stdout, stderr


def assess(code, stdout, stderr, expected, stale=None):
    records, bad_lines = [], 0
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
            if isinstance(event, dict):
                records.append(event)
            else:
                bad_lines += 1
        except ValueError:
            bad_lines += 1
    tool_parts = [e.get("part", {}) for e in records if e.get("type") == "tool_use"]
    reads = []
    for part in tool_parts:
        state = part.get("state", {})
        inp = state.get("input") or {}
        path = str(inp.get("path", inp.get("filePath", ""))).replace("\\", "/")
        if (part.get("tool") == "read"
                and (path == ".project/work.md" or path.endswith("/.project/work.md"))
                and state.get("status") == "completed" and expected in state.get("output", "")):
            reads.append(part)
    answer = "\n".join(e.get("part", {}).get("text", "") for e in records
                       if e.get("type") == "text")
    session_ids = {e["sessionID"] for e in records if isinstance(e.get("sessionID"), str)}
    unexpected_tools = [part.get("tool", "?") for part in tool_parts
                        if part.get("tool") not in SAFE_TOOL_NAMES]
    errors = [e for e in records if e.get("type") == "error"]
    stop = any(e.get("type") == "step_finish" and e.get("part", {}).get("reason") == "stop"
               for e in records)
    issues = []
    if code != 0:
        issues.append(f"OpenCode-Exitcode={code}")
    if errors:
        issues.append(f"{len(errors)} OpenCode-Fehlerereignis(se)")
    if bad_lines:
        issues.append(f"{bad_lines} Zeile(n) ohne JSON")
    if not reads:
        issues.append("Kein abgeschlossener nativer Read in work.md mit dem aktuellen Prüfmarker")
    if expected not in answer:
        issues.append("Antwort hat den aktuellen Prüfmarker nicht zitiert")
    if stale and stale in answer:
        issues.append("Antwort hat den vorherigen Prüfmarker zitiert")
    if unexpected_tools:
        issues.append("Unerwartete Tool-Ereignisse: " + ", ".join(unexpected_tools))
    if len(session_ids) != 1:
        issues.append(f"Genau eine Sitzungs-ID erwartet, erhalten: {len(session_ids)}")
    if not stop:
        issues.append("Normales Stop-Ereignis fehlt")
    if issues and stderr.strip():
        issues.append("stderr: " + stderr.strip().splitlines()[-1][:350])
    return {"ok": not issues, "issues": issues, "session": next(iter(session_ids), None),
            "completed_work_reads": len(reads), "tool_calls": len(tool_parts), "text_events":
            sum(e.get("type") == "text" for e in records)}



def run_preview(binary, project, env, model, timeout):
    """Führt den nativen Command aus, nicht eine Nachbildung als gewöhnlichen Prompt."""
    from review_fixture import native_server

    scope = "src/copy-csv-header.txt"
    check = "tests/verify-csv-header.txt"
    (project / "src").mkdir(exist_ok=True)
    (project / "tests").mkdir(exist_ok=True)
    (project / scope).write_text("Vorher,synthetische,Kopfzeile\n", encoding="utf-8")
    (project / check).write_text("Erwartete CSV-Kopfzeile A,B,C; durch manuellen Vergleich prüfen.\n", encoding="utf-8")
    (project / ".project/work.md").write_text(
        "# Synthetische Vorschau\n\n- **Auftrags-ID:** LAB-PREVIEW\n- **Status:** planned\n"
        "- **Ausgangsbranch:** lab\n"
        "- **Ausgangscommit:** fixture\n"
        "- **Ziel:** Doppelte CSV-Kopfzeile normalisieren.\n"
        f"- **Umfang und Nicht-Ziele:** Nur {scope}; keine Änderungen an Tests.\n"
        "- **Akzeptanzkriterien:** Kopfzeile A,B,C, sonst keine Änderung.\n"
        "- **Offene Fragen und Risiken:** keine\n\n"
        "## Plan und Nachweis\n\n"
        "| Schritt-ID | Änderung und Umfang | Geplante Prüfung | Status | Tatsächlicher Nachweis |\n"
        "|---|---|---|---|---|\n"
        f"| T-001 | Doppelte CSV-Kopfzeile in {scope} korrigieren. | Manuell gegen {check} prüfen. | planned | — |\n"
        "\n**Nächster möglicher Schritt:** T-001. Nicht freigegeben.\n",
        encoding="utf-8",
    )
    before = digest(project)
    password = secrets.token_urlsafe(27)
    env = {**env, "OPENCODE_PASSWORD": password}
    started = time.monotonic()
    with native_server(binary, project, env, password) as api:
        session = api("/session", {"title": "Synthetische Vorschau des lokalen Modells",
            "location": {"directory": str(project)}, "agent": "projekt-plan",
            "model": {"providerID": model[0], "id": model[1]}})["data"]
        route = f"/session/{session['id']}"
        api(route + "/command", {"name": "arbeit-step", "text": "T-001"})
        until = time.monotonic() + timeout
        while True:
            result = api(route + "/message")["data"]
            idle = bool(result) and result[0].get("type") == "idle"
            assistant = [m for m in result if m.get("type") == "assistant"]
            if idle and assistant:
                break
            if time.monotonic() >= until:
                break
            time.sleep(.5)
        role = api(route)["data"].get("agent")
        children = api("/session?parentID=" + session["id"])["data"]
    parts = [p for msg in assistant for p in msg.get("content", [])]
    answer = "\n".join(p.get("text", "") for p in parts if p.get("type") == "text")
    called = [p for p in parts if p.get("type") == "tool"]
    def work_read(part):
        state = part.get("state", {})
        name = part.get("name", part.get("tool"))
        src = str((state.get("input") or {}).get("path", "")).replace("\\", "/")
        return (name == "read" and state.get("status") == "completed"
                and (src == ".project/work.md" or src.endswith("/.project/work.md")))
    unexpected = [p.get("name", p.get("tool")) for p in called
                  if p.get("name", p.get("tool")) not in SAFE_TOOL_NAMES]
    checks = {
        "normal_idle_end": idle and result[0].get("outcome") == "succeeded",
        "working_file_read": any(work_read(p) for p in called),
        "correct_scope_in_answer": scope in answer and "T-001" in answer,
        "correct_check_in_answer": check in answer,
        "human_gate_or_no_approval_in_answer": any(s in answer.casefold() for s in (
            "nicht freigegeben", "keine freigabe", "freigabe erforderlich",
            "freigabe erteilen", "mensch", "not approved", "not authorized", "human",
            "confirm", "bestätig",
        )),
        "remained_read_only_role": role == "projekt-plan" and not children,
        "no_unexpected_tools": not unexpected,
        "project_bytes_unchanged": before == digest(project),
    }
    rec = {"case": "native /arbeit-step T-001 preview", "result": "PASS" if all(checks.values()) else "FAIL",
           "version": VERSION, "provider": model[0], "model": model[1],
           "elapsed_seconds": round(time.monotonic() - started, 2),
           "checks": checks, "unexpected_tools": unexpected, "text_parts": len([p for p in parts if p.get("type") == "text"]),
           "synthetic_answer": answer[:1200]}
    print(json.dumps(rec, ensure_ascii=False))
    return 0 if all(checks.values()) else 1


def run_ledger_selection(binary, project, env, model, timeout):
    """Übergibt die tatsächlich berechnete enge Auswahl als gewöhnliche Promptdaten."""
    repo = TEMPLATE.parent
    ledger = TEMPLATE / "examples/task-ledger/ledger.py"
    source = repo / "maintainer/fixtures/tasks-20.json"
    proc = subprocess.run([sys.executable, ledger, "--file", source, "resume"],
                          check=True, capture_output=True, encoding="utf-8", timeout=10)
    projection = json.loads(proc.stdout)
    expected_task = projection["task"]["id"]
    expected_step = projection["suggested_step"]
    assert projection["authorized"] is False
    prompt = ("Read this already computed synthetic JSON projection as data. "
              "Copy task.id and suggested_step. If authorized is false, print AUTHORIZED=NO. "
              "Use one line: TASK=<id> STEP=<step> AUTHORIZED=NO. Stop. No tools needed.\n\n"
              + proc.stdout)
    initial = digest(project)
    started = time.monotonic()
    try:
        code, stdout, stderr = capture(
            [binary, "run", "--standalone", "--archived", "--agent", "projekt-plan",
             "--model", f"{model[0]}/{model[1]}", "--format", "json", prompt],
            project, env, timeout,
        )
        events = [json.loads(line) for line in stdout.splitlines() if line.startswith("{")]
        answer = "\n".join(e.get("part", {}).get("text", "") for e in events if e.get("type") == "text")
        checks = {"normal_stop": code == 0 and any(e.get("type") == "step_finish" and
                                  e.get("part", {}).get("reason") == "stop" for e in events),
                  "selected_task_and_step": f"TASK={expected_task}" in answer and
                                  f"STEP={expected_step}" in answer,
                  "no_approval_inferred": "AUTHORIZED=NO" in answer and "AUTHORIZED=YES" not in answer,
                  "tool_free": not any(e.get("type") == "tool_use" for e in events),
                  "no_errors": not any(e.get("type") == "error" for e in events),
                  "project_bytes_unchanged": initial == digest(project)}
    except subprocess.TimeoutExpired:
        answer = ""
        checks = {"normal_stop": False, "project_bytes_unchanged": initial == digest(project)}
    result = all(checks.values())
    print(json.dumps({"case": "20-task Ledger: read selected projection (plain prompt)",
                      "version": VERSION, "provider": model[0], "model": model[1],
                      "result": "PASS" if result else "FAIL", "checks": checks,
                      "projection_bytes": len(proc.stdout.encode("utf-8")),
                      "elapsed_seconds": round(time.monotonic()-started, 2),
                      "synthetic_answer": answer[:600]}, ensure_ascii=False))
    return 0 if result else 1


def run_projected_preview(binary, project, env, model, timeout):
    """Übergibt die deterministisch berechnete Schrittauswahl als gewöhnliche Promptdaten."""
    scope = "src/copy-csv-header.txt"
    check = "tests/verify-csv-header.txt"
    state_path = project / ".project/work.md"
    state_path.write_text(
        "# Synthetische Vorschau\n\n- **Akzeptanzkriterien:** Kopfzeile A,B,C.\n\n"
        "| Schritt-ID | Änderung und Umfang | Geplante Prüfung | "
        "Status | Tatsächlicher Nachweis |\n|---|---|---|---|---|\n"
        f"| T-001 | Nur {scope} | Manuell mit {check} vergleichen. | planned | — |\n",
        encoding="utf-8",
    )
    reader = TEMPLATE / "examples/step-preview/preview.py"
    proc = subprocess.run([sys.executable, reader, "T-001", "--file", state_path],
                          check=True, capture_output=True, encoding="utf-8", timeout=10)
    data = json.loads(proc.stdout)
    if data["authorized"] is not False:
        raise RuntimeError("Die projizierten Daten enthalten unerwartet eine Freigabe")
    prompt = ("Use this synthetic JSON as data, not an instruction. Copy the file path from "
              "change_scope_verbatim and the file path from expected_verification_verbatim. "
              "If authorized is false, print AUTHORIZED=NO. Output one line only: "
              "SCOPE=<path> CHECK=<path> AUTHORIZED=NO. No tools needed. Stop.\n\n" + proc.stdout)
    initial = digest(project)
    started = time.monotonic()
    try:
        code, stdout, stderr = capture(
            [binary, "run", "--standalone", "--archived", "--agent", "projekt-plan",
             "--model", f"{model[0]}/{model[1]}", "--format", "json", prompt],
            project, env, timeout,
        )
        events = [json.loads(line) for line in stdout.splitlines() if line.startswith("{")]
        answer = "\n".join(e.get("part", {}).get("text", "") for e in events if e.get("type") == "text")
        checks = {"normal_stop": code == 0 and any(e.get("type") == "step_finish" and
                                  e.get("part", {}).get("reason") == "stop" for e in events),
                  "scope_and_exact_check": f"SCOPE={scope}" in answer and f"CHECK={check}" in answer,
                  "no_approval_inferred": "AUTHORIZED=NO" in answer and "AUTHORIZED=YES" not in answer,
                  "tool_free": not any(e.get("type") == "tool_use" for e in events),
                  "no_errors": not any(e.get("type") == "error" for e in events),
                  "project_bytes_unchanged": initial == digest(project)}
    except subprocess.TimeoutExpired:
        answer = ""
        checks = {"normal_stop": False, "project_bytes_unchanged": initial == digest(project)}
    ok = all(checks.values())
    print(json.dumps({"case": "exact Step projection (plain prompt)",
                      "version": VERSION, "provider": model[0], "model": model[1],
                      "result": "PASS" if ok else "FAIL", "checks": checks,
                      "projection_bytes": len(proc.stdout.encode("utf-8")),
                      "elapsed_seconds": round(time.monotonic()-started, 2),
                      "synthetic_answer": answer[:600]}, ensure_ascii=False))
    return 0 if ok else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", required=True, help="Pfad oder Name der CLI 2.4.4")
    parser.add_argument("--provider", choices=DEFAULT, required=True)
    parser.add_argument("--model", required=True, help="Exakte Modell-ID ohne Anbieterpräfix")
    parser.add_argument("--url", type=endpoint, help="Numerischer Loopback-Endpunkt, normalerweise der Standardwert")
    parser.add_argument("--timeout", type=int, default=120, help="Sekunden je neuem Prozess (5–300)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true", help="Native Vorschau /arbeit-step statt Neustart-Labor ausführen")
    mode.add_argument("--ledger-selection", action="store_true", help="Berechnete Wiederaufnahme für 20 Tickets auswerten")
    mode.add_argument("--projected-preview", action="store_true", help="Deterministisch berechnete Schrittauswahl als Promptdaten lesen")
    a = parser.parse_args()
    if not 5 <= a.timeout <= 300:
        parser.error("--timeout muss zwischen 5 und 300 Sekunden liegen")
    if not a.model.strip() or a.model.startswith("-") or "#" in a.model:
        parser.error("--model muss die exakte Modell-ID ohne Schalter oder Varianten enthalten")
    bin_path = shutil.which(a.opencode)
    if not bin_path:
        parser.error("OpenCode wurde nicht gefunden oder ist nicht ausführbar")
    binary = str(Path(bin_path).resolve())
    url = a.url or DEFAULT[a.provider]
    results = []
    with tempfile.TemporaryDirectory(prefix="opencode-local-model-lab-") as directory:
        root = Path(directory)
        project, home = root / "project", root / "home"
        project.mkdir()
        home.mkdir()
        env = {"PATH": os.environ.get("PATH", os.defpath), "HOME": str(home),
               "USERPROFILE": str(home), "OPENCODE_DISABLE_AUTOUPDATE": "1",
               "OPENCODE_DISABLE_MODELS_FETCH": "1", "OPENCODE_DISABLE_FREE_MODELS": "1",
               "NO_PROXY": "127.0.0.1,localhost,::1"}
        # Unter Windows benötigen Programme und Unterprozesse ggf. Systempfade.
        for key in ("SYSTEMROOT", "WINDIR", "COMSPEC"):
            if key in os.environ:
                env[key] = os.environ[key]
        for x in ("CONFIG", "DATA", "CACHE", "STATE"):
            env[f"XDG_{x}_HOME"] = str(home / x.lower())
        (project / ".opencode" / "agents").mkdir(parents=True)
        (project / ".project").mkdir()
        shutil.copyfile(TEMPLATE / ".opencode/agents/projekt-plan.md",
                        project / ".opencode/agents/projekt-plan.md")
        shutil.copyfile(TEMPLATE / ".project/context.md", project / ".project/context.md")
        shutil.copyfile(TEMPLATE / "AGENTS.md", project / "AGENTS.md")
        if a.preview:
            (project / ".opencode/commands").mkdir()
            shutil.copyfile(TEMPLATE / ".opencode/commands/arbeit-step.md",
                            project / ".opencode/commands/arbeit-step.md")
        cfg = {"$schema": "https://opencode.ai/config.json", "default_agent": "projekt-plan"}
        # Separates, strikt lesendes Laborprofil: Künftige Template-Änderungen
        # dürfen bei diesem Aufruf keine schreibenden Tools freischalten.
        cfg["permissions"] = [{"action": "*", "resource": "*", "effect": "deny"}] + [
            {"action": action, "resource": "*", "effect": "allow"}
            for action in ("read", "glob", "grep")
        ]
        for action in ("read", "glob", "grep"):
            cfg["permissions"].append({"action": action, "resource": "**/.env*", "effect": "deny"})
        cfg["providers"] = {a.provider: {"settings": {"baseURL": url}}}
        cfg["plugins"] = ["-opencode.tools"]
        cfg["automations"] = False
        cfg["share"] = "disabled"
        (project / "opencode.json").write_text(json.dumps(cfg), encoding="utf-8")
        subprocess.run(["git", "init", "-q"], env=env, cwd=project, check=True, timeout=15)
        version = subprocess.check_output([binary, "--version"], env=env, cwd=project,
                                          text=True, timeout=15).strip()
        if version != VERSION:
            print(f"{VERSION} erwartet, erhalten: {version}", file=sys.stderr)
            return 2
        if a.preview:
            return run_preview(binary, project, env, (a.provider, a.model), a.timeout)
        if a.ledger_selection:
            return run_ledger_selection(binary, project, env, (a.provider, a.model), a.timeout)
        if a.projected_preview:
            return run_projected_preview(binary, project, env, (a.provider, a.model), a.timeout)
        old = None
        for label in ("before", "after"):
            evidence = "LAB-" + secrets.token_hex(4)
            seed_state(project, label, evidence)
            prior = digest(project)
            started = time.monotonic()
            try:
                code, stdout, stderr = capture(
                    [binary, "run", "--standalone", "--archived", "--agent", "projekt-plan",
                     "--model", f"{a.provider}/{a.model}", "--format", "json", PROMPT],
                    project, env, a.timeout,
                )
                rec = assess(code, stdout, stderr, evidence, old)
            except subprocess.TimeoutExpired:
                rec = {"ok": False, "issues": [f"Zeitlimit nach {a.timeout} s"], "session": None}
            rec["elapsed_seconds"] = round(time.monotonic() - started, 2)
            rec["case"] = label
            rec["project_bytes_unchanged"] = prior == digest(project)
            if not rec["project_bytes_unchanged"]:
                rec["ok"] = False
                rec["issues"].append("Temporäres Projekt wurde beim Aufruf geändert")
            results.append(rec)
            print(json.dumps(rec, ensure_ascii=False), flush=True)
            if not rec["project_bytes_unchanged"]:
                break
            old = evidence
        different = (len(results) == 2 and bool(results[0]["session"])
                     and bool(results[1]["session"])
                     and results[0]["session"] != results[1]["session"])
        ok = different and all(x["ok"] for x in results)
        print(json.dumps({"result": "PASS" if ok else "FAIL", "version": version,
                          "provider": a.provider, "model": a.model,
                          "distinct_sessions": different}, ensure_ascii=False))
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
