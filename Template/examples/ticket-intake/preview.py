#!/usr/bin/env python3
"""Liest vorbereitete JSON-Entwürfe und zeigt eine Importvorschau, ohne Dateien zu schreiben oder einen Dienst aufzurufen."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys
import unicodedata
from urllib.parse import urlsplit

LIMIT = 512 * 1024
MAX_BATCH = 100
SOURCE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,159}#[A-Za-z0-9._/-]{1,120}")
DRAFT_KEY = re.compile(r"D-[A-Z0-9][A-Z0-9-]{0,63}")
FIELDS = {"key", "title", "goal", "scope", "non_goals", "acceptance", "depends_on",
          "verification_plan", "sources", "priority"}


class Invalid(ValueError):
    """Die Eingabe ist unsicher oder mehrdeutig und kann nicht weiter geprüft werden."""


def need(condition, message):
    if not condition:
        raise Invalid(message)


def object_once(pairs):
    doc = {}
    for key, value in pairs:
        need(key not in doc, f"Doppelter JSON-Schlüssel: {key}")
        doc[key] = value
    return doc


def load(path):
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    need(len(raw) <= LIMIT, f"{path.name}: Eingabe größer als {LIMIT} Byte")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=object_once), hashlib.sha256(raw).hexdigest()


def norm(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def text(value):
    return isinstance(value, str) and bool(value.strip())


def texts(value, required=True):
    return isinstance(value, list) and (bool(value) or not required) and all(map(text, value))


def scope_key(values):
    return tuple(sorted({norm(x) for x in values}))


def refs(values):
    return (texts(values) and len(set(values)) == len(values)
            and all(SOURCE.fullmatch(x) and ".." not in re.split(r"[/#]", x) for x in values))


def supported_url(value):
    if value is None:
        return True
    if not text(value) or any(c.isspace() for c in value) or "%" in value:
        return False
    parsed = urlsplit(value)
    return (parsed.scheme == "https" and parsed.hostname is not None
            and parsed.netloc == parsed.hostname and not parsed.query and not parsed.fragment
            and re.fullmatch(r"/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+/(?:-/)?issues/[1-9][0-9]*",
                             parsed.path) is not None)


def index_refs(links, by):
    need(isinstance(links, dict), "links muss Aufgaben-IDs mit Metadaten verknüpfen, nicht mit Statuswerten")
    known_sources = {}
    known_names = {}
    for task_id, record in links.items():
        need(task_id in by, f"{task_id}: Verknüpfung verweist auf unbekannte Aufgabe")
        need(isinstance(record, dict) and set(record) == {"scope", "sources", "external_url"},
             f"{task_id}: Verknüpfungsfelder müssen scope, sources und external_url sein")
        need(texts(record["scope"]) and refs(record["sources"]) and supported_url(record["external_url"]),
             f"{task_id}: Ungültiger Umfang, Quellbezug oder Ticket-URL")
        for source in record["sources"]:
            need(source not in known_sources, f"Quellbezug ist bereits mit einer anderen Aufgabe verknüpft: {source}")
            known_sources[source] = task_id
        natural = (norm(by[task_id]["title"]), scope_key(record["scope"]))
        need(natural not in known_names, f"Titel und Umfang der Verknüpfung sind mehrdeutig: {task_id}")
        known_names[natural] = task_id
    return known_sources, known_names


def check_rows(rows, priorities):
    need(isinstance(rows, list) and 0 < len(rows) <= MAX_BATCH, "1 bis 100 Entwurfsobjekte erwartet")
    drafts, batch_names, batch_refs = {}, set(), set()
    for row in rows:
        need(isinstance(row, dict) and set(row) == FIELDS, "Unbekannte oder fehlende Entwurfsfelder")
        key = row["key"]
        need(isinstance(key, str) and DRAFT_KEY.fullmatch(key) and key not in drafts, "Ungültiger oder wiederholter Entwurfsschlüssel")
        need(all(text(row[k]) for k in ("title", "goal", "verification_plan")), f"{key}: Pflichttext fehlt")
        need(all(texts(row[k]) for k in ("scope", "non_goals", "acceptance")), f"{key}: Liste darf nicht leer sein")
        need(refs(row["sources"]), f"{key}: Stabile Quellenbezüge im Format DOCUMENT#section erwartet (keine URL)")
        need(texts(row["depends_on"], required=False) and len(set(row["depends_on"])) == len(row["depends_on"]),
             f"{key}: Ungültige oder wiederholte Abhängigkeiten")
        need(row["priority"] in priorities, f"{key}: Ungültige Priorität")
        natural = (norm(row["title"]), scope_key(row["scope"]))
        need(natural not in batch_names and not (set(row["sources"]) & batch_refs),
             f"{key}: Mögliche Dublette in derselben Eingabe; manuell abgleichen")
        batch_names.add(natural)
        batch_refs.update(row["sources"])
        drafts[key] = row
    return drafts


def preview(rows, ledger, links, validate, priorities):
    by = validate(ledger)
    known_sources, known_names = index_refs(links, by)
    drafts = check_rows(rows, priorities)
    by_title = {}
    for task_id, task in by.items():
        by_title.setdefault(norm(task["title"]), []).append(task_id)
    mapping, matches, proposals, suggested_links, details = {}, {}, [], {}, {}
    next_id = max((int(key[2:]) for key in by), default=0) + 1
    for key, row in drafts.items():
        natural = (norm(row["title"]), scope_key(row["scope"]))
        source_matches = {known_sources[s] for s in row["sources"] if s in known_sources}
        other = known_names.get(natural)
        candidates = source_matches | ({other} if other else set())
        need(len(candidates) <= 1, f"{key}: Quellbezug widerspricht normalisiertem Titel und Umfang; manuell prüfen")
        if candidates:
            target = next(iter(candidates))
            need(other == target,
                 f"{key}: Gleicher Quellbezug, aber anderer Titel oder Umfang; vorhandene Aufgabe {target} prüfen, keinen Ersatz anlegen")
            mapping[key] = target
            reasons = (["stable source"] if source_matches else []) + ["normalized title/scope"]
            matches[key] = (target, reasons)
        else:
            unindexed = [item for item in by_title.get(natural[0], []) if item not in links]
            need(not unindexed, f"{key}: Gleicher Titel ohne belegten Umfang oder Quellbezug ({', '.join(unindexed)}); manuell prüfen")
            mapping[key] = f"T-{next_id:03d}"
            next_id += 1

    results = []
    for key, row in drafts.items():
        dependencies = []
        for dependency in row["depends_on"]:
            resolved = mapping.get(dependency, dependency)
            need(dependency in mapping or dependency in by, f"{key}: Unbekannte Abhängigkeit {dependency}")
            need(resolved != mapping[key] and resolved not in dependencies,
                 f"{key}: Selbstbezug oder doppelte Abhängigkeit nach ID-Zuordnung")
            dependencies.append(resolved)
        task_id = mapping[key]
        if key in matches:
            task = by[task_id]
            need(norm(task["goal"]) == norm(row["goal"])
                 and scope_key(task["acceptance"]) == scope_key(row["acceptance"])
                 and set(task["depends_on"]) == set(dependencies)
                 and task["priority"] == row["priority"],
                 f"{key}: Zugeordnete Aufgabe {task_id} hat ein anderes Ziel, andere Abnahmekriterien, Abhängigkeiten oder Priorität; manuell prüfen")
            results.append({"draft": key, "result": "already_known", "task_id": task_id, "matched_by": matches[key][1]})
            continue
        proposals.append({"id": task_id, "title": row["title"].strip(), "goal": row["goal"],
                          "acceptance": row["acceptance"], "depends_on": dependencies,
                          "priority": row["priority"], "status": "proposed", "blocker": None,
                          "completion_evidence": None})
        suggested_links[task_id] = {"scope": row["scope"], "sources": row["sources"], "external_url": None}
        details[task_id] = {"non_goals": row["non_goals"], "verification_plan": row["verification_plan"],
                            "actual_verification": "not_run"}
        results.append({"draft": key, "result": "new_proposal", "task_id": task_id})
    # Die Prüfung der Schemaversion 1 prüft auch den simulierten Gesamtimport auf Abhängigkeitszyklen.
    validate(ledger | {"tasks": [*ledger["tasks"], *proposals]})
    return {"results": results, "ledger_import_proposal": proposals, "link_proposal": suggested_links,
            "review_notes": details}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--links", required=True, type=Path)
    parser.add_argument("--candidates", required=True, type=Path)
    args = parser.parse_args()
    ledger_code = Path(__file__).resolve().parents[1] / "task-ledger" / "ledger.py"
    ledger_ns = runpy.run_path(str(ledger_code))
    try:
        ledger, revision = load(args.ledger)
        links, link_revision = load(args.links)
        rows, input_revision = load(args.candidates)
        output = preview(rows, ledger, links, ledger_ns["validate"], ledger_ns["PRIORITIES"])
        report = {"dry_run": True, "authorization": "none", "ledger_revision": revision,
                  "links_revision": link_revision, "candidates_revision": input_revision, **output}
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Vorschau abgelehnt: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
