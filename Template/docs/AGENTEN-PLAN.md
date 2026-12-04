# Rollen und Commands

| Rolle | Einstieg |
|---|---|
| `projekt-plan` | Standard für Befund, Plan und Status |
| `projekt-step` | `/arbeit-ausfuehren <ID>` nach lesender Vorschau mit `/arbeit-step <ID>`; nur passende Einzelfreigaben für Edit |
| `projekt-review` | Optionale lesende Unterrolle für bewusst getrennte Begutachtung |

`/arbeit-plan` und `/arbeit-status` sind unterschiedliche Ansichten derselben Daten: Vorschlag vs. Ist-Stand. `/arbeit-review` fordert einen evidenzbasierten Review ohne Reparatur an. Commands sind native Prompt-Einstiege, kein Scheduler und keine eigenständige Autorisierung. Ein Command mit festem Primary Agent kann die aktive Rolle wechseln. Für neue Aufträge die Rolle bewusst auswählen oder neu starten.

Ohne aktiven Step: `/repo-inventory [Scope]` erstellt eine lesende Bestandsaufnahme mit Dateibelegen; `/readme-draft [Zielgruppe]` liefert nur einen Entwurf. Beide verwenden `projekt-plan`, keine Shell-Vorverarbeitung und keinen automatischen Schreibpfad. `/arbeit-status` dagegen liest vorhandenen Arbeitsstand; ein unbekanntes Repo muss nicht künstlich als aktiver Task eingetragen werden.

Die Rollen unterscheiden Befugnisse und Aufgabe statt Programmiersprachen. Lege .NET- oder C++-Regeln ins Zielprojekt, nicht als Kopie eines kompletten Workflows in jede Rolle. Siehe [Permissions](PermissionTools.md) und [Datei-Referenz](DATEI-REFERENZ.md).

## Lesende Spezialaufgaben

| Command | Einsatz | Grenze |
|---|---|---|
| `/analyze [Frage und Scope]` | Gezielte Bestandserkundung mit priorisierten Befunden | Keine Auftragsaktivierung; ohne eingrenzbare Frage erst klären. |
| `/bug-dataflow [Symptom]` | Belegter Pfad vom Eingabepunkt bis zur Abweichung | Keine Ausführung oder automatische Reparatur. |
| `/project-context [Scope]` | Belegte Aktualisierungsvorschläge für stabilen Kontext | Nutzer übernimmt; keine Arbeitsstands-Synchronisation. |
| `/git-checkpoint [Evidenz]` | Staged-/unstaged-/untracked-Nachweise beurteilen | Eingereichte Evidenz prüfen, nicht selber Git ausführen. |
| `/arbeit-abschluss [Auftrag]` | Akzeptanz und Zeugen für einen möglichen Abschluss abgleichen | Schreibt oder archiviert nichts; bewusster Menschenentscheid, kein Folgeschritt. |
