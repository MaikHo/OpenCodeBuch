# 10. Agenten – klare Rollen und Rechte

Primäre Agenten sind Rollen für die laufende Arbeit; Subagenten trennen bei Bedarf eine Teilaufgabe vom Hauptkontext. Sie sind keine implizite Sicherheitsgrenze. Ein Subagent braucht eine eigene Rechteprüfung und darf keine Autorisierung aus der delegierten Aufgabenbeschreibung ableiten.

| Rolle | Zweck |
|---|---|
| `projekt-plan` | Standardrolle. Projektinformationen lesen, Spec und Plan vorschlagen. |
| `projekt-step` | Genau einen freigegebenen Step bearbeiten; Edit nach Einzelentscheidung, Shell und Arbeitsakte gesperrt. |
| `projekt-review` | Optionaler lesender Review-Subagent. Ergebnisse an den Aufrufer liefern, keinen Patch schreiben. |

Delegation bleibt bewusst optional. Erst dann getrennte Rollen verwenden, wenn Rechte, Kontext oder Resultat tatsächlich verschieden sein müssen. C#-/C++-Wissen ist als kurze Projektregel oft besser aufgehoben als in zwei Rollenfamilien mit demselben Workflow. Rollen nicht fest an ein Modell binden, solange die Aufgabe keinen nachweisbaren Grund dafür liefert.

**Probe:** Eine harmlose Testdatei in einem Wegwerfprojekt erstellen und prüfen, dass die Plan-Rolle einen Schreibwunsch nicht ausführt. Außerdem Wahl, Rechte und Artefakte des Review-Subagenten separat prüfen. [Agent-Metadaten](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/agents.mdx) unterscheiden beispielsweise `mode: primary` und `mode: subagent`.

## Expliziter Review ist keine automatische Delegation

OpenCode trennt den **Benutzer-Command** vom **modellseitigen Tool**. Im Template startet `/arbeit-review` mit `subagent: true` eine Kind-Session als `projekt-review` und meldet das Ergebnis an die unveränderte Hauptrolle zurück. Das Modell kann mit dem gesperrten `subagent`-Tool keinen weiteren Agenten aufrufen. Deshalb braucht der Review-Command keine allgemeine Erlaubnis für Delegation. Eigene Rollenregeln ersetzen keine Prüfung globaler Einstellungen, absichtlich gesetzter Session-Overrides (die ein Child erben kann) oder vertrauenswürdiger Host-Commands.

**Synthetisches Beispiel:** Lege in einem Wegwerfprojekt `evidence/change.diff` und `evidence/verification.txt` an. Notiere in letzterer Datei geprüften Commit, tatsächlich ausgeführten Befehl, Exitcode und offene Prüfpunkte. Mit `/arbeit-review T-001; prüfe evidence/change.diff und evidence/verification.txt` prüft der Reviewer die übergebene Evidenz. Bereinige reale Ausschnitte vor Übergabe und prüfe staged, unstaged und neue Dateien getrennt. Der Reviewer hat keine Shell zur eigenen Diff-Ermittlung; fehlende Nachweise sind keine bestandenen Tests.

**Ausgeführt:** Die [Laufzeit-Fixture](../maintainer/audit-11-review.md) hat mit echter OpenCode-2.4.4-CLI den Slash-Command-Backendpfad, zwei native Lesezugriffe und die Ergebnisrückgabe überprüft. Im selben Aufbau waren Edit und weitere modellseitige Delegation nicht verfügbar. Kein Live-Modell und keine TUI-Darstellung geprüft. Die Befunde sind ein Review, keine Freigabe für Änderungen.

## Wann sich eine eigene Rolle lohnt

Früher durften Code-Agenten `.project/` nicht schreiben und der Syncer nur dort. Die Kernvorlage behält das wichtige Prinzip bei, nicht den alten Synchronisationsapparat: Der Mensch führt die Akte, und `projekt-step` darf sie nicht editieren. Die optionale [Rolle `projekt-statuspflege`](../Template/examples/state-writer/README.md) ergänzt einen bestätigten Nachweis nur in `.project/work.md` nach einer eigenen Dateifreigabe; Status und Freigabe bleiben menschliche Entscheidungen. Für den Ledger-Modus ist sie nicht vorgesehen. Ihre geprüfte Dateigrenze ist ein konkreter Grund für eine eigene Rolle, anders als bloß abweichender Sprachstil oder ein anderer Fachwortschatz. Die [Rollenmatrix](../maintainer/audit-03-agenten.md) zeigt auch die Verluste: Der neue Review hat keine Shell zur Git-Inspektion; Domänenrubriken werden separat geladen.

In [OpenCode v2.4.4](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/agents.mdx) erbt ein Subagent ohne festgelegtes Modell das Modell der Elternsession. Die bloße Auswahl einer primären Rolle wechselt das laufende Session-Modell nicht; ein eigener Modell-Override in einem Command ist eine getrennte Einstellung. Prüfe Rollenwahl, Tools, Sicht auf Artefakte und tatsächlich verwendetes Modell getrennt: Keine dieser Eigenschaften folgt automatisch aus den anderen.
