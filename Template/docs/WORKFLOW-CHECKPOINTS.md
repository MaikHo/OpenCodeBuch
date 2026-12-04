# Checkpoint ohne zweite Zustandsdatenbank

Der Checkpoint steht als kurzer Abschlussbeleg in `.project/work.md` und wird durch Git historisiert: Schritt-ID, Status, Pfade, real ausgeführte Prüfung und Ergebnis, offene Risiken. Kein paralleles YAML und keine automatisch generierte Resume-Kopie.

Beispiel: `T-002 = blocked`. `dotnet test` lief mit Exitcode 1, fehlende Testabhängigkeit; kein erfolgreiches Ergebnis dokumentieren. Nach Nachinstallation durch den Menschen muss die Prüfung tatsächlich wiederholt werden. Ein möglicher nächster Schritt wird notiert, aber nicht gestartet.

Siehe [Workflow](WORKFLOW.md) und [Context-Reset](CONTEXT-RESET.md).
