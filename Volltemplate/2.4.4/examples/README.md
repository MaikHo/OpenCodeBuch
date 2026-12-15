# Optionale Praxisbeispiele

- [Text in Chunks verarbeiten](chunked-processing/README.md): deterministisch teilen, Teilergebnisse ablegen, erwartete Liste prüfen und zusammenführen.
- [OCR-/Präsentationsbeispiel](chunked-processing/full-example/README.md): optionaler formatbezogener Altbestand, getrennte Abhängigkeiten und Eingaben erforderlich.
- [Wissenssynthese](knowledge-synthesis-workflow/README.md): optionale Skills für Quelleneingang, je ein Thema und Abschlussprüfung. Vor Übernahme bewusst prüfen, nicht stillschweigend in das Kern-Template kopieren.

Die nachfolgend genannten Zusatzbeispiele sind nicht standardmäßig aktiv. Eine Ausnahme sind die **aktiven Kopien** der [SQLite-Komponenten](task-admin/README.md) im Projektordner; die Referenzkopie unter `examples/task-admin/overlay/` wird nicht zusätzlich installiert. Beispiele nur mit Testmaterial ausprobieren; [Testgrenzen](../PRUEFUNG.md) beachten.

- [Optionale Fach-Skills](specialist-skills/README.md): Architekturbelege, .NET-Review, Verifikation und Dokumentationsabgleich mit kontrollierter Installation.
- [Manuelles JSON-Aufgabenbuch](task-ledger/README.md): optionaler, manuell bedienter Aufgabenbestand; kein zweiter Status neben der Arbeitsakte und keine automatische Freigabe.
- [Ticket-Entwürfe und Dublettenprüfung](ticket-intake/README.md): optionaler lesender Skill und lokaler Trockenlauf vor bewusstem Ledger-Import; externe Tracker nur als Referenz.
- [Optionale Rolle für Statuspflege](state-writer/README.md): nur ein möglicher Schreibpfad für das Work.md-Modell; das Ledger nutzt diese Rolle nicht.
- [Deterministische Step-Vorschau](step-preview/README.md): die genaue Scope- und Prüfzeile aus der Arbeitsakte lesen, ohne sie vom Modell umformulieren zu lassen.
