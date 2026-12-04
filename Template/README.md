# OpenCode-Template: kontrollierte Kleinschritte

Für **OpenCode v2.4.4**. Der Kern regelt die Zusammenarbeit, ohne Buildsystem, Modell, Plugins oder MCP-Server vorzuschreiben. Die Projektkonfiguration deaktiviert die eingebauten OpenCode-Werkzeuge für Worktrees und die Projektautomatisierungen. Installation und Test des Modells sind getrennte Schritte.

## Neues Projekt

- Ein leeres oder synthetisches Git-Repository als erste Arbeitskopie anlegen und die vier Kernbausteine unten übernehmen.
- `AGENTS.md` und `.project/context.md` an die wirklichen Regeln des Projekts anpassen. Hinweis: Der Platzhalter in der Arbeitsakte ist keine Freigabe.
- [Provider wählen](config/README.md), `opencode debug config` und `opencode debug agents` im Projektordner ausführen, dann OpenCode starten und `/arbeit-status` versuchen.

## Bestehendes Projekt

- Den aktuellen Zustand sichern oder auf einem eigenen Versuchszweig beginnen. **Keine** vorhandene `README.md`, `AGENTS.md`, `.gitignore` oder OpenCode-Konfiguration ungeprüft überschreiben.
- Bei gleichnamigen Agenten, Skills und Slash-Befehlen Inhalt und Rechte vergleichen, bestehende Architektur- und Build-Regeln behalten. Effektive OpenCode-Konfiguration inklusive globaler und verwalteter Regeln prüfen.
- Ältere OpenCodeBuch-Vorlage? [Migrationsübersicht](docs/MODERNISIERUNG.md) zuerst lesen und aktive Aufgaben samt Belegen bewusst übertragen. Anbieterbeispiele sind Fragmente, keine Ersatzdateien für die Projektregeln.

## Dateien und Funktionen

| Datei / Ordner | Übernehmen? | Verantwortlich für |
|---|---|---|
| [`AGENTS.md`](AGENTS.md) | Kern, mit vorhandenen Regeln zusammenführen | Freigabe, Änderungsumfang und Nachweis |
| [`opencode.json`](opencode.json) | Kern, V2-Regeln prüfen | Standardrolle und Projektberechtigungen; keine erzwungene Modellauswahl |
| [`.opencode/`](.opencode/) | Kern | [Agenten](.opencode/agents/), [Slash-Befehle](.opencode/commands/) und [Skills](.opencode/skills/) |
| [`.project/`](.project/) | Kern | [Kontext](.project/context.md) und [aktive Arbeitsakte](.project/work.md) |
| [`.gitignore`](.gitignore) | Optional zusammenführen | Generierte und lokale Dateien aus Git halten |
| [`config/`](config/README.md) | Nur bei Bedarf | Ollama-/LM-Studio-Fragmente und Cloud-Einstieg |
| [`docs/`](docs/DATEI-REFERENZ.md) | Lesen, nicht für den Betrieb nötig | Datei-Funktion, Bedienung und Migration |
| [`examples/`](examples/README.md) · [`scripts/`](scripts/README.md) | Optional | Kontrolliertes Chunking, Quellenarbeit und manuelle Hilfen mit eigenen Voraussetzungen |

Kein aktiver Auftrag nötig: `/repo-inventory` für einen ersten Repo-Überblick und `/readme-draft` für einen belegten Entwurf. Beides bleibt lesend.

Für umfangreiche Aufgabenlisten gibt es eine bewusst aktivierbare [KI-Aufgabenverwaltung](examples/task-admin/README.md). Sie verwaltet Status und Nachweise selbst, ohne Umsetzung oder Abnahme zu übernehmen.

## Im Alltag

Status lesen → Spezifikation und Plan vorschlagen → beide separat annehmen und festhalten → mit `/arbeit-step` einen Schritt lesend anzeigen → mit `/arbeit-ausfuehren` bewusst freigeben → passende Dateioperationen einzeln bestätigen → Ergebnis und tatsächliche Prüfnachweise prüfen → **STOP**. `/arbeit-review` dient der lesenden Prüfung vorhandener Nachweise; keine Shell-Tests aus der Prüfrolle erwarten. Die Arbeitsakte merkt sich, **was passiert ist**, nicht, **was als Nächstes automatisch erlaubt ist**.

[Schnelleinstieg](docs/QUICKSTART.md) · [Workflow](docs/WORKFLOW.md) · [Berechtigungen](docs/PermissionTools.md) · [Wiederaufnahme](docs/CONTEXT-RESET.md) · [Verifizierte Repo-Tests und Grenzen](../MODERNISIERUNG.md)
