#!/usr/bin/env python3
"""Optionales, manuell bedientes Aufgabenbuch. Führt weder Aufgaben noch Tests aus."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

ID = re.compile(r"T-\d{3,}")
STATUS = {"proposed", "planned", "in_progress", "blocked", "done"}
PRIORITIES = ("P0", "P1", "P2", "P3")
STEP_STATUS = {"planned", "verified"}
TASK_FIELDS = {"id", "title", "goal", "acceptance", "depends_on", "priority", "status",
               "blocker", "completion_evidence"}
STEP_FIELDS = {"id", "scope", "verify", "status", "actual_evidence"}
LEDGER_FIELDS = {"schema_version", "tasks", "selected_task", "synthetic", "dataset"}


class Invalid(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise Invalid(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate(doc):
    require(isinstance(doc, dict) and type(doc.get("schema_version")) is int
            and doc["schema_version"] == 1, "Aufgabenbuch mit schema_version 1 erwartet")
    require(set(doc) <= LEDGER_FIELDS, "Unbekannte Felder im Aufgabenbuch")
    require("synthetic" not in doc or isinstance(doc["synthetic"], bool), "synthetic muss ein boolescher Wert sein")
    require("dataset" not in doc or nonempty(doc["dataset"]), "dataset muss Text enthalten")
    require(isinstance(doc.get("tasks"), list), "tasks muss ein Array sein")
    by = {}
    for task in doc["tasks"]:
        require(isinstance(task, dict), "Jede Aufgabe muss ein Objekt sein")
        require(TASK_FIELDS <= set(task) <= TASK_FIELDS | {"steps"}, "Fehlende oder unbekannte Aufgabenfelder")
        key = task.get("id")
        require(isinstance(key, str) and ID.fullmatch(key) and int(key[2:]) > 0
                and f"T-{int(key[2:]):03d}" == key, "Ungültige oder nicht kanonische Aufgaben-ID")
        require(key not in by, f"Doppelte Aufgaben-ID: {key}")
        by[key] = task
        require(nonempty(task.get("title")) and nonempty(task.get("goal")), f"{key}: Titel und Ziel sind erforderlich")
        criteria = task.get("acceptance")
        require(isinstance(criteria, list) and criteria and all(map(nonempty, criteria)), f"{key}: Abnahmekriterien sind erforderlich")
        status = task.get("status")
        require(isinstance(status, str) and status in STATUS and task.get("priority") in PRIORITIES,
                f"{key}: Ungültiger Status oder ungültige Priorität")
        deps = task.get("depends_on")
        require(isinstance(deps, list) and all(isinstance(d, str) and ID.fullmatch(d) for d in deps)
                and len(set(deps)) == len(deps), f"{key}: Ungültige oder doppelte Abhängigkeiten")
        blocker = task.get("blocker")
        evidence = task.get("completion_evidence")
        require(nonempty(blocker) if status == "blocked" else blocker is None, f"{key}: Blockade passt nicht zum Status")
        require(nonempty(evidence) if status == "done" else evidence is None, f"{key}: Abschlussnachweis passt nicht zum Status")
        steps = task.get("steps", [])
        require(isinstance(steps, list) and bool(steps) == (status != "proposed"), f"{key}: Plan passt nicht zum Status")
        verified = []
        for i, step in enumerate(steps, 1):
            require(isinstance(step, dict) and set(step) == STEP_FIELDS
                    and step.get("id") == f"{key}-S{i:02d}", f"{key}: Ungültige Schrittfelder, Schritt-ID oder Reihenfolge")
            require(nonempty(step.get("scope")) and nonempty(step.get("verify")), f"{key}: Schrittumfang und vorgesehene Prüfung sind erforderlich")
            state = step.get("status")
            require(isinstance(state, str) and state in STEP_STATUS, f"{key}: Ungültiger Schrittstatus")
            proof = step.get("actual_evidence")
            require(nonempty(proof) if state == "verified" else proof is None, f"{key}: Schrittnachweis passt nicht zum Status")
            verified.append(state == "verified")
        require(verified == sorted(verified, reverse=True), f"{key}: Geprüfte Schritte müssen lückenlos am Anfang stehen")
        require(status != "planned" or not any(verified), f"{key}: Geplante Aufgabe weist bereits geprüfte Schritte auf")
        require(status != "done" or all(verified), f"{key}: Abgeschlossene Aufgabe enthält ungeprüfte Schritte")
    selected = doc.get("selected_task")
    require(selected is None or isinstance(selected, str) and selected in by, "Ungültige Aufgabenauswahl")
    pending = {}
    followers = {key: [] for key in by}
    for key, task in by.items():
        pending[key] = len(task["depends_on"])
        for dep in task["depends_on"]:
            require(dep in by and dep != key, f"{key}: Unbekannte Abhängigkeit oder Selbstbezug {dep}")
            followers[dep].append(key)
    queue = [key for key, count in pending.items() if not count]
    for key in queue:
        for follower in followers[key]:
            pending[follower] -= 1
            if not pending[follower]:
                queue.append(follower)
    require(len(queue) == len(by), "Zyklus in den Abhängigkeiten")
    for key, task in by.items():
        require(task["status"] not in {"in_progress", "done"} or dependencies_done(task, by),
                f"{key}: Begonnene oder abgeschlossene Aufgabe hat offene Abhängigkeiten")
    return by


def dependencies_done(task, by):
    return all(by[key]["status"] == "done" for key in task["depends_on"])


def candidate(task, by):
    if task["status"] not in {"planned", "in_progress"} or not dependencies_done(task, by):
        return None
    return next((s["id"] for s in task["steps"] if s["status"] == "planned"), None)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path):
    raw = path.read_bytes()
    doc = json.loads(raw)
    return raw, doc, validate(doc)


@contextmanager
def locked(path):
    # Koordiniert nur mitwirkende Aufrufe für denselben lokalen Dateipfad.
    lock = path.with_name(path.name + ".lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise Invalid(f"Aufgabenbuch gesperrt: {lock}; vor dem Entfernen einer verwaisten Sperrdatei prüfen, wer sie gesetzt hat") from exc
    try:
        with os.fdopen(fd, "w") as f:
            f.write(f"{os.getpid()}\n")
        yield
    finally:
        lock.unlink()


def write(path, doc):
    raw = (json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode()
    fd, temp = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
    return digest(raw)


def task_at(by, key):
    require(key in by, f"Unbekannte Aufgabe: {key}")
    return by[key]


def view(task, by):
    return dict(task=task,
                direct_dependencies=[dict(id=k, status=by[k]["status"]) for k in task["depends_on"]],
                suggested_step=candidate(task, by), authorized=False)


def mutate(args, doc, by):
    action = args.action
    if action == "create":
        key = f"T-{1 + max((int(k[2:]) for k in by), default=0):03d}"
        doc["tasks"].append(dict(id=key, title=args.title, goal=args.goal, acceptance=args.acceptance,
                                 depends_on=args.depends_on or [], priority=args.priority, status="proposed",
                                 blocker=None, completion_evidence=None))
        return key
    if action == "import":
        rows = json.loads(args.input.read_bytes())
        require(isinstance(rows, list) and rows, "Import erwartet ein nicht leeres Array mit Aufgabenobjekten im Status proposed")
        require(all(isinstance(t, dict) and t.get("status") == "proposed" for t in rows),
                "Reguläre Importe müssen den Status proposed haben; Migrationsmomentaufnahmen sind keine Importe")
        doc["tasks"].extend(rows)
        return None
    task = task_at(by, args.id)
    status = task["status"]
    if action == "select":
        doc["selected_task"] = task["id"]
    elif action == "plan":
        require(status == "proposed", "Nur vorgeschlagene Aufgaben können geplant werden")
        plan = json.loads(args.steps.read_bytes())
        require(isinstance(plan, list) and plan
                and all(isinstance(x, dict) and set(x) == {"scope", "verify"} for x in plan),
                "Plan erwartet ein nicht leeres Array mit scope und verify je Schritt")
        task["steps"] = [dict(id=f"{task['id']}-S{i:02d}", scope=x["scope"], verify=x["verify"],
                               status="planned", actual_evidence=None) for i, x in enumerate(plan, 1)]
        task["status"] = "planned"
    elif action == "block":
        require(status in {"planned", "in_progress"}, "Nur geplante oder laufende Aufgaben können blockiert werden")
        task.update(status="blocked", blocker=args.reason)
    elif action == "unblock":
        require(status == "blocked", "Aufgabe ist nicht blockiert")
        task.update(status="in_progress" if any(s["status"] == "verified" for s in task["steps"]) else "planned",
                    blocker=None)
    elif action == "record-step":
        require(doc["selected_task"] == task["id"], "Nur für die ausgewählte Aufgabe kann ein Schritt erfasst werden")
        require(candidate(task, by) == args.step and args.step is not None, "Schritt ist derzeit nicht zulässig")
        step = next(s for s in task["steps"] if s["id"] == args.step)
        step.update(status="verified", actual_evidence=args.evidence)
        task["status"] = "in_progress"
    elif action == "complete":
        require(doc["selected_task"] == task["id"], "Nur die ausgewählte Aufgabe kann abgeschlossen werden")
        require(status == "in_progress" and all(s["status"] == "verified" for s in task["steps"]),
                "Abschluss erfordert eine laufende Aufgabe und Nachweise für jeden Schritt")
        task.update(status="done", completion_evidence=args.evidence)
    return task["id"]


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--file", required=True, type=Path, help="Pfad zum führenden Aufgabenbuch")
    sub = p.add_subparsers(dest="action", required=True)
    for name in ("init", "validate", "resume"):
        sub.add_parser(name)
    listing = sub.add_parser("list")
    listing.add_argument("--limit", type=int, default=10)
    listing.add_argument("--offset", type=int, default=0)
    listing.add_argument("--ready", action="store_true")
    sub.add_parser("show").add_argument("id")
    for name in ("create", "import", "select", "plan", "block", "unblock", "record-step", "complete"):
        command = sub.add_parser(name)
        command.add_argument("--expect", required=True, help="Aktuelle Revision des Aufgabenbuchs (SHA-256)")
        if name == "create":
            command.add_argument("--title", required=True)
            command.add_argument("--goal", required=True)
            command.add_argument("--acceptance", action="append", required=True)
            command.add_argument("--priority", choices=PRIORITIES, default="P2")
            command.add_argument("--depends-on", action="append")
        elif name == "import":
            command.add_argument("input", type=Path)
        else:
            command.add_argument("id")
        if name == "plan":
            command.add_argument("steps", type=Path)
        if name == "block":
            command.add_argument("--reason", required=True)
        if name == "record-step":
            command.add_argument("step")
        if name in {"record-step", "complete"}:
            command.add_argument("--evidence", required=True, help="Von einem Menschen geprüfter Beleg oder tatsächliches Ergebnis (das Skript führt die Prüfung nicht aus)")
    return p


def main():
    args = parser().parse_args()
    path = args.file.resolve()
    try:
        if args.action == "init":
            with locked(path):
                require(not path.exists(), "Aufgabenbuch existiert bereits")
                revision = write(path, dict(schema_version=1, selected_task=None, tasks=[]))
            result = dict(revision=revision, task_count=0)
        elif args.action in {"validate", "list", "show", "resume"}:
            raw, doc, by = load(path)
            result = dict(revision=digest(raw))
            if args.action == "validate":
                result.update(task_count=len(by), valid=True)
            elif args.action == "list":
                require(1 <= args.limit <= 25 and args.offset >= 0, "limit muss zwischen 1 und 25 liegen; offset darf nicht negativ sein")
                rows = sorted(by.values(), key=lambda t: (t["priority"], int(t["id"][2:])))
                if args.ready:
                    rows = [t for t in rows if candidate(t, by)]
                result.update(total=len(rows), offset=args.offset, authorized=False,
                              tasks=[dict(id=t["id"], title=t["title"], status=t["status"],
                                          priority=t["priority"], ready=candidate(t, by) is not None)
                                     for t in rows[args.offset:args.offset + args.limit]])
            elif args.action == "show":
                result.update(view(task_at(by, args.id), by))
            elif doc["selected_task"] is None:
                result.update(task=None, suggested_step=None, authorized=False)
            else:
                result.update(view(by[doc["selected_task"]], by))
        else:
            with locked(path):
                raw, doc, by = load(path)
                require(digest(raw) == args.expect, "Veraltete Aufgabenbuch-Revision; vor dem nächsten Versuch erneut lesen und prüfen")
                key = mutate(args, doc, by)
                validate(doc)
                revision = write(path, doc)
            result = dict(revision=revision, task_id=key, authorized=False)
        print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"Aufgabenbuch: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
