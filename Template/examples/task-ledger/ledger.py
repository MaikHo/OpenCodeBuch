#!/usr/bin/env python3
"""Manually operated, opt-in task ledger. It never runs a task or a test."""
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
            and doc["schema_version"] == 1, "expected ledger schema_version 1")
    require(set(doc) <= LEDGER_FIELDS, "unknown ledger fields")
    require("synthetic" not in doc or isinstance(doc["synthetic"], bool), "synthetic flag must be boolean")
    require("dataset" not in doc or nonempty(doc["dataset"]), "dataset must be text")
    require(isinstance(doc.get("tasks"), list), "tasks must be an array")
    by = {}
    for task in doc["tasks"]:
        require(isinstance(task, dict), "task must be an object")
        require(TASK_FIELDS <= set(task) <= TASK_FIELDS | {"steps"}, "missing or unknown task fields")
        key = task.get("id")
        require(isinstance(key, str) and ID.fullmatch(key) and int(key[2:]) > 0
                and f"T-{int(key[2:]):03d}" == key, "invalid or non-canonical task ID")
        require(key not in by, f"duplicate task ID: {key}")
        by[key] = task
        require(nonempty(task.get("title")) and nonempty(task.get("goal")), f"{key}: title and goal required")
        criteria = task.get("acceptance")
        require(isinstance(criteria, list) and criteria and all(map(nonempty, criteria)), f"{key}: acceptance required")
        status = task.get("status")
        require(isinstance(status, str) and status in STATUS and task.get("priority") in PRIORITIES,
                f"{key}: invalid status or priority")
        deps = task.get("depends_on")
        require(isinstance(deps, list) and all(isinstance(d, str) and ID.fullmatch(d) for d in deps)
                and len(set(deps)) == len(deps), f"{key}: invalid/duplicate dependencies")
        blocker = task.get("blocker")
        evidence = task.get("completion_evidence")
        require(nonempty(blocker) if status == "blocked" else blocker is None, f"{key}: inconsistent blocker")
        require(nonempty(evidence) if status == "done" else evidence is None, f"{key}: inconsistent completion evidence")
        steps = task.get("steps", [])
        require(isinstance(steps, list) and bool(steps) == (status != "proposed"), f"{key}: inconsistent plan")
        verified = []
        for i, step in enumerate(steps, 1):
            require(isinstance(step, dict) and set(step) == STEP_FIELDS
                    and step.get("id") == f"{key}-S{i:02d}", f"{key}: invalid step fields/ID/order")
            require(nonempty(step.get("scope")) and nonempty(step.get("verify")), f"{key}: step scope/verification required")
            state = step.get("status")
            require(isinstance(state, str) and state in STEP_STATUS, f"{key}: invalid step status")
            proof = step.get("actual_evidence")
            require(nonempty(proof) if state == "verified" else proof is None, f"{key}: inconsistent step evidence")
            verified.append(state == "verified")
        require(verified == sorted(verified, reverse=True), f"{key}: verified steps must be a prefix")
        require(status != "planned" or not any(verified), f"{key}: planned task already has verified steps")
        require(status != "done" or all(verified), f"{key}: done task has unverified steps")
    selected = doc.get("selected_task")
    require(selected is None or isinstance(selected, str) and selected in by, "invalid selected task")
    pending = {}
    followers = {key: [] for key in by}
    for key, task in by.items():
        pending[key] = len(task["depends_on"])
        for dep in task["depends_on"]:
            require(dep in by and dep != key, f"{key}: unknown/self dependency {dep}")
            followers[dep].append(key)
    queue = [key for key, count in pending.items() if not count]
    for key in queue:
        for follower in followers[key]:
            pending[follower] -= 1
            if not pending[follower]:
                queue.append(follower)
    require(len(queue) == len(by), "dependency cycle")
    for key, task in by.items():
        require(task["status"] not in {"in_progress", "done"} or dependencies_done(task, by),
                f"{key}: started/completed with unfinished dependencies")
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
    # Serializes only cooperating invocations on the same local filesystem path.
    lock = path.with_name(path.name + ".lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise Invalid(f"ledger locked: {lock}; inspect the owner before removing any stale lock") from exc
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
    require(key in by, f"unknown task: {key}")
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
        require(isinstance(rows, list) and rows, "import expects a nonempty array of proposed task objects")
        require(all(isinstance(t, dict) and t.get("status") == "proposed" for t in rows),
                "ordinary imports must be proposed; migration snapshots are not imports")
        doc["tasks"].extend(rows)
        return None
    task = task_at(by, args.id)
    status = task["status"]
    if action == "select":
        doc["selected_task"] = task["id"]
    elif action == "plan":
        require(status == "proposed", "only proposed tasks may be planned")
        plan = json.loads(args.steps.read_bytes())
        require(isinstance(plan, list) and plan
                and all(isinstance(x, dict) and set(x) == {"scope", "verify"} for x in plan),
                "plan expects a nonempty array with scope and verify per step")
        task["steps"] = [dict(id=f"{task['id']}-S{i:02d}", scope=x["scope"], verify=x["verify"],
                               status="planned", actual_evidence=None) for i, x in enumerate(plan, 1)]
        task["status"] = "planned"
    elif action == "block":
        require(status in {"planned", "in_progress"}, "only planned/in-progress tasks may be blocked")
        task.update(status="blocked", blocker=args.reason)
    elif action == "unblock":
        require(status == "blocked", "task is not blocked")
        task.update(status="in_progress" if any(s["status"] == "verified" for s in task["steps"]) else "planned",
                    blocker=None)
    elif action == "record-step":
        require(doc["selected_task"] == task["id"], "only the selected task can record a step")
        require(candidate(task, by) == args.step and args.step is not None, "step is not the current eligible candidate")
        step = next(s for s in task["steps"] if s["id"] == args.step)
        step.update(status="verified", actual_evidence=args.evidence)
        task["status"] = "in_progress"
    elif action == "complete":
        require(doc["selected_task"] == task["id"], "only the selected task can be completed")
        require(status == "in_progress" and all(s["status"] == "verified" for s in task["steps"]),
                "completion needs an in-progress task and evidence for each step")
        task.update(status="done", completion_evidence=args.evidence)
    return task["id"]


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--file", required=True, type=Path, help="path to the authoritative ledger")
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
        command.add_argument("--expect", required=True, help="current ledger revision (SHA-256)")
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
            command.add_argument("--evidence", required=True, help="human-checked artifact or actual result (not executed by the helper)")
    return p


def main():
    args = parser().parse_args()
    path = args.file.resolve()
    try:
        if args.action == "init":
            with locked(path):
                require(not path.exists(), "ledger already exists")
                revision = write(path, dict(schema_version=1, selected_task=None, tasks=[]))
            result = dict(revision=revision, task_count=0)
        elif args.action in {"validate", "list", "show", "resume"}:
            raw, doc, by = load(path)
            result = dict(revision=digest(raw))
            if args.action == "validate":
                result.update(task_count=len(by), valid=True)
            elif args.action == "list":
                require(1 <= args.limit <= 25 and args.offset >= 0, "limit must be 1..25 and offset nonnegative")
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
                require(digest(raw) == args.expect, "stale ledger revision; read and review again before retry")
                key = mutate(args, doc, by)
                validate(doc)
                revision = write(path, doc)
            result = dict(revision=revision, task_id=key, authorized=False)
        print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"ledger: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
