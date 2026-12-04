# 10. Agenten – klare Rollen und Rechte

Primäre Agenten sind Rollen für die laufende Arbeit; Subagenten trennen bei Bedarf eine Teilaufgabe vom Hauptkontext. Sie sind keine implizite Sicherheitsgrenze. Ein Subagent braucht eine eigene Rechteprüfung und darf keine Autorisierung aus der delegierten Aufgabenbeschreibung ableiten.

| Rolle | Zweck |
|---|---|
| `projekt-plan` | Standardrolle. Projektinformationen lesen, Spec und Plan vorschlagen. |
| `projekt-step` | Genau einen freigegebenen Step bearbeiten; Edit nach Einzelentscheidung, Shell und Arbeitsakte gesperrt. |
| `projekt-review` | Optionaler lesender Review-Subagent. Ergebnisse an den Aufrufer liefern, keinen Patch schreiben. |

Delegation bleibt bewusst optional. Erst dann getrennte Rollen verwenden, wenn Rechte, Kontext oder Resultat tatsächlich verschieden sein müssen. C#-/C++-Wissen ist als kurze Projektregel oft besser aufgehoben als in zwei Rollenfamilien mit demselben Workflow. Rollen nicht fest an ein Modell binden, solange die Aufgabe keinen nachweisbaren Grund dafür liefert.

**Probe:** Eine harmlose Testdatei in einem Wegwerfprojekt erstellen und prüfen, dass die Plan-Rolle einen Schreibwunsch nicht ausführt. Außerdem Wahl, Rechte und Artefakte des Review-Subagenten separat prüfen. [Agent-Metadaten](https://opencode.ai/docs/agents/) unterscheiden beispielsweise `mode: primary` und `mode: subagent`.

## Expliziter Review ist keine automatische Delegation

OpenCode trennt den **Benutzer-Command** vom **modellseitigen Tool**. Im Template startet `/arbeit-review` mit `subagent: true` eine Kind-Session als `projekt-review` und meldet das Ergebnis an die unveränderte Hauptrolle zurück. Das Modell kann mit dem gesperrten `subagent`-Tool keinen weiteren Agenten aufrufen. Deshalb braucht der Review-Command keine allgemeine Erlaubnis für Delegation. Eigene Rollenregeln ersetzen keine Prüfung globaler Einstellungen, absichtlich gesetzter Session-Overrides (die ein Child erben kann) oder vertrauenswürdiger Host-Commands.

**Synthetisches Beispiel:** Lege in einem Wegwerfprojekt `evidence/change.diff` und `evidence/verification.txt` an. Notiere in letzterer Datei geprüften Commit, tatsächlich ausgeführten Befehl, Exitcode und offene Prüfpunkte. Mit `/arbeit-review T-001; prüfe evidence/change.diff und evidence/verification.txt` prüft der Reviewer die übergebene Evidenz. Bereinige reale Ausschnitte vor Übergabe und prüfe staged, unstaged und neue Dateien getrennt. Der Reviewer hat keine Shell zur eigenen Diff-Ermittlung; fehlende Nachweise sind keine bestandenen Tests.

**Ausgeführt:** Die [Laufzeit-Fixture](../maintainer/audit-11-review.md) hat mit echter OpenCode-2.4.4-CLI den Slash-Command-Backendpfad, zwei native Lesezugriffe und die Ergebnisrückgabe überprüft. Im selben Aufbau waren Edit und weitere modellseitige Delegation nicht verfügbar. Kein Live-Modell und keine TUI-Darstellung geprüft. Die Befunde sind ein Review, keine Freigabe für Änderungen.
