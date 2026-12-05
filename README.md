# KI mit OpenCode

Ein technisches Handbuch auf Deutsch und Englisch und ein nutzbares Template für Softwareentwicklung mit OpenCode. Für Menschen, die einer KI Analyse und Implementierung anvertrauen wollen, **ohne Scope, Freigabe und Integration aus der Hand zu geben**. Der Workflow ist für neue und bestehende Git-Projekte gedacht. Er setzt keinen bestimmten Tech-Stack voraus.

## In fünf Minuten orientieren

1. **Voraussetzungen:** Git, eine Installation von [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4) und Zugang zu einem geeigneten Modell. `opencode --version` prüft den Client. Projekt-Buildwerkzeuge und optionale Beispielscripts sind separate Voraussetzungen.
2. **Modell wählen:** Ollama oder LM Studio lokal starten und ein passendes Modell unter `/models` auswählen; einen Cloud-Anbieter bei Bedarf mit `/connect` verbinden. [Provider-Anleitung und V2-Profile](Template/config/README.md). Keine Zugangsdaten ins Repo.
3. **Template ausprobieren:** Erst in einem Wegwerfprojekt die OpenCode-Dateien nach [Quickstart](Template/docs/QUICKSTART.md) übernehmen. Bei bestehendem Projekt die Dateien gegen die vorhandenen Regeln zusammenführen, nicht überschreiben.
4. **Einen Schritt ausprobieren:** Mit `/arbeit-status` starten. Ein Planentwurf aus `/arbeit-plan` ist noch kein Auftrag zur Änderung. Mit `/arbeit-step T-001` Scope und Prüfkriterium lesend anzeigen lassen. Erst danach als Mensch bewusst `/arbeit-ausfuehren T-001` eingeben; passende Schreibanfragen einzeln bestätigen.
5. **Nachweis ansehen:** Diff und tatsächliche Tests prüfen; nach einem Schritt STOP. Ein Neustart orientiert sich an Git und den Projektdateien, nicht am alten Chat. Commit und Merge bleiben menschliche Entscheidungen.

## Was finde ich wo?

| Ziel | Direkter Einstieg |
|---|---|
| Architektur, Trade-offs und Praxis | [Deutsches Buch](Buch/INHALT.md) · [Englische Buchfassung](Book_EN/CONTENTS.md) |
| Technische Entscheidungen und Vergleich | [Architekturbericht V1 → V2](ARCHITEKTURBERICHT-V1-V2.md) |
| Dateien übernehmen | [Template](Template/README.md) · [Quickstart](Template/docs/QUICKSTART.md) |
| Rollen und Bedienung | [Agenten](Template/.opencode/agents/) · [Commands](Template/.opencode/commands/) · [Skills](Template/.opencode/skills/) · [Rollenübersicht](Template/docs/AGENTEN-PLAN.md) |
| Konfiguration und Grenzen | [V2-Projektpolicy](Template/opencode.json) · [Provider-Profile](Template/config/README.md) · [Permissions](Template/docs/PermissionTools.md) |
| Workflow und Zustand | [Datei-Referenz](Template/docs/DATEI-REFERENZ.md) · [Spec → Plan → Step](Template/docs/WORKFLOW.md) · [Wiederaufnahme](Template/docs/CONTEXT-RESET.md) |
| Praktische Bausteine | [Beispiele](Template/examples/README.md) · [manuell nutzbare Skripte](Template/scripts/README.md) |
| Prüfen und migrieren | [Prüfskript](tools/check.py) · [Prüfprotokoll](MODERNISIERUNG.md) · [Migration von der älteren Vorlage](Template/docs/MODERNISIERUNG.md) |

Optionale Beispiele und Integrationen sind kein Teil des Pflicht-Setups. Ein kompatibler Chat-Endpunkt ist noch kein Nachweis für Tool Calling oder den Freigabeablauf. Für kleine lokale Modelle scoped arbeiten und die Kombination aus Modell, Provider und Workflow mit dem [Abnahmelabor](Buch/24-labor-und-technische-abnahme.md) prüfen.

## Englische Buchfassung

Die [englische Ausgabe](Book_EN/CONTENTS.md) enthält den [vollständigen Ablauf](Book_EN/20-complete-workflow.md) und das [Abnahmelabor](Book_EN/24-lab-and-technical-acceptance.md) auf Englisch. Sie erklärt dasselbe deutschsprachige Template und behält die tatsächlichen Command- und Dateinamen bei.

[MIT-Lizenz](LICENSE)
