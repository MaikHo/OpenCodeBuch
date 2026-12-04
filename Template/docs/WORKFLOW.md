# Workflow: nachvollziehbar statt autonom

```text
Auftrag → Befund → akzeptierte Spec und Plan → genau ein freigegebener Step
       → tatsächliche Verifikation → Ergebnis im Arbeitsstand → STOP
```

## Planen

Ein kleiner Fix braucht keine separate Spezifikationsdatei. Ziel, Nicht-Ziel, erlaubte Pfade, Akzeptanz und Prüfung gehören in `.project/work.md`. Bei einem größeren Vorhaben mehrere unabhängige Schritte und Risiken notieren; nimm nur einen davon in Arbeit. `/arbeit-plan` liefert einen Vorschlag; der Mensch schreibt den akzeptierten Plan in die Arbeitsakte.

## Ausführen

`/arbeit-step <ID>` verwendet die lesende Rolle und zeigt Auftrag, Pfade, Nicht-Ziele und Prüfplan. Vergleiche die Vorschau selbst mit Git. Nur wenn ID, Scope und Prüfkriterium stimmen, den getrennten Command `/arbeit-ausfuehren <ID>` in dieser Session bewusst eingeben. Er wechselt zur Umsetzungsrolle. Toolanfragen danach einzeln und nur für sichtbare, passende Pfade freigeben; der Command definiert kein dynamisches Pfad-Sandboxing. Bei Abweichung ablehnen und mit `/arbeit-status` zur lesenden Rolle zurück.

## Abschließen

Die Umsetzungsrolle hat keine Shell und kann die Arbeitsakte nicht bearbeiten. Der Mensch führt das vereinbarte Kommando aus oder liefert belastbaren Nachweis und dokumentiert Prüfmethode, Ergebnis und ggf. Exitcode in der Akte. Unausgeführt heißt `not run`, nicht „vermutlich grün“. `/arbeit-review` vergleicht Anforderungen, Änderungen und Nachweise. Die lesende Rolle soll keine Reparatur einschleusen. Der Mensch entscheidet über Commit, Push und Integration. Bei Konflikten oder Testfehlern Blocker dokumentieren und **STOP**.

## Wo liegt die Wahrheit?

Git zeigt den tatsächlichen Code-Stand. `.project/context.md` hält nur stabile Regeln und Quellen fest. `.project/work.md` ist die führende Arbeitsakte. Ein Chat, Todo oder Compaction-Summary kann Kontext liefern, ist aber keine Freigabe oder dauerhafte Zustandsquelle.
