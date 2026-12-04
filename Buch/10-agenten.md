# 10. Agenten – klare Rollen und Rechte

Primäre Agenten sind Rollen für die laufende Arbeit; Subagenten trennen bei Bedarf eine Teilaufgabe vom Hauptkontext. Sie sind keine implizite Sicherheitsgrenze. Ein Subagent braucht eine eigene Rechteprüfung und darf keine Autorisierung aus der delegierten Aufgabenbeschreibung ableiten.

| Rolle | Zweck |
|---|---|
| `projekt-plan` | Standardrolle. Projektinformationen lesen, Spec und Plan vorschlagen. |
| `projekt-step` | Genau einen freigegebenen Step bearbeiten und prüfen; mutierende Werkzeuge nicht pauschal erlauben. |
| `projekt-review` | Optionaler lesender Review-Subagent. Ergebnisse an den Aufrufer liefern, keinen Patch schreiben. |

Delegation bleibt bewusst optional. Erst dann getrennte Rollen verwenden, wenn Rechte, Kontext oder Resultat tatsächlich verschieden sein müssen. C#-/C++-Wissen ist als kurze Projektregel oft besser aufgehoben als in zwei Rollenfamilien mit demselben Workflow. Rollen nicht fest an ein Modell binden, solange die Aufgabe keinen nachweisbaren Grund dafür liefert.

**Probe:** Eine harmlose Testdatei in einem Wegwerfprojekt erstellen und prüfen, dass die Plan-Rolle einen Schreibwunsch nicht ausführt. Außerdem Wahl, Rechte und Artefakte des Review-Subagenten separat prüfen. [Agent-Metadaten](https://opencode.ai/docs/agents/) unterscheiden beispielsweise `mode: primary` und `mode: subagent`.
