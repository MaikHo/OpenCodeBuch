#!/usr/bin/env python3
"""Liest eine kanonische Step-Zeile, ohne sie freizugeben oder auszuführen."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

HEADER = ["Schritt-ID", "Änderung und Umfang", "Geplante Prüfung", "Status", "Tatsächlicher Nachweis"]
# Migration: bestehende Arbeitsakten mit der bis #14 dokumentierten alten
# Kopfzeile bleiben lesbar. Mischen beider Formate bleibt unzulässig.
LEGACY_HEADER = [
    "Step ID",
    "Änderung und Scope / Change and scope",
    "Prüfung / Expected verification",
    "Status",
    "Beleg / Actual evidence",
]
ID_PATTERN = re.compile(r"T-[0-9]{3}(?:-S[0-9]{2})?")
STATES = {"planned", "in_progress", "not_run", "failed", "blocked", "verified"}


def cells(line):
    # Nur das ausdrücklich dokumentierte Tabellenformat lesen. Verschachtelte
    # Trennzeichen zurückweisen statt Markdown mehrdeutig zu interpretieren.
    if not (line.startswith("|") and line.endswith("|")):
        raise ValueError("Keine vollständige kanonische Tabellenzeile")
    if "\\|" in line or len(parts := line[1:-1].split("|")) != len(HEADER):
        raise ValueError("Mehrdeutige Spalten; bitte das einfache Format mit fünf Spalten verwenden")
    return [part.strip() for part in parts]


def project(raw, step):
    if not ID_PATTERN.fullmatch(step):
        raise ValueError("Erwartet: T-NNN oder T-NNN-SNN")
    lines = raw.decode("utf-8").splitlines()
    # Codeblöcke ignorieren, damit Beispiele nicht als maßgeblicher Eintrag gelten.
    in_fence = None
    headers = []
    for i, original in enumerate(lines):
        line = original.strip()
        fence = re.match(r"^(`{3,}|~{3,})", line)
        if fence:
            token = fence.group(1)
            if in_fence is None:
                in_fence = token[0], len(token)
            elif token[0] == in_fence[0] and len(token) >= in_fence[1] and line == token:
                in_fence = None
            continue
        if not in_fence and line.startswith(("| Schritt-ID", "| Step ID")):
            if cells(line) not in (HEADER, LEGACY_HEADER):
                raise ValueError("Unerwartete Tabellenkopfzeile")
            headers.append(i)
    if in_fence:
        raise ValueError("Nicht geschlossener Markdown-Codeblock; maßgebliche Tabelle klären")
    if len(headers) != 1:
        raise ValueError("Genau eine kanonische Arbeitstabelle erwartet")
    start = headers[0] + 1
    if start >= len(lines) or not all(re.fullmatch(r":?-{3,}:?", c) for c in cells(lines[start].strip())):
        raise ValueError("Tabellentrennzeile fehlt")
    seen = set()
    selected = None
    for i in range(start + 1, len(lines)):
        line = lines[i].strip()
        if not line.startswith("|"):
            break
        row = cells(line)
        if row == ["—"] * len(HEADER):
            continue
        key, scope, check, status, _evidence = row
        if not ID_PATTERN.fullmatch(key) or key in seen:
            raise ValueError("Ungültige oder doppelte Schritt-ID in der Arbeitstabelle")
        seen.add(key)
        if status not in STATES:
            raise ValueError(f"{key}: unbekannter Status")
        if key == step:
            if scope in {"", "—", "-"} or check in {"", "—", "-"}:
                raise ValueError(f"{step}: Umfang oder geplante Prüfung fehlt")
            if status in {"blocked", "verified"}:
                raise ValueError(f"{step}: Status {status}: nicht zur Ausführung vorlegen")
            selected = {
                "step_id": step,
                "change_scope_verbatim": scope,
                "expected_verification_verbatim": check,
                "status": status,
                "source_line": i + 1,
                "source_revision_sha256": hashlib.sha256(raw).hexdigest(),
                "authorized": False,
            }
    if selected is None:
        raise ValueError(f"{step}: keine passende Zeile")
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", help="z. B. T-001")
    parser.add_argument("--file", type=Path, default=Path(".project/work.md"))
    args = parser.parse_args()
    try:
        # Für dieses kleine Werkzeug die maximale Lesemenge begrenzen.
        with args.file.open("rb") as source:
            raw = source.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError("Arbeitstabelle überschreitet die maximale Größe")
        result = project(raw, args.step)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"BLOCKIERT: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
