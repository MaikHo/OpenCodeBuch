# 7. Context klein halten

Context Engineering entscheidet, **welche** Belege ein Modell für den aktuellen Schritt braucht. Erst `AGENTS.md`, dann `.project/context.md`, `.project/work.md` und nur die fachlich nötigen Ausschnitte lesen. Fehlerlogs auf Fehlermeldung, Stack und Befehl reduzieren; die Originalquelle referenzierbar lassen. Ein großes Fenster macht ungezielte Suche nicht zuverlässig.

## Kompression ist kein Checkpoint

[Natives `/compact`](https://opencode.ai/docs/compaction/) reduziert den Verlauf innerhalb einer Session. Automatische Kompression hängt unter anderem von Modellmetadaten und Einstellungen ab. OpenCode-Zusammenfassungen und optional aktivierte provider-native Kompression sind unterschiedliche Mechanismen. Beides kann Details verdrängen oder zusammenfassen; weder Variante ist eine autoritative Aufgabenakte oder eine Freigabe.

Wenn ein kleines Modell die Vorgaben verwechselt, vergrößere nicht einfach das Kontextfenster. Grenze zuerst den Scope ein: Gib dem Modell weniger Eingaben und Werkzeuge und lege das Antwortformat fest. Teile einen zu großen Step in kleinere Schritte auf. Wenn die neue Aufgabe den alten Chat nicht braucht, starte eine neue Session und lass den Agenten den Stand aus den versionierten Projektdateien lesen.

## Drei verschiedene Probleme

| Symptom | Maßnahme | Gegenprobe |
|---|---|---|
| Ein großer Log verdrängt die eigentliche Frage. | Relevante Zeilen deterministisch auswählen und Originalpfad bewahren. | Fehlt der eigentliche Fehler, Filter ändern, nicht den Rest behaupten. |
| Feste Anweisungen oder Tool-Schemas verbrauchen fast das ganze Fenster. | Kernprompt kürzen, Skill und Tools nur bei belegtem Bedarf laden. | Compaction kann unveränderliche Tool- und Regelkosten nicht beseitigen. |
| Der komplette Projektkontext enthält viele unabhängige Domänen. | Bei Bedarf Index mit Fachmodulen; im kleinen Projekt eine Datei behalten. | [Kontextprobe](../maintainer/design-09-kontext.md) gegen gezieltes Zeilenlesen einer Einzeldokument-Alternative interpretieren, nicht nur gegen extremes Volltextladen. |

Verkleinerung der gewählten Dateibytes, gemeldete Eingabetokens und Qualität sind drei Messgrößen. Je Provider denselben Modellstand, Toolumfang, Wiederholungen und gleiche Frage verwenden. Eine klar definierte Antwort mit einem Beleg ist für ein kleines Modell ein sinnvoller erster Test; eine erfolgreiche Tool-Anfrage garantiert nicht, dass die Antwort den Beleg korrekt nutzt.

## Einstellung und Grenzen in v2.4.4

Die offizielle [Compaction-Dokumentation im Release-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/compaction.mdx) beschreibt `compaction.auto`, `compaction.background`, `compaction.keep.tokens` und `buffer`. `keep.tokens` ist der ungefähre Umfang des jüngsten Gesprächs, der **zusätzlich** zur Zusammenfassung erhalten bleibt. Der Buffer reserviert Platz; er ist nicht die Länge der Zusammenfassung. Beim kleinen Modell den tatsächlichen Runtime-Kontext und die fixen Tools prüfen, ehe man die Werte verändert. Alte V1-Vorlagen mit `prune` oder Tail-Turn-Regeln sind keine native V2-Referenz.

Ein komprimierter Chat kann frühere Aussagen weiterhin gespeichert halten. Weder Löschung von vertraulichem Material noch eine Freigabe aus der Kompaktierung ableiten. Vor einer neuen Session die relevanten, freigabefreien Arbeitsdaten im Repo überprüfen.

## Eine Frage, zwei kleinere Eingaben

Für „Warum wird eine Leerzeile importiert?“ genügen zunächst der bekannte Eingang `importer.py#import_rows`, die drei synthetischen Testzeilen und der tatsächlich beobachtete Fehler. Vorab nur das minimale, reproduzierbare Fixture aus [Kapitel 8](08-kleine-schritte-spec-plan-step.md) ausführen. Erst wenn der Befund in die Persistenz weist, die betreffende Schicht nachladen. Skills bei Bedarf, nicht als komplettes Handbuch im Systemprompt; eine lange Logdatei zunächst deterministisch nach relevanten Zeilen und ihrem Kontext filtern, ohne die Originalstelle zu verlieren. So lässt sich der heutige Fokus aktualisieren, ohne die Arbeitsakte zum Journal jeder einzelnen Modellantwort zu machen.
