# Große Texte kontrolliert verarbeiten

Optionales Beispiel zum Buchkapitel 12. Shell, `split` und `mktemp` genügen; OpenCode verteilt keine Arbeit automatisch. Aus diesem Verzeichnis starten:

```sh
WORK_DIR=work/lauf-001 LINES_PER_CHUNK=80 sh scripts/prepare.sh input/source.txt
# Für jede Datei in work/lauf-001/chunks/ genau ein Ergebnis
# unter work/lauf-001/results/<Chunkname>.md erzeugen.
WORK_DIR=work/lauf-001 OUTPUT_FILE=output/lauf-001.md sh scripts/validate.sh
```

Der Laufordner muss neu sein. Bei geänderter Eingabe einen neuen Lauf wählen, damit alte Ergebnisse nicht als aktuelle gelten. Validierung verlangt einen nicht leeren Befund pro erwarteten Chunk; Dateien ohne passenden Chunk werden nicht übernommen. Die Ausgabe wird erst nach Vollständigkeitsprüfung ersetzt. Damit ist strukturelle Vollständigkeit geprüft, nicht die fachliche Richtigkeit: Stichproben mit Quellenstellen bleiben nötig.

Das [erweiterte OCR-/Präsentationsbeispiel](full-example/README.md) ist davon unabhängig und benötigt zusätzliche Programme. Es ist kein Teil des Template-Quickstarts.
