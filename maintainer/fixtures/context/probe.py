#!/usr/bin/env python3
"""Read synthetic project context; no LLM, OpenCode, network, or external effects."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def read_bundle(paths):
    """Report only UTF-8 content bytes delivered to the hypothetical reader."""
    pieces = [path.read_bytes() for path in paths]
    return {"files": len(paths), "utf8_bytes": sum(map(len, pieces))}, b"".join(pieces).decode("utf-8")


def resume(state):
    field_names = ("work_id", "baseline", "goal", "scope", "next_step", "acceptance", "last_evidence")
    result = {field: state[field] for field in field_names}
    # A fixture cannot grant authorization to a new process.
    if state["authorization"] != "none":
        raise RuntimeError("an authorization state cannot be restored by this fixture reader")
    result["authorization"] = "none; fresh human approval required"
    return result


def compare(query):
    if query == "notiz-export":
        root = ROOT / "small"
        count, _ = read_bundle([root / "context.md", root / "work.json"])
        return {"query": query, "minimal": count, "resume": resume(json.loads((root / "work.json").read_text()))}

    root = ROOT / "large"
    routing = root / "routes.json"
    route = json.loads(routing.read_text())[query]
    index, work = root / "index.md", root / "work.json"
    chosen = [root / "modules" / name for name in route["modules"]]
    evidence = [root / "evidence" / name for name in route["evidence"]]
    selected = [index, work, *chosen, *evidence]
    selected_count, selected_text = read_bundle(selected)

    # Same stable material in one actual file; avoids checking a duplicate into Git.
    # Preserve the section contents/bytes exactly and compare full-document reads.
    stable = [index, *sorted((root / "modules").glob("*.md"))]
    with TemporaryDirectory(prefix="context-fixture-") as directory:
        flat = Path(directory) / "context.md"
        flat.write_bytes(b"".join(path.read_bytes() for path in stable))
        flat_count, flat_text = read_bundle([flat, work, *evidence])

    # The routing table substitutes for a human/model selecting links from index.md.
    # Count it separately to give a conservative bound if it too entered context.
    measured = {
        "query": query,
        "question": route["question"],
        "flat_full": flat_count,
        "modular": selected_count,
        "modular_with_router": {
            "files": selected_count["files"] + 1,
            "utf8_bytes": selected_count["utf8_bytes"] + routing.stat().st_size,
        },
        "modular_paths": [path.relative_to(root).as_posix() for path in selected],
    }

    if query == "katalog-zugriff":
        expected = ("S-02", "I-01", "visibility_filter = ui_only", "**conflict**", "nicht getestete Implementierung")
        # Match the contradictory observation to its primary artifact, not a quoted context claim.
        if "visibility_filter = ui_only" not in evidence[1].read_text():
            raise RuntimeError("configuration artifact does not establish UI-only filtering")
        if "filtert vor Rückgabe" not in evidence[0].read_text():
            raise RuntimeError("ADR artifact does not establish the opposing decision")
        measured["finding"] = "conflict: ADR-01 and synthetic config disagree; actual isolation unverified"
    else:
        expected = ("A-01", "B-02", "operation_id", "T-014", "kein Laufzeitprotokoll")
        measured["resume"] = resume(json.loads(work.read_text()))
        if measured["resume"]["next_step"] != "T-014":
            raise RuntimeError("wrong resume target")
    for fragment in expected:
        # Evidence must survive the selection, independent of byte-size savings.
        if fragment not in selected_text or fragment not in flat_text:
            raise RuntimeError(f"missing acceptance fragment: {fragment}")
    if selected_count["utf8_bytes"] >= flat_count["utf8_bytes"]:
        raise RuntimeError("selection did not reduce context in this fixture")
    return measured


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", choices=("notiz-export", "katalog-zugriff", "mahngebuehr-restart"))
    args = parser.parse_args()
    print(json.dumps(compare(args.query), ensure_ascii=False, indent=2))
