# Neustart mit kleinem Kontext

`/compact` fasst älteren Gesprächskontext zusammen. Es ist verlustbehaftet, räumt den gespeicherten Verlauf nicht weg und verkleinert feste Anweisungen oder Werkzeugschemata nicht. Bei kleinen Modellen helfen meist wenige Tools, knappe Dateiausschnitte und ein fest umrissener Schritt mehr als ein weiteres Zusammenfassen.

Für einen **Neustart ohne vorherigen Chat**: Git-Stand prüfen, `AGENTS.md`, `.project/context.md` und `.project/work.md` lesen, mit `/arbeit-status` abgleichen. Beim nächsten Schritt eine aktuelle Freigabe einholen. Ein gespeicherter Timeout oder offener Schritt ist kein Auftrag zum Wiederholen. Bei einem möglicherweise bereits ausgeführten Seiteneffekt erst prüfen, bevor man neu startet.

Mit dem [integrierten SQLite-Overlay](../examples/task-admin/README.md) starte stattdessen für die administrative Wiederaufnahme bewusst `projekt-aufgaben-fortsetzen`: Die Rolle liest den nächsten Vorschlag aus der Akte und startet nichts. Eine vorhandene Markdown-Projektion ist keine zweite führende Akte und keine neue Freigabe.

## Wiederanlauf als Sequenz

```mermaid
sequenceDiagram
    participant M as Mensch
    participant L as Lesende Rolle
    participant G as Git
    participant A as Führende Arbeitsakte
    M->>L: Neue Sitzung mit Statusabfrage beginnen
    L->>G: Ist-Stand prüfen
    L->>A: Letzten Schritt und Prüfnachweis lesen
    L-->>M: Abweichungen und nächsten Vorschlag anzeigen
    alt Nachweis fehlt, Prüfung rot oder Wirkung unklar
        M->>M: Erst prüfen oder Blocker klären
    else Prüfnachweis und Scope passen
        M->>M: Genau einen nächsten Schritt neu entscheiden
    end
    Note over M,L: Kein automatischer Start
```

Die beiden Absätze oben beschreiben denselben Ablauf ohne Diagramm. Pro Auftrag gibt es genau eine führende Akte: `.project/work.md` beim Markdown-Kern, die SQLite-Datei beim SQLite-Auftrag oder das bewusst separat eingesetzte JSON-Ledger.

[Offizielle Compaction-Dokumentation im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/compaction.mdx).

## Optional: mehrere Fachbereiche

Wenn die stabile Kontextdatei regelmäßig mit sachfremdem Inhalt belastet, kann sie als kurzer Index auf gezielt zu lesende Fachmodule verweisen. Die aktive Arbeitsakte bleibt separat. [Migrationsbeispiel, messbare Dateiauswahl und nativer Wiederanlauf](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/maintainer/design-09-kontext.md): als optionaler Pfad, nicht als weiterer Pflichtordner für kleine Projekte.
