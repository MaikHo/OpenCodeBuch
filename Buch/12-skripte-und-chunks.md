# 12. Skripte und Chunks – das LLM muss nicht alles selbst machen

Ein Shell- oder Python-Programm ist sinnvoll, wenn es eine klar definierte, wiederholbare Transformation schneller und zuverlässiger erledigt als ein Modell. Beispiele: Sortierung, Inventar, Größenlimits, reproduzierbare Testdaten oder Dateivergleich. Es ist nicht sinnvoll, mehrere Workflow-Dateien nur deshalb zu erzeugen, damit ein Agent sie später synchronisieren muss.

## Chunks mit nachvollziehbarer Herkunft

Dateien nach fachlichen Grenzen aufteilen; Dateipfad, Abschnitt und gegebenenfalls Commit pro Chunk erhalten. Das Modell verarbeitet nur die benötigte Einheit. Ein abschließender deterministischer Prüfer vergleicht Anzahl, erwartete Pfade und Fehlerstatus. Ausweise für fehlende Chunks sind besser als ein erfundenes „vollständig“.

Die [optionalen Beispiele](../Template/examples/README.md) zeigen Aufgaben mit echtem Nutzen für die Zerlegung. Sie sind weder Startvoraussetzung noch automatisch ausgeführte Bestandteile. Vor Skripten Abhängigkeiten, Lizenz, Schreibpfade und erwartete Ergebnisse kontrollieren. Für Werkzeuge jenseits der Projekt-Shell siehe [Kapitel 23](23-tools-mcp-plugins.md).
