# 12. Skripte und Chunks – das LLM muss nicht alles selbst machen

Ein Shell- oder Python-Programm ist sinnvoll, wenn es eine klar definierte, wiederholbare Transformation schneller und zuverlässiger erledigt als ein Modell. Beispiele: Sortierung, Inventar, Größenlimits, reproduzierbare Testdaten oder Dateivergleich. Es ist nicht sinnvoll, mehrere Workflow-Dateien nur deshalb zu erzeugen, damit ein Agent sie später synchronisieren muss.

## Chunks mit nachvollziehbarer Herkunft

Dateien nach fachlichen Grenzen aufteilen; Dateipfad, Abschnitt und gegebenenfalls Commit pro Chunk erhalten. Das Modell verarbeitet nur die benötigte Einheit. Ein abschließender deterministischer Prüfer vergleicht Anzahl, erwartete Pfade und Fehlerstatus. Ausweise für fehlende Chunks sind besser als ein erfundenes „vollständig“.

Die [optionalen Beispiele](../Template/examples/README.md) zeigen Aufgaben mit echtem Nutzen für die Zerlegung. Sie sind weder Startvoraussetzung noch automatisch ausgeführte Bestandteile. Vor Skripten Abhängigkeiten, Lizenz, Schreibpfade und erwartete Ergebnisse kontrollieren. Für Werkzeuge jenseits der Projekt-Shell siehe [Kapitel 23](23-tools-mcp-plugins.md).

## Erst filtern, dann interpretieren

Die [optionalen Skripte](../Template/scripts/README.md) übernehmen Inventur und Logfilterung vor der Modellarbeit. Der Bash-Inventarhelfer zählt Endungen und zeigt große Dateien; die Batch-Variante zählt nur Dateien und ist **kein identischer Ersatz**. PowerShell ist eine Option für Windows-Projekte; Python eignet sich für strukturierte Filter und ein klar prüfbares Ausgabeformat. Wähle die vorhandene Runtime der Zielumgebung, nicht vier Implementierungen derselben Aufgabe. Ein ausgefiltertes Log bleibt möglicherweise sensibel: nur bereinigte Ausschnitte bereitstellen.

Das [einfache Chunk-Beispiel](../Template/examples/chunked-processing/README.md) zerlegt Text **nach Zeilenzahl**, nicht semantisch. Für eine fachliche Gliederung Abschnitte vorher auswählen oder ein Manifest mit Dateipfad, Abschnitt und Revision führen; das Beispiel erzeugt kein solches Manifest. Nutze einen frischen Laufordner pro Quellenstand. Verarbeite einen Chunk, lege genau sein Ergebnis ab und setze nach Unterbrechung an den fehlenden Ergebnissen desselben Laufs fort. Bei geänderter Quelle einen neuen Lauf beginnen. Der Validator erwartet pro vorhandener Chunkdatei eine gleichnamige, nicht leere Markdown-Ausgabe und übernimmt keine fremden Ergebnisdateien. Er prüft anhand des vorhandenen Chunk-Satzes, nicht gegen die unveränderte Originaldatei. Prüfe deshalb bei anspruchsvollen Durchläufen die erwarteten Chunks zusätzlich und lies fachliche Stichproben an der Quelle nach.

**Ausgeführt unter Linux:** Inventur einer Textdatei, Python-Filter mit einem synthetischen Warnhinweis und Chunk-Lauf mit drei Zeilen in zwei Chunks. Ein bereits vorhandener Laufordner und ein fehlendes Ergebnis wurden abgewiesen; erst nach vollständiger Ablage wurden beide passenden Ergebnisse zusammengeführt. PowerShell, Batch, das OCR-Beispiel und Modellqualität wurden hier nicht ausgeführt bzw. geprüft.
