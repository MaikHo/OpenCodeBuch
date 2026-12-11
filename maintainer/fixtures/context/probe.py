#!/usr/bin/env python3
"""Liest synthetischen Projektkontext ohne Modell, OpenCode, Netzwerk oder externe Seiteneffekte."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def read_bundle(paths):
    """Erfasst nur die UTF-8-Inhaltsbytes für die angenommene Leserrolle."""
    pieces = [path.read_bytes() for path in paths]
    return {"files": len(paths), "utf8_bytes": sum(map(len, pieces))}, b"".join(pieces).decode("utf-8")


def resume(state):
    field_names = ("work_id", "baseline", "goal", "scope", "next_step", "acceptance", "last_evidence")
    result = {field: state[field] for field in field_names}
    # Eine Testdatei kann keine Freigabe für einen neuen Prozess erteilen.
    if state["authorization"] != "none":
        raise RuntimeError("Eine Freigabe darf bei dieser Messung nicht wiederhergestellt werden")
    result["authorization"] = "none"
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

    # Derselbe stabile Inhalt in einer temporären Datei; keine Duplikate im Repo.
    # Abschnittsbytes exakt erhalten und mit dem Lesen der Gesamtdatei vergleichen.
    stable = [index, *sorted((root / "modules").glob("*.md"))]
    with TemporaryDirectory(prefix="context-fixture-") as directory:
        flat = Path(directory) / "context.md"
        flat.write_bytes(b"".join(path.read_bytes() for path in stable))
        flat_count, flat_text = read_bundle([flat, work, *evidence])

    # Die Zuordnung ersetzt die Linkauswahl aus index.md durch Mensch oder Modell.
    # Separat zählen, falls die Tabelle zusätzlich in den Kontext gelangt.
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
        # Widerspruch am Primärartefakt und nicht an einem Kontextzitat prüfen.
        if "visibility_filter = ui_only" not in evidence[1].read_text():
            raise RuntimeError("Konfigurationsbeleg zeigt keine Beschränkung auf UI-Filterung")
        if "filtert vor Rückgabe" not in evidence[0].read_text():
            raise RuntimeError("ADR-Beleg enthält die gegenteilige Entscheidung nicht")
        measured["finding"] = "Konflikt: ADR-01 und Testkonfiguration widersprechen sich; tatsächliche Isolation ungeprüft"
    else:
        expected = ("A-01", "B-02", "operation_id", "T-014", "kein Laufzeitprotokoll")
        measured["resume"] = resume(json.loads(work.read_text()))
        if measured["resume"]["next_step"] != "T-014":
            raise RuntimeError("Falscher Zielschritt bei Wiederaufnahme")
    for fragment in expected:
        # Der Nachweis muss trotz selektivem Lesen erhalten bleiben.
        if fragment not in selected_text or fragment not in flat_text:
            raise RuntimeError(f"Erwarteter Beleg fehlt: {fragment}")
    if selected_count["utf8_bytes"] >= flat_count["utf8_bytes"]:
        raise RuntimeError("Selektion hat den Kontext in diesem Versuch nicht verkleinert")
    return measured


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", choices=("notiz-export", "katalog-zugriff", "mahngebuehr-restart"))
    args = parser.parse_args()
    print(json.dumps(compare(args.query), ensure_ascii=False, indent=2))
