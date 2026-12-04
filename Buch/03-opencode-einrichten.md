# 3. OpenCode einrichten

1. Die [Release-Artefakte](https://github.com/anomalyco/opencode/releases/tag/v2.4.4) oder die [Installationsdokumentation](https://opencode.ai/docs/) prüfen. Mit `opencode --version` sicherstellen, dass wirklich V2 startet.
2. In einem Wegwerfprojekt die Projektdateien übernehmen. Eine vorhandene globale V1-Konfiguration sichern; V1 und V2 verwenden laut [Migrationsanleitung](https://opencode.ai/docs/migrate-v1/) dieselben Konfigurationsorte. Nicht auf eine V2-Datei zeigen lassen, wenn weiterhin V1 verwendet wird.
3. `opencode` im Projekt starten. Ein Modell wählen, `projekt-plan` als aktive Rolle kontrollieren und `/arbeit-status` ausprobieren.
4. Eine neue Session im gleichen Verzeichnis öffnen. Prüfen, ob der Stand aus `.project/work.md` statt aus altem Chat rekonstruiert wird.

## Welche Konfiguration gehört wohin?

Die Projektdatei `opencode.json` enthält gemeinsam nachvollziehbare Regeln. Persönliche Provider- und Modellwahl gehören in eigene Einstellungen; verwaltete Regeln haben höhere Priorität. OpenCode führt Einstellungen aus mehreren Quellen zusammen. Deshalb ist die Versionierung des Projekts notwendig, aber keine Garantie für identisches Verhalten auf jedem Rechner. Entscheidend ist der Test der **effektiven** Konfiguration. Siehe [Konfigurationsreihenfolge](https://opencode.ai/docs/config/).
