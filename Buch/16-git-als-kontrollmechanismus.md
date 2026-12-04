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
- `git diff --check` prüft bestimmte Formatprobleme im nicht gestagten Diff, `git diff --cached --check` in der gestagten Sicht. Kein Befehl beweist fachliche Korrektheit. Ein Testbeleg braucht seinen geprüften Commit oder Diff.

Ein schon zu Beginn vorhandener Fremd-Diff ist kein Agentenergebnis. Vor dem Step benennen, welche Pfade zum Auftrag gehören, und den Rest unverändert lassen. Für `/git-checkpoint` oder `/arbeit-review` einen bereinigten Ausschnitt und die tatsächlich geprüfte Sicht bereitstellen. Die Commands prüfen Nachweise lesend; die Git-Operationen und die Integration bleiben beim Menschen. Niemals einen fremden Diff zur Wiederherstellung eines „sauberen“ Zustands zurücksetzen.

## Prüfbeispiel: dieselbe Datei ist gestagt und noch geändert

Der Mensch liest in einem lokalen Testrepo `git status --short`, `git diff -- sample` und `git diff --cached -- sample`. Bei `MM sample` gibt es eine Änderung gegenüber HEAD **im Index** und eine weitere **im Arbeitsbaum**. `?? untracked` bezeichnet einen neuen Pfad, der in keinem der beiden gewöhnlichen Diffs auftaucht. Beides wurde in einer isolierten Git-2.56.1-Fixture reproduziert. Der optionale [Shell-Checkpoint](../Template/scripts/README.md#git-checkpoint) zeigte Status sowie unstaged Diff-Check und -Statistik; er ist kein vollständiger Nachweis für den Index. Die Windows-Varianten wurden hier nicht ausgeführt.

Den relevanten Scope und bereinigte Evidenz für jede benötigte Sicht beim Review angeben, nicht einen beliebigen „letzten Diff“. Git zeigt Änderungen und erhält Historie; der Mensch entscheidet erst danach, was er tatsächlich stagen, committen oder integrieren will. Siehe [Git: diff](https://git-scm.com/docs/git-diff) und [Git: status](https://git-scm.com/docs/git-status).
