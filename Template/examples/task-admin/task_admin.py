#!/usr/bin/env python3
"""Transaktionale Arbeitsakte; die Modell-Schnittstelle enthält keine Freigaben."""
import argparse
import hashlib
from html import escape
import json
import os
from pathlib import Path, PurePosixPath
import re
import sqlite3
import sys
import tempfile


class Regel(ValueError):
    """Erwartete Ablehnung eines Antrags."""


def kanon(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(obj):
    return hashlib.sha256(kanon(obj).encode()).hexdigest()


def felder(obj, erlaubt, noetig=()):
    if not isinstance(obj, dict) or set(obj) - set(erlaubt) or set(noetig) - set(obj):
        raise Regel("Unzulässige oder fehlende Eingabefelder.")


def text(value, limit=500):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or any(ord(c) < 32 for c in value):
        raise Regel("Erwartet wird ein kurzer, nicht leerer Text ohne Steuerzeichen.")
    return value.strip()


def task_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"T-[0-9]{3,8}", value):
        raise Regel("Ungültige Task-ID; erwartet wird z. B. T-001.")
    return value


def task(obj):
    spec = ("id", "title", "scope", "check", "priority", "depends_on")
    felder(obj, spec, spec)
    p = obj["priority"]
    if type(p) is not int or not 1 <= p <= 100:
        raise Regel("Priorität muss zwischen 1 und 100 liegen; 100 ist am höchsten.")
    deps = obj["depends_on"]
    if not isinstance(deps, list) or len(deps) > 40:
        raise Regel("Abhängigkeiten müssen als kurze Liste vorliegen.")
    deps = sorted(task_id(d) for d in deps)
    if len(set(deps)) != len(deps):
        raise Regel("Doppelte Abhängigkeit.")
    return {"id": task_id(obj["id"]), "title": text(obj["title"], 120),
            "scope": text(obj["scope"]), "check": text(obj["check"]),
            "priority": p, "depends_on": deps}


def graph(tasks):
    """Iterative DAG-Prüfung mit begrenzter Akte, ohne Rekursionsgrenze."""
    incoming = {i: len(t["spec"]["depends_on"]) for i, t in tasks.items()}
    downstream = {i: [] for i in tasks}
    for i, t in tasks.items():
        for d in t["spec"]["depends_on"]:
            if d not in tasks:
                raise Regel(f"{i}: unbekannte Abhängigkeit {d}.")
            downstream[d].append(i)
    queue = [i for i, n in incoming.items() if not n]
    count = 0
    while queue:
        count += 1
        for other in downstream[queue.pop()]:
            incoming[other] -= 1
            if not incoming[other]:
                queue.append(other)
    if count != len(tasks):
        raise Regel("Der Task-Graph enthält einen Zyklus.")
    return downstream


def offen(t, tasks):
    return [d for d in t["spec"]["depends_on"] if tasks[d]["status"] not in ("accepted", "archived")]


def kompakt(t, tasks):
    s = t["spec"]
    return {k: s[k] for k in ("id", "title", "priority")} | {
        "status": t["status"], "waiting_on": offen(t, tasks),
        "implementation_authorized": t["implementation"] is not None,
        "has_report": bool(t["evidence"])}


def sicht(state, q):
    op = q["op"]
    tasks = state["tasks"]
    if op == "view":
        felder(q, ("op", "id"))
        if "id" in q:
            i = task_id(q["id"])
            if i not in tasks:
                raise Regel("Task ist nicht vorhanden.")
            t = tasks[i]
            return {"task": t, "scope_digest": digest(t["spec"]),
                    "acceptance_digest": digest([t["spec"], t["evidence"]]),
                    "waiting_on": offen(t, tasks)}
        return {"active": [kompakt(t, tasks) for _, t in sorted(tasks.items()) if t["status"] != "archived"],
                "archived_ids": sorted(i for i, t in tasks.items() if t["status"] == "archived")}
    felder(q, ("op",))
    downstream = graph(tasks)
    abnahme = sorted(i for i, t in tasks.items() if t["status"] == "in_progress" and
                     t["evidence"] and t["evidence"][-1]["result"] == "pass")
    eligible = [t for i, t in tasks.items() if i not in abnahme and
                t["status"] in ("planned", "in_progress") and not offen(t, tasks)]
    if not eligible:
        return {"proposal": None, "awaiting_acceptance": abnahme,
                "reason": "Kein freier Task. Abhängigkeiten, Nachweise oder Blockaden prüfen."}
    def rank(t):
        s = t["spec"]
        return (t["status"] != "in_progress", -s["priority"],
                -sum(tasks[i]["status"] not in ("accepted", "archived") for i in downstream[s["id"]]), s["id"])
    t = min(eligible, key=rank)
    return {"proposal": kompakt(t, tasks), "scope": t["spec"]["scope"], "check": t["spec"]["check"],
            "reason": "Laufende Arbeit zuerst; danach höhere Priorität, mehr direkte offene Nachfolger, stabile ID.",
            "proposal_is_not_permission": True, "awaiting_acceptance": abnahme}


ADMIN = {"intake", "view", "propose", "progress", "evidence", "archive", "refine"}
HUMAN = {"authorize", "accept", "revoke"}


def apply(state, q, actor):
    felder(q, ("op", "revision", "id", "tasks", "status", "command", "result", "reference", "note", "digest"), ("op",))
    op = q["op"]
    if not isinstance(op, str) or op not in (ADMIN if actor == "admin" else HUMAN):
        raise Regel("Dieser Aufruf darf die angeforderte Aktion nicht durchführen.")
    if op in ("view", "propose"):
        return sicht(state, q), False
    if type(q.get("revision")) is not int or q["revision"] != state["revision"]:
        raise Regel("Der Stand hat sich geändert. Aktuelle Revision lesen und Änderung neu entscheiden.")
    tasks = state["tasks"]
    if op == "intake":
        felder(q, ("op", "revision", "tasks"), ("tasks",))
        if not isinstance(q["tasks"], list) or not 1 <= len(q["tasks"]) <= 40:
            raise Regel("Pro Aufnahme 1 bis 40 Tasks.")
        added, seen = [], set()
        for raw in q["tasks"]:
            spec = task(raw)
            i = spec["id"]
            if i in seen:
                raise Regel("Task-ID in derselben Aufnahme doppelt.")
            seen.add(i)
            if i in tasks:
                if tasks[i]["spec"] != spec:
                    raise Regel("Die vorhandene ID hat einen anderen Scope; Aufnahme abgebrochen.")
                continue
            tasks[i] = {"spec": spec, "status": "planned", "implementation": None,
                        "acceptance": None, "evidence": [], "history": [{"op": op, "revision": state["revision"] + 1}]}
            added.append(i)
        if len(tasks) > 600:
            raise Regel("Dieses Beispiel unterstützt höchstens 600 Tasks inklusive Archiv.")
        graph(tasks)
        return {"added": added}, bool(added)

    if op == "refine":
        felder(q, ("op", "revision", "tasks", "note"), ("tasks", "note"))
        if not isinstance(q["tasks"], list) or not 1 <= len(q["tasks"]) <= 40:
            raise Regel("Pro Überarbeitung 1 bis 40 vorhandene Tasks.")
        note = text(q["note"])
        seen, updated = set(), []
        for raw in q["tasks"]:
            spec = task(raw)
            i = spec["id"]
            if i in seen or i not in tasks:
                raise Regel("Überarbeitung erfordert vorhandene, jeweils eindeutige IDs.")
            seen.add(i)
            t = tasks[i]
            if t["status"] not in ("planned", "blocked") or t["implementation"] is not None:
                raise Regel("Nur nicht freigegebene, nicht laufende Tasks dürfen überarbeitet werden.")
            if spec == t["spec"]:
                continue
            if len(t["history"]) >= 300:
                raise Regel("Verlaufsgrenze dieses Beispiels erreicht.")
            t["history"].append({"op": op, "old_spec": t["spec"], "note": note, "revision": state["revision"] + 1})
            t["spec"] = spec
            updated.append(i)
        graph(tasks)
        return {"updated": updated}, bool(updated)

    shapes = {"progress": ("status", "note"), "evidence": ("command", "result", "reference", "note"),
              "archive": (), "authorize": ("digest", "note"), "accept": ("digest", "note"), "revoke": ("digest", "note")}
    fields = ("op", "revision", "id", *shapes[op])
    felder(q, fields, fields)
    i = task_id(q["id"])
    if i not in tasks:
        raise Regel("Task ist nicht vorhanden.")
    t = tasks[i]
    status = t["status"]
    if op == "archive" and status == "archived":
        return {"id": i, "status": status}, False
    if status in ("accepted", "archived") and op != "archive":
        raise Regel("Eine menschlich abgenommene Aufgabe wird nicht mehr verändert.")
    note = text(q["note"]) if "note" in q else None
    if op == "authorize":
        if status != "planned" or offen(t, tasks) or t["implementation"] is not None:
            raise Regel("Freigabe erfordert einen freien, noch nicht freigegebenen geplanten Task.")
        if q["digest"] != digest(t["spec"]):
            raise Regel("Prüfsumme des fachlichen Umfangs stimmt nicht überein.")
        t["implementation"] = {"scope_digest": q["digest"], "note": note}
    elif op == "revoke":
        if t["implementation"] is None or q["digest"] != digest(t["spec"]):
            raise Regel("Keine passende Freigabe zum Widerruf vorhanden.")
        t["implementation"] = None
        t["status"] = "blocked"
        # Alte Meldungen bleiben nachvollziehbar, zählen aber nicht zur nächsten Abnahme.
        t["history"].append({"op": "prior_evidence", "entries": t["evidence"]})
        t["evidence"] = []
    elif op == "progress":
        target = q["status"]
        if (status, target) not in [("planned", "blocked"), ("in_progress", "blocked"),
                                    ("blocked", "planned"), ("planned", "in_progress")]:
            raise Regel("Ungültiger administrativer Statuswechsel.")
        if target == "in_progress" and (t["implementation"] is None or offen(t, tasks)):
            raise Regel("Für Umsetzung fehlen Abhängigkeiten oder menschliche Freigabe.")
        t["status"] = target
    elif op == "evidence":
        if status != "in_progress" or t["implementation"] is None:
            raise Regel("Nachweis nur für einen freigegebenen, laufenden Task melden.")
        result = q["result"]
        if result not in ("pass", "fail", "not_run"):
            raise Regel("Prüfergebnis muss pass, fail oder not_run sein.")
        entry = {"command": text(q["command"]), "result": result,
                 "reference": text(q["reference"]), "note": note, "kind": "reported"}
        if t["evidence"] and t["evidence"][-1] == entry:
            return {"id": i, "status": status}, False
        if len(t["evidence"]) >= 100:
            raise Regel("Nachweisgrenze dieses Beispiels erreicht.")
        t["evidence"].append(entry)
        # Ein Fehlschlag ist eine Meldung, keine fachliche Entscheidung über Nacharbeit.
    elif op == "accept":
        if status != "in_progress" or not t["evidence"] or t["evidence"][-1]["result"] != "pass":
            raise Regel("Abnahme erfordert einen laufenden Task mit zuletzt gemeldetem Prüferfolg.")
        if q["digest"] != digest([t["spec"], t["evidence"]]):
            raise Regel("Prüfsumme der zur Abnahme vorgelegten Nachweise stimmt nicht überein.")
        t["acceptance"] = {"evidence_digest": q["digest"], "note": note}
        t["status"] = "accepted"
    elif op == "archive":
        if status != "accepted" or t["acceptance"] is None:
            raise Regel("Archivierbar erst nach dokumentierter menschlicher Abnahme.")
        t["status"] = "archived"
    if len(t["history"]) >= 300:
        raise Regel("Verlaufsgrenze dieses Beispiels erreicht.")
    t["history"].append({"op": op, "note": note, "revision": state["revision"] + 1})
    return {"id": i, "status": t["status"]}, True


def operate(db, actor, q):
    if not db.parent.is_dir():
        raise Regel("Ordner der Task-Akte fehlt.")
    if db.is_symlink() or db.parent.is_symlink() or any(Path(str(db) + s).is_symlink() for s in ("-journal", "-wal", "-shm")):
        raise Regel("Task-Akte darf keine symbolischen Links für Datenbank und Journal verwenden.")
    if isinstance(q, dict) and q.get("op") in ("view", "propose") and not db.exists():
        return {"revision": 0} | sicht({"tasks": {}}, q)
    with sqlite3.connect(db, timeout=5) as conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("CREATE TABLE IF NOT EXISTS akte (id INTEGER PRIMARY KEY CHECK(id=1), zustand TEXT NOT NULL)")
        row = conn.execute("SELECT zustand FROM akte WHERE id=1").fetchone()
        state = json.loads(row[0]) if row else {"schema": 1, "revision": 0, "tasks": {}}
        if state["schema"] != 1:
            raise Regel("Unbekanntes Format der Task-Akte.")
        data, changed = apply(state, q, actor)
        if changed:
            state["revision"] += 1
            conn.execute("INSERT OR REPLACE INTO akte VALUES (1, ?)", (kanon(state),))
        return {"revision": state["revision"]} | data


# Die bytegenaue leere Arbeitsakte der unveränderten Kernvorlage.
LEERE_ARBEITSAKTE = "7126213d20a6d6d5446545b27f318f4f14beaad56ec77622632ac3aab5bb6953"
PROJEKTIONSKOPF = re.compile(rb"<!-- aufgabenakte-projektion-v1 (T-[0-9]{3,8}) ([0-9a-f]{64}) -->")


def handoff_paths(root, names):
    if not 1 <= len(names) <= 12 or len(set(names)) != len(names):
        raise Regel("Für den Arbeitsplan 1 bis 12 verschiedene, konkrete Projektdateien angeben.")
    for name in names:
        if not re.fullmatch(r"[a-zA-Z0-9_.-]+(?:/[a-zA-Z0-9_.-]+)*", name):
            raise Regel("Nur relative Dateipfade ohne Leerzeichen und Platzhalter sind möglich.")
        parts = PurePosixPath(name).parts
        if (not parts or str(PurePosixPath(name)) != name or
                any(x in (".", "..", ".git", ".project", ".opencode") or x.startswith(".env") for x in parts) or
                parts[-1] in ("AGENTS.md", "opencode.json", "opencode.jsonc")):
            raise Regel("Eine angegebene Datei liegt außerhalb des erlaubten Produktumfangs.")
        candidate = root
        for part in parts:
            candidate = candidate / part
            if candidate.is_symlink():
                raise Regel("Symlink im angegebenen Produktpfad.")
        if candidate.exists() and (not candidate.is_file() or candidate.stat().st_nlink != 1):
            raise Regel("Der angegebene Produktpfad ist keine einzelne reguläre Datei.")
    return names


def handoff_old(path):
    if path.is_symlink():
        raise Regel("Arbeitsplan darf kein Symlink sein.")
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_nlink != 1 or path.stat().st_size > 32_000:
        raise Regel("Arbeitsakte ist keine geeignete reguläre Datei.")
    return path.read_bytes()


def handoff_prepare(db, view, names):
    if db != Path(".project/tasks.sqlite").absolute() or db.parent.is_symlink():
        raise Regel("Arbeitsplan nur für die Standardakte im tatsächlichen Projektordner.")
    names = handoff_paths(db.parent.parent, names)
    path = db.parent / "work.md"
    old = handoff_old(path)
    if old is not None and hashlib.sha256(old).hexdigest() != LEERE_ARBEITSAKTE:
        head, _, old_body = old.partition(b"\n")
        stamp = PROJEKTIONSKOPF.fullmatch(head)
        if stamp is None or hashlib.sha256(old_body).hexdigest().encode() != stamp[2]:
            raise Regel("Eine manuell gepflegte oder veränderte Arbeitsakte wird nicht überschrieben.")
        prior = operate(db, "admin", {"op": "view", "id": stamp[1].decode()})["task"]
        if prior["status"] not in ("accepted", "archived"):
            raise Regel("Die vorhandene Arbeitsplan-Projektion ist noch nicht menschlich abgenommen.")
    spec = view["task"]["spec"]

    def safe(value):
        return escape(value).replace("|", "&#124;").replace("[", "&#91;").replace("]", "&#93;").replace(chr(96), "&#96;")

    scope = f"Nur {', '.join(names)}; {safe(spec['scope'])}"
    body = (
        "# Aktiver Arbeitsstand\n\n"
        f"- **Auftrags-ID:** {spec['id']}\n- **Status:** idle\n- **Ziel:** {safe(spec['title'])}\n"
        f"- **Umfang und Nicht-Ziele:** {scope}\n- **Akzeptanzkriterien:** {safe(spec['check'])}\n"
        f"- **Quelle:** SQLite-Aufgabenakte, geprüfter Umfang {view['scope_digest']}.\n\n"
        "## Plan und Nachweis\n\n"
        "| Schritt-ID | Änderung und Umfang | Geplante Prüfung | Status | Tatsächlicher Nachweis |\n"
        "|---|---|---|---|---|\n"
        f"| {spec['id']} | {scope} | {safe(spec['check'])} | planned | — |\n\n"
        f"**Nächster möglicher Schritt:** {spec['id']}\n\n"
        "> Abgeleitete Momentaufnahme. Erteilt keine Freigabe und ist keine zweite Statusakte.\n"
    ).encode()
    stamp = f"<!-- aufgabenakte-projektion-v1 {spec['id']} {hashlib.sha256(body).hexdigest()} -->\n".encode()
    return path, old, stamp + body


def handoff_write(prepared):
    path, old, body = prepared
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            if handoff_old(path) != old:
                raise Regel("Arbeitsakte wurde seit der Vorschau geändert; keine Überschreibung.")
            if old is None:
                os.link(tmp, path)  # Atomar und ohne Überschreiben beim erstmaligen Anlegen.
            else:
                os.replace(tmp, path)  # Kooperativer lokaler Betrieb, keine parallele Handbearbeitung.
        finally:
            tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path(".project/tasks.sqlite"), help="Pfad zur lokalen Task-Akte")
    parser.add_argument("rolle", choices=("admin", "human"), help="Administrative oder bewusst menschliche Schnittstelle")
    parser.add_argument("entscheidung", nargs="?", choices=sorted(HUMAN), help="Optionale interaktive Entscheidung")
    parser.add_argument("task", nargs="?", help="Task-ID für die interaktive Entscheidung")
    parser.add_argument("--arbeitsplan", action="store_true", help="Bei menschlicher Scope-Freigabe eine abgeleitete Arbeitsakte erzeugen.")
    parser.add_argument("--datei", action="append", default=[], help="Konkrete Produktdatei für den optionalen Arbeitsplan.")
    args = parser.parse_args()
    try:
        db = args.db.absolute()
        projektion = None
        if args.arbeitsplan and (args.rolle != "human" or args.entscheidung != "authorize"):
            raise Regel("Arbeitsplan nur zusammen mit einer menschlichen Scope-Freigabe.")
        if args.datei and not args.arbeitsplan:
            raise Regel("--datei ist nur für --arbeitsplan vorgesehen.")
        if args.entscheidung:
            if args.rolle != "human" or not args.task or not sys.stdin.isatty():
                raise Regel("Interaktive Entscheidung nur im menschlichen Modus an einem Terminal.")
            view = operate(db, "admin", {"op": "view", "id": args.task})
            # JSON hält auch Steuer-/Formatzeichen als Daten sichtbar; es wird kein Befehl ausgeführt.
            print(json.dumps(view, ensure_ascii=True, indent=2))
            if args.arbeitsplan:
                projektion = handoff_prepare(db, view, args.datei)
                print("Vorgesehene Änderung in .project/work.md:")
                print(projektion[2].decode())
            if input(f"{args.entscheidung} für {args.task}? Zum Bestätigen Task-ID wiederholen: ") != args.task:
                raise Regel("Entscheidung abgebrochen.")
            checksum = "acceptance_digest" if args.entscheidung == "accept" else "scope_digest"
            q = {"op": args.entscheidung, "revision": view["revision"], "id": args.task,
                 "digest": view[checksum], "note": input("Kurze Begründung: ")}
        else:
            raw = sys.stdin.buffer.read(48001)
            if len(raw) > 48000:
                raise Regel("Antrag überschreitet 48.000 Bytes.")
            q = json.loads(raw)
        result = operate(db, args.rolle, q)
        if projektion is not None:
            try:
                handoff_write(projektion)
            except (OSError, Regel):
                print(kanon(result | {"error": "Freigabe gespeichert, Arbeitsplan nicht geschrieben. Arbeitsakte prüfen."}))
                return 2
            result["arbeitsplan"] = ".project/work.md"
        print(kanon(result))
    except (OSError, sqlite3.Error, ValueError, RecursionError, KeyError, EOFError) as err:
        detail = str(err) if isinstance(err, Regel) else "Eingabe oder Task-Akte konnte nicht verarbeitet werden."
        print(kanon({"error": detail}))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
