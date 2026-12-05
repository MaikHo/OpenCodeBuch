# Neustart mit kleinem Kontext

`/compact` fasst älteren Gesprächskontext zusammen. Es ist verlustbehaftet, räumt den gespeicherten Verlauf nicht weg und verkleinert feste Anweisungen oder Werkzeugschemata nicht. Bei kleinen Modellen helfen meist wenige Tools, knappe Dateiausschnitte und ein fest umrissener Schritt mehr als ein weiteres Zusammenfassen.

Für einen **Neustart ohne vorherigen Chat**: Git-Stand prüfen, `AGENTS.md`, `.project/context.md` und `.project/work.md` lesen, mit `/arbeit-status` abgleichen. Beim nächsten Schritt eine aktuelle Freigabe einholen. Ein gespeicherter Timeout oder offener Schritt ist kein Auftrag zum Wiederholen. Bei einem möglicherweise bereits ausgeführten Seiteneffekt erst prüfen, bevor man neu startet.

Mit dem [optionalen SQLite-Overlay](../examples/task-admin/README.md) starte stattdessen für die administrative Wiederaufnahme bewusst `projekt-aufgaben-fortsetzen`: Die Rolle liest den nächsten Vorschlag aus der Akte und startet nichts. Eine vorhandene Markdown-Projektion ist keine zweite führende Akte und keine neue Freigabe.

[Offizielle Compaction-Dokumentation im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/compaction.mdx).

## Optional: mehrere Fachbereiche

Wenn die stabile Kontextdatei regelmäßig mit sachfremdem Inhalt belastet, kann sie als kurzer Index auf gezielt zu lesende Fachmodule verweisen. Die aktive Arbeitsakte bleibt separat. [Migrationsbeispiel, messbare Dateiauswahl und nativer Wiederanlauf](../../maintainer/design-09-kontext.md): als optionaler Pfad, nicht als weiterer Pflichtordner für kleine Projekte.
