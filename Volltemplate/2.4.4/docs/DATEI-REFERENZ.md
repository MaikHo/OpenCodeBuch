# Datei-Referenz

| Stelle | Führend für |
|---|---|
| `AGENTS.md` | Verbindliche Regeln zu menschlicher Freigabe, Änderungsumfang und Nachweis |
| `opencode.json` | Native Projektkonfiguration und Berechtigungen |
| `.opencode/agents/` | Rollen und deren Regeln |
| `.opencode/commands/` | Vordefinierte Eingaben, keine Steuerung von Werkzeugketten |
| `.opencode/skills/` | Gezielt ladbare Fachanweisungen |
| `.project/context.md` | Projektzweck, tatsächliche Architektur und vorgesehene Prüfverfahren |
| `.project/work.md` | Führende Akte beim Markdown-Kern; bei einem SQLite-Auftrag ggf. nur erzeugte Arbeitsplan-Vorschau |
| `.project/tasks.sqlite` | Lokale, nicht mitgelieferte Akte für Status und Nachweise bei SQLite-Aufträgen |
| `.opencode/plugins/aufgabenverwaltung/index.ts` und `.opencode/task-admin/task_admin.py` | Bereits aktive Integrationspfade für SQLite; Plugin ruft die Engine als lokalen Kindprozess auf |
| `examples/task-admin/overlay/` | Referenzkopie, nicht zusätzlich in die aktiven Ordner kopieren |
| `config/*.example.json` | Optionale, nicht automatisch geladene Provider-Fragmente |
| `examples/`, `scripts/` | Freiwillige, getrennte Praxisbausteine |

Bei Widerspruch zuerst Git und die führende Datei vergleichen. Alte Notizen archivieren oder korrigieren statt dieselbe Aussage an drei Stellen zu synchronisieren. Siehe [Migration](MODERNISIERUNG.md).
