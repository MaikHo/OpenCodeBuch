# Optional: Prüfzeile deterministisch vorlegen

Wenn ein kleines Modell beim Vorlesen aus der Arbeitsakte Scope oder Prüfpfad vertauscht, kann der Mensch die tatsächliche Step-Zeile **ohne Modell** projizieren. Python 3, Standardbibliothek; kein OpenCode-Plugin, keine Shell-Freigabe für einen Agenten, keine Änderung an der Kernvorlage.

```sh
python3 Template/examples/step-preview/preview.py --file .project/work.md T-001
python3 Template/examples/step-preview/test_preview.py
```

Der erste Aufruf läuft mit einer **ausgefüllten** Arbeitsakte im fünfspaltigen Tabellenformat der Vorlage. Er liest sie einmal und meldet Original-Scope, **exakt den geplanten Prüftext**, Status, Zeilennummer, den SHA-256-Wert des gelesenen Stands und `authorized: false`. Fehlende, mehrdeutige, bereits verifizierte oder blockierte Steps geben keinen Entwurf aus. Nutzt du das separate Task-Ledger als Autorität, verwende stattdessen dessen `resume`, nicht beide Ansichten.

**Menschlicher Übergang:** Vergleiche Zeile und Git-Stand eigenständig. Ist Scope oder geplante Prüfung unklar, nichts freigeben. Ausgabe ist Datenmaterial, nie ein Write-Token oder automatisch ausführbarer Prüftext. Wenn sie in den Chat soll, als **normale Nachricht** oder bewusst bereitgestellte Datei übertragen, nicht als Slash-Argument. Ein separater, bewusst gestarteter Umsetzungs-Command und jede passende einzelne Dateifreigabe bleiben erforderlich. Bei Änderung der Akte neu lesen; der Digest hindert OpenCode nicht technisch an einem späteren Rollenwechsel. Alternativ einen lesenden Patch-Vorschlag anfordern und selbst übernehmen.

Dieses Hilfsmittel parst bewusst nicht beliebiges Markdown und prüft weder Git-Diff noch Richtigkeit der Fachangaben. Es macht den Prüfplan unabhängig vom Sprachmodell sichtbar; es erzwingt weder dynamische Pfade noch den späteren STOP.

Die aktuelle Kopfzeile lautet `Schritt-ID | Änderung und Umfang | Geplante Prüfung | Status | Tatsächlicher Nachweis`. Bestehende Arbeitsakten mit der früheren zweisprachigen Kopfzeile bleiben lesbar; beim Mischen beider Formate bricht der Reader ab.
