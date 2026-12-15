# REQ-CSV-004 — synthetischer Importauftrag, Revision demo-r1

Ein fiktiver CSV-Import soll ungültige Daten rechtzeitig zurückweisen und eine nachvollziehbare Diagnose ohne Rohdaten liefern. Bestehende externe API und Datenbank bleiben unverändert.

## Kopf prüfen {#header}

Fehlende oder doppelte Pflichtspalten werden beim Eingang abgewiesen. Vor dem Schreiben von Importdaten prüfen.

## Kontrollierte Diagnose {#diagnostics}

Zeilennummer und Fehlercode melden; die Eingabe nicht ausgeben. Die Diagnose muss den geprüften Eingang nutzen, nicht erneut unvalidierte Spalten lesen.

## Kleinster Wiederholungstest {#regression}

Die Varianten „gültig“, „Pflichtspalte fehlt“ und „Pflichtspalte doppelt“ unter einem isolierten Stub-Speicher vergleichen. Ungültige Eingaben verändern den Speicher nicht, die Fehlermeldung enthält keine Rohdaten.

Alle Angaben sind Testmaterial, keine Meldung über einen tatsächlich laufenden Dienst.
