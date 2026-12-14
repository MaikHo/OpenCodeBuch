# Kontrollpunkt ohne zweite Zustandsdatenbank

Der Kontrollpunkt steht als kurzer Abschlussbeleg in `.project/work.md` und bleibt über Git nachvollziehbar: Schritt-ID, Status, Pfade, tatsächlich ausgeführte Prüfung und Ergebnis, offene Risiken. Kein paralleles YAML und keine automatisch generierte Kopie für die Wiederaufnahme.

Beispiel: `T-002 = blocked`. `dotnet test` lief mit Exitcode 1, fehlende Testabhängigkeit; kein erfolgreiches Ergebnis dokumentieren. Nach Nachinstallation durch den Menschen muss die Prüfung tatsächlich wiederholt werden. Ein möglicher nächster Schritt wird notiert, aber nicht gestartet.

Siehe [Workflow](WORKFLOW.md) und [Neustart ohne Chatverlauf](CONTEXT-RESET.md).
