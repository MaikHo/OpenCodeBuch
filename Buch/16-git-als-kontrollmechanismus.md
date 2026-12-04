# 16. Git als Kontrollmechanismus

Git hält Ausgangsstand, Änderung und Review überprüfbar. Vor dem Step `git status --short` ansehen und fremde, noch nicht eingecheckte Änderungen erhalten. Nach dem Step Diff gegen den relevanten Ausgangsstand lesen; weder einen großen Formatierungsdiff noch versehentliche Secrets akzeptieren.

## Kleine, lesbare Diffs

- Geänderte Pfade mit dem bewilligten Scope abgleichen.
- Bei unerwarteten Änderungen stoppen; nie unbeaufsichtigt per Reset „aufräumen“.
- Unabhängig vom Modellbericht den Diff und die Prüfbelege ansehen. Der Commit dokumentiert eine Veränderung, nicht ihre Korrektheit.
- Git-Integration, Commit, Push und Merge bleiben in diesem Template Benutzerentscheidungen. Die Projektregeln beschreiben das; technische Stopps und isolierte Rechte ergänzen es.

Wer mehrere Arbeitsläufe braucht, kann separate Branches oder Worktrees nutzen. Diese verbessern die Trennung von Diffs, schützen aber nicht automatisch vor gemeinsam genutzten Diensten, Schlüsseln oder Verzeichnissen.

## Drei Git-Sichten für einen belastbaren Prüfpunkt

- `git status --short` zeigt auch neue nicht verfolgte Dateien.
- `git diff` und `git diff --cached` beantworten unterschiedliche Fragen zu Arbeitsbaum und Index. Das eine ersetzt das andere nicht.
- `git diff --check` prüft bestimmte Diff-Formatprobleme, keine fachliche Korrektheit. Ein Testbeleg braucht seinen geprüften Commit oder Diff.

Ein schon zu Beginn vorhandener Fremd-Diff ist kein Agentenergebnis. Vor dem Step benennen, welche Pfade zum Auftrag gehören, und den Rest unverändert lassen. Für `/git-checkpoint` oder `/arbeit-review` einen bereinigten Ausschnitt und die tatsächlich geprüfte Sicht bereitstellen. Die Commands prüfen Nachweise lesend; die Git-Operationen und die Integration bleiben beim Menschen. Niemals einen fremden Diff zur Wiederherstellung eines „sauberen“ Zustands zurücksetzen.
