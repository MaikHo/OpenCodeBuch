# 3. OpenCode einrichten

1. Die [Release-Artefakte](https://github.com/anomalyco/opencode/releases/tag/v2.4.4) oder die [Installationsdokumentation](https://opencode.ai/docs/) prüfen. Mit `opencode --version` sicherstellen, dass wirklich V2 startet.
2. In einem Wegwerfprojekt die Projektdateien übernehmen. Eine vorhandene globale V1-Konfiguration sichern; V1 und V2 verwenden laut [Migrationsanleitung](https://opencode.ai/docs/migrate-v1/) dieselben Konfigurationsorte. Nicht auf eine V2-Datei zeigen lassen, wenn weiterhin V1 verwendet wird.
3. `opencode` im Projekt starten. Ein Modell wählen, `projekt-plan` als aktive Rolle kontrollieren und `/arbeit-status` ausprobieren.
4. Eine neue Session im gleichen Verzeichnis öffnen. Prüfen, ob der Stand aus `.project/work.md` statt aus altem Chat rekonstruiert wird.

## Welche Konfiguration gehört wohin?

Die Projektdatei `opencode.json` enthält gemeinsam nachvollziehbare Regeln. Persönliche Provider- und Modellwahl gehören in eigene Einstellungen; verwaltete Regeln haben höhere Priorität. OpenCode führt Einstellungen aus mehreren Quellen zusammen. Deshalb ist die Versionierung des Projekts notwendig, aber keine Garantie für identisches Verhalten auf jedem Rechner. Entscheidend ist der Test der **effektiven** Konfiguration. Siehe [Konfigurationsreihenfolge](https://opencode.ai/docs/config/).

## Installation ist nicht gleich Konfiguration

Stimmen Versionsnummer und erwarteter Client nicht, suche zuerst nach einer zweiten Installation im Pfad. Die V1- und V2-CLI heißen beide `opencode`, haben aber unterschiedliche native Konfigurationsformen und Plugin-Verträge. Anbieterzugang und Projektberechtigungen nicht gemeinsam migrieren: Erst eine isolierte Installation mit Wegwerfprojekt prüfen, dann eigene Konfigurationsschichten gezielt vergleichen.

Die V2-Konfiguration wird aus persönlichen, projektbezogenen und gegebenenfalls verwalteten Quellen gebildet. Eine Repository-Datei allein beweist weder einen effektiven Denial noch, dass im Benutzerprofil keine externen Integrationen aktiv sind. `opencode debug config` zeigt beteiligte Konfigurationsquellen; `opencode debug agents` zeigt wirksame Rollen. Diese Ausgaben nur lokal prüfen und keine Geheimnisse oder privaten Pfade ungeprüft veröffentlichen. Danach Rolle, Command und einen erlaubten harmlosen Read praktisch prüfen. Quellen: [V2-Konfiguration](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/config.mdx), [V1-Migration](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/migrate-v1.mdx).

### Wenn der Einstieg anders ausgeht

| Beobachtung | Nächster Schritt |
|---|---|
| `opencode --version` zeigt den falschen Stand | Zuerst klären, welches Binary dein Terminal aufruft; nicht an Projekt-Permissions drehen. |
| `/models` bleibt leer | Provider separat prüfen. Bei einem lokalen Server erst dessen Erkennung prüfen, nicht still einen Cloud-Anbieter wechseln. |
| `/arbeit-status` fehlt oder zeigt eine unerwartete Rolle | Arbeitsverzeichnis, Name der Command-Datei und geladene Projektkonfiguration prüfen; den Fehler nicht durch eine globale Kopie kaschieren. |
| In einer neuen Session fehlt der letzte Stand | Arbeitsakte und tatsächlichen Git-Stand vergleichen; ein alter Chat ist höchstens ein Hinweis. |

Die lesende Probe bescheinigt keinen freigegebenen Schreibweg. Den interaktiven Ablauf separat nach [Kapitel 15](15-governance-und-permissions.md) abnehmen.
