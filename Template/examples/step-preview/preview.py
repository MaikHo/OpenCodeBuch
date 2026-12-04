#!/usr/bin/env python3
"""Read one canonical work.md Step row; never authorizes or executes it."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

HEADER = [
    "Step ID",
    "Änderung und Scope / Change and scope",
    "Prüfung / Expected verification",
    "Status",
    "Beleg / Actual evidence",
]
ID_PATTERN = re.compile(r"T-[0-9]{3}(?:-S[0-9]{2})?")
STATES = {"planned", "in_progress", "not_run", "failed", "blocked", "verified"}


def cells(line):
    # This intentionally accepts only the stock work-table shape. Reject
    # escaped/embedded pipes rather than guessing how Markdown renders them.
    if not (line.startswith("|") and line.endswith("|")):
        raise ValueError("expected a complete canonical work table row")
    if "\\|" in line or len(parts := line[1:-1].split("|")) != len(HEADER):
        raise ValueError("ambiguous columns; use the plain five-column work-table format")
    return [part.strip() for part in parts]


def project(raw, step):
    if not ID_PATTERN.fullmatch(step):
        raise ValueError("expected T-NNN or T-NNN-SNN")
    lines = raw.decode("utf-8").splitlines()
    # Ignore code fences so examples elsewhere cannot become authoritative.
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
        if not in_fence and line.startswith("| Step ID"):
            if cells(line) != HEADER:
                raise ValueError("unexpected work table header")
            headers.append(i)
    if in_fence:
        raise ValueError("unclosed Markdown fence; clarify the authoritative work table")
    if len(headers) != 1:
        raise ValueError("expected exactly one canonical work table")
    start = headers[0] + 1
    if start >= len(lines) or not all(re.fullmatch(r":?-{3,}:?", c) for c in cells(lines[start].strip())):
        raise ValueError("missing work table separator")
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
            raise ValueError("invalid or duplicate Step ID in work table")
        seen.add(key)
        if status not in STATES:
            raise ValueError(f"{key}: unknown status")
        if key == step:
            if scope in {"", "—", "-"} or check in {"", "—", "-"}:
                raise ValueError(f"{step}: missing scope or exact expected verification")
            if status in {"blocked", "verified"}:
                raise ValueError(f"{step}: status {status}, do not treat as executable")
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
        raise ValueError(f"{step}: no matching row")
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", help="e.g. T-001")
    parser.add_argument("--file", type=Path, default=Path(".project/work.md"))
    args = parser.parse_args()
    try:
        # Keep accidental full-disk or huge-file reads out of this small helper.
        with args.file.open("rb") as source:
            raw = source.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError("work table exceeds this compact reader's maximum size")
        result = project(raw, args.step)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"BLOCKED: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
