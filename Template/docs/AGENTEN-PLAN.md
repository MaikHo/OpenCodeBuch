# Rollen und Slash-Befehle

| Rolle | Einstieg |
|---|---|
| `projekt-plan` | Standard für Befund, Plan und Status |
| `projekt-step` | `/arbeit-ausfuehren <ID>` nach lesender Vorschau mit `/arbeit-step <ID>`; nur passende Einzelfreigaben für Dateibearbeitung |
| `projekt-review` | Optionale lesende Unterrolle für bewusst getrennte Begutachtung |

`/arbeit-plan` und `/arbeit-status` sind unterschiedliche Ansichten derselben Daten: Vorschlag gegenüber Ist-Stand. `/arbeit-review` fordert einen beleggestützte Prüfung ohne Reparatur an. Slash-Befehle sind vordefinierte Eingaben, keine Aufgabenplanung und keine eigenständige Autorisierung. Ein Befehl mit festem Hauptagenten kann die aktive Rolle wechseln. Für neue Aufträge die Rolle bewusst auswählen oder eine neue Sitzung starten.

Ohne aktiven Step: `/repo-inventory [Umfang]` erstellt eine lesende Bestandsaufnahme mit Dateibelegen; `/readme-draft [Zielgruppe]` liefert nur einen Entwurf. Beide verwenden `projekt-plan`, keine Shell-Blöcke in ihren Vorlagen und keinen automatischen Schreibpfad. `/arbeit-status` dagegen liest vorhandenen Arbeitsstand; ein unbekanntes Repo muss nicht künstlich als aktiver Auftrag eingetragen werden.

Die Rollen unterscheiden Befugnisse und Aufgabe statt Programmiersprachen. Lege .NET- oder C++-Regeln ins Zielprojekt, nicht als Kopie eines kompletten Workflows in jede Rolle. Siehe [Berechtigungen](PermissionTools.md) und [Datei-Referenz](DATEI-REFERENZ.md).

## Lesende Spezialaufgaben

| Slash-Befehl | Einsatz | Grenze |
|---|---|---|
| `/analyze [Frage und Umfang]` | Gezielte Bestandserkundung mit priorisierten Befunden | Keine Auftragsaktivierung; ohne eingrenzbare Frage erst klären. |
| `/bug-dataflow [Symptom]` | Belegter Pfad vom Eingabepunkt bis zur Abweichung | Keine Ausführung oder automatische Reparatur. |
| `/project-context [Umfang]` | Belegte Aktualisierungsvorschläge für stabilen Kontext | Die Übernahme liegt beim Menschen; der laufende Arbeitsstand bleibt unberührt. |
| `/git-checkpoint [Nachweis]` | Nachweise aus dem Git-Index, dem Arbeitsverzeichnis und für unversionierte Dateien beurteilen | Eingereichte Nachweise prüfen, nicht selber Git ausführen. |
| `/arbeit-abschluss [Auftrag]` | Akzeptanzkriterien und Prüfnachweise für einen möglichen Abschluss abgleichen | Schreibt oder archiviert nichts; bewusste menschliche Entscheidung, kein Folgeschritt. |

## Konkrete Verwendung

- In einem C#-Repo zuerst beispielsweise `/repo-inventory modules/catalog` aufrufen. Der Befund nennt tatsächliche Projekt- und Einstiegspfadbelege, keine vermeintlich ausgeführten Builds.
- Bei einer falschen Anzeige im Zähler zuerst den genau eingegrenzten Befund nennen. `/bug-dataflow` verfolgt Eingabe, Übergang und Ausgabe, ohne den Fehler ungefragt zu beheben. Fehlende Laufzeitbelege getrennt aufführen.
- Für `/git-checkpoint T-010` die passenden Git- und Prüfnachweise bereinigt in separater Nachricht bzw. Datei bereitstellen. Fehlt der Diff, bleibt er offen. Der geprüfte Befehl wechselt aus einer bereits aktiven Schreibrolle zurück zu `projekt-plan`.

[Reproduzierte Lesepfade und Grenzen](../../maintainer/command-06-fixture-results.md) · [vollständiger Vergleich zu den alten Slash-Befehlen](../../maintainer/audit-06-commands.md). Slash-Argumente selbst formulieren; [keine Fremdtexte in der Befehlszeile](PermissionTools.md#slash-eingabe-ist-kein-kanal-für-fremdtexte).
