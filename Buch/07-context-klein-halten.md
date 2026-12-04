# 7. Context klein halten

Context Engineering entscheidet, **welche** Belege ein Modell für den aktuellen Schritt braucht. Erst `AGENTS.md`, dann `.project/context.md`, `.project/work.md` und nur die fachlich nötigen Ausschnitte lesen. Fehlerlogs auf Fehlermeldung, Stack und Befehl reduzieren; die Originalquelle referenzierbar lassen. Ein großes Fenster macht ungezielte Suche nicht zuverlässig.

## Kompression ist kein Checkpoint

[Natives `/compact`](https://opencode.ai/docs/compaction/) reduziert den Verlauf innerhalb einer Session. Automatische Kompression hängt unter anderem von Modellmetadaten und Einstellungen ab. OpenCode-Zusammenfassungen und optional aktivierte provider-native Kompression sind unterschiedliche Mechanismen. Beides kann Details verdrängen oder zusammenfassen; weder Variante ist eine autoritative Aufgabenakte oder eine Freigabe.

Wenn ein kleines Modell die Vorgaben verwechselt, nicht blind die Fenstergröße erhöhen: Scope, Eingaben, Toolanzahl und Antwortformat reduzieren. Einen schwierigen Step splitten. Eine **neue** Session anhand versionierter Dateien öffnen, wenn der Inhalt des alten Chats nicht mehr benötigt wird.
