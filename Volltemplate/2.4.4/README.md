# OpenCode-Volltemplate 2.4.4

Das Volltemplate enthält den kontrollierten Markdown-Workflow und eine bereits integrierte SQLite-Aufgabenverwaltung. Die Standardrolle bleibt `projekt-plan`. Entscheide für jeden Auftrag, welche Akte den Stand führt. Eine gespeicherte Freigabe, ein Plan oder ein Vorschlag startet keine Umsetzung.

## Start

1. Das **Volltemplate-ZIP** in einen neuen Ordner entpacken. In OpenCode den entpackten Ordner öffnen, in dem `opencode.json`, `AGENTS.md`, `.opencode/` und `.project/` liegen. Das separate Dokumentations-ZIP ist keine lauffähige Vorlage.
2. OpenCode **2.4.4** installieren und ein Modell bewusst wählen. Für die SQLite-Funktionen braucht der OpenCode-Prozess zusätzlich Python **3.10+** als `python3` auf dem PATH. Kein Programm, Modell, Schlüssel, Cloud-Fallback oder vorbefüllter Aufgabenbestand liegt bei.
3. [Schnelleinstieg](docs/QUICKSTART.md) und [Provider-Konfiguration](config/README.md) lesen. Starte zuerst in einer Wegwerfkopie. Bestehende Regeln, Rollen und Berechtigungen beim Übernehmen vergleichen, nicht überschreiben.
4. `opencode debug config` und `opencode debug agents` im Projektordner prüfen. Die fünf SQLite-Rollen, das Plugin und die Engine liegen bereits im aktiven `.opencode/`. Nichts aus `examples/task-admin/overlay/` nachinstallieren. Weichen die wirksamen Rechte ab, nicht mit echten Projektdaten starten.

## Welche Arbeitsakte?

| Arbeitsweise | Führender Stand | Einstieg |
| --- | --- | --- |
| Markdown-Kern | `.project/work.md` | `/arbeit-status`, `/arbeit-plan`, danach geprüfte Schrittvorschau und menschliche Einzelfreigabe. |
| SQLite-Auftrag | `.project/tasks.sqlite` | Neue klare Aufgaben in `projekt-aufnahmeplanung`, Fragen in `projekt-aufnahme-klaeren`. Status und Nachweise über getrennte Rollen. |
| Separates JSON-Beispiel | Bewusst gewählte JSON-Datei | Manuelle CLI; standardmäßig weder Command noch Ledger aktiv. Nicht als zweite Akte zu SQLite oder Markdown führen. |

Eine nach SQLite-Freigabe erzeugte `.project/work.md` ist **nur die Projektion des Arbeitsplans** für die Kernbefehle. Die Arbeit am konkreten Schritt bleibt an die geprüfte Vorschau, die ausdrückliche menschliche Freigabe in der Sitzung und die Einzelfreigabe passender Dateioperationen gebunden. Der Mensch prüft das Ergebnis und nimmt es ab. Umsetzungs-, Status- und Nachweisrolle sind getrennt.

## Anleitung und Nachweise

- [Installation und Schnellstart](docs/QUICKSTART.md) · [Dateien](docs/DATEI-REFERENZ.md) · [Rollen und Befehle](docs/AGENTEN-PLAN.md) · [Skills](docs/SKILLS.md)
- [Markdown-Workflow](docs/WORKFLOW.md) · [SQLite-Aufgabenverwaltung](examples/task-admin/README.md) · [Rechte des SQLite-Plugins](examples/task-admin/overlay/README.md) · [Optionales JSON-Ledger](examples/task-ledger/README.md)
- [Menschliche Prüfung](docs/BENUTZERHANDBUCH.md) · [Wiederaufnahme](docs/CONTEXT-RESET.md) · [Berechtigungen](docs/PermissionTools.md)
- [Optionale Beispiele](examples/README.md) · [Hilfsskripte](scripts/README.md) · [Migration](docs/MODERNISIERUNG.md) · [Tests und Grenzen](PRUEFUNG.md) · [Herkunft](HERKUNFT.md)

Das Plugin führt lokalen Code mit den Rechten des OpenCode-Prozesses aus. Vor der Nutzung eines Projektordners seine Herkunft prüfen. OpenCode-Werkzeugrechte sind keine Betriebssystem-Sandbox. Keine Geheimnisse in Akten, Testdaten oder Belegen speichern.
