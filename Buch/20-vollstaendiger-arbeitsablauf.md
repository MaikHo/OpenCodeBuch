# 20. Vollständiger Arbeitsablauf

## Durchstich: Ein Importer erhält einen kleinen Guard

1. **Orientieren:** Starte OpenCode im Projekt. `/arbeit-status` zeigt den vorhandenen Arbeitsstand. Prüfe, ob die relevanten Dateipfade und bestehenden Änderungen erkannt wurden.
2. **Planen:** `/arbeit-plan Leere Datensätze sollen gewarnt und übersprungen werden; keine API-Änderung`. Der Entwurf nennt einen gezielten Regressionstest, den Guard und die erlaubten Pfade. Den passenden Plan in `.project/work.md` aufnehmen.
3. **Freigeben:** `/arbeit-step T-002` aufrufen. Sobald der Agent Ziel, Scope und Prüfkriterium genannt hat und auf Freigabe wartet, ausdrücklich antworten: „Ich gebe T-002 für den Importer, seinen Regressionstest und die Aktualisierung der Arbeitsakte frei. Keine sonstigen Änderungen.“ Die Freigabe des Steps und etwaige Tool-Prompts getrennt betrachten.
4. **Prüfen:** Der Step-Agent führt nur die vereinbarten Prüfungen aus, schreibt tatsächliche Belege in die Akte und hält an. Für `/arbeit-review` den relevanten Diff und die Prüfbelege bereitstellen; die Review-Rolle führt keine Shell aus. Diff selbst anschauen und bei Bedarf den Test unabhängig wiederholen.
5. **Übergeben:** Optional den geprüften Diff selbst committen. Eine neue Session mit `/arbeit-status` starten. Sie soll erklären können, was erledigt ist, wo der Beleg steht und was der nächste *Vorschlag* ist; sie darf diesen nicht ausführen.

**Negativprobe:** Den gleichen Step in einer neuen Session ohne frische Freigabe aufrufen. Erwartung: Rückfrage oder Halt, kein Dateidiff. Weicht das Modell ab, nicht auf den Prompt vertrauen: effektive Rechte und Isolation überprüfen und das Modell für mutierende Aufgaben nicht einsetzen, bis die Grenze tragfähig ist.
