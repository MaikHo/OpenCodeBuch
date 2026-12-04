# OpenCode-Template: kontrollierte Kleinschritte

Für **OpenCode v2.4.4**. Kein bestimmtes Modell, kein Buildsystem, keine Plugin-Installation und kein MCP-Server sind Teil des Kerns.

1. [Template übernehmen und effektive Konfiguration prüfen](docs/QUICKSTART.md).
2. Lokales Modell oder Cloud-Provider [bewusst wählen](config/README.md).
3. Mit `/arbeit-status` starten. Neue Aufgabe mit `/arbeit-plan` eingrenzen.
4. Den geprüften Vorschlag in `.project/work.md` festhalten. `/arbeit-step T-001` bereitet nur den benannten Schritt vor; bestätige ihn danach ausdrücklich in der aktuellen Session.
5. Diff und tatsächlich ausgeführte Verifikation prüfen, dann selbst committen oder korrigieren. Vor dem nächsten Schritt: **STOP**.

| Wer / was | Zweck |
|---|---|
| `projekt-plan` | Standardrolle; untersucht und schlägt vor, ohne Schreib- und Shell-Werkzeuge |
| `projekt-step` | Ausführung eines freigegebenen Schritts; Tool-Freigaben bleiben getrennt |
| `projekt-review` | Optionale lesende Rolle; kein automatischer Agentenschwarm |
| `AGENTS.md` | Kurze, dauerhafte Projektregeln |
| `.project/context.md` | Stabiles fachliches und technisches Wissen |
| `.project/work.md` | Auftrag, akzeptierter Plan, Schrittstatus und Evidenz |
| `opencode.json` | Projektweite V2-Permissions und Standardrolle |

Weitere Details: [Workflow](docs/WORKFLOW.md), [Permissions](docs/PermissionTools.md), [Benutzerhandbuch](docs/BENUTZERHANDBUCH.md), [Datei-Referenz](docs/DATEI-REFERENZ.md). Die [optionalen Beispiele](examples/README.md) und [Hilfsskripte](scripts/README.md) werden nicht vom Kern geladen oder ausgeführt.
