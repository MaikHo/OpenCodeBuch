# Workflow: nachvollziehbar statt autonom

```text
Auftrag → Befund → akzeptierte Spec und Plan → genau ein freigegebener Step
       → tatsächliche Verifikation → Ergebnis im Arbeitsstand → STOP
```

## Planen

Ein kleiner Fix braucht keine separate Spezifikationsdatei. Ziel, Nicht-Ziel, erlaubte Pfade, Akzeptanz und Prüfung gehören in `.project/work.md`. Bei einem größeren Vorhaben mehrere unabhängige Schritte und Risiken notieren; nimm nur einen davon in Arbeit. `/arbeit-plan` liefert einen Vorschlag; der Mensch schreibt den akzeptierten Plan in die Arbeitsakte.

## Ausführen

`/arbeit-step <ID>` liest Auftrag, Git-Stand und die passende Zeile. Falls der erwartete Kontext fehlt, der Branch abweicht oder sich fachliche Annahmen geändert haben, anhalten. Nach expliziter Freigabe nur den genannten Umfang bearbeiten. Eine Tool-Freigabe autorisiert eine konkrete Operation, nicht den Rest der Aufgabe. Ein fehlgeschlagener Test bleibt fehlgeschlagen, statt stillschweigend die Akzeptanzkriterien zu ändern.

## Abschließen

Verifikation mit Kommando oder Prüfmethode, Ergebnis und ggf. Exitcode dokumentieren. Unausgeführt heißt `not run`, nicht „vermutlich grün“. `/arbeit-review` vergleicht Anforderungen, Änderungen und Nachweise. Die lesende Rolle soll keine Reparatur einschleusen. Der Mensch entscheidet über Commit, Push und Integration. Bei Konflikten oder Testfehlern Blocker dokumentieren und **STOP**.

## Wo liegt die Wahrheit?

Git zeigt den tatsächlichen Code-Stand. `.project/context.md` hält nur stabile Regeln und Quellen fest. `.project/work.md` ist die führende Arbeitsakte. Ein Chat, Todo oder Compaction-Summary kann Kontext liefern, ist aber keine Freigabe oder dauerhafte Zustandsquelle.
