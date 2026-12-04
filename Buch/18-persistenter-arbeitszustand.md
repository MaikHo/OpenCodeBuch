# 18. Persistenter Arbeitszustand

Der Chat darf verschwinden. Zwei kurze Dateien bleiben führend:

| Datei | Inhalt |
|---|---|
| `.project/context.md` | Langlebige, belegte Projektdaten, technische Grenzen, wichtige Pfade. |
| `.project/work.md` | Aktuelle Spec und Nicht-Ziele, Steps mit IDs und Status, erlaubter Scope, Prüfkriterien, tatsächliche Evidenz, Blocker und nächster Vorschlag. |

Zustände haben keine Autorisierungswirkung. Ein nächster Step ist ein Vorschlag. Zum Wiederanlauf das Arbeitsverzeichnis und relevante Diffs kontrollieren, dann festhalten, was bereits nachweisbar erledigt und was noch offen ist. Eine abgebrochene Session kann Änderungen hinterlassen, auch wenn sie keinen Stand dokumentiert hat. Nicht still überschreiben oder fälschlich abschließen.

## Mehr Zustand erst bei konkretem Bedarf

Eine Datei reicht für einen aktiven Arbeitsstrang. Mehrere unabhängige Teams brauchen ggf. getrennte Tickets oder Git-Historie, nicht eine Kette von Zustandskopien. Laufzeit-Checkpoints für einen produzierenden Orchestrator sind ein anderes Problem: Sie speichern ausführbaren Zustand und brauchen ggf. transaktionale Übergänge und Idempotenz. Die Markdown-Akte dieses Templates ist eine menschlich prüfbare Übergabe, keine Exactly-once-Garantie.

## Ein Auftrag oder ein Backlog?

Für den Ein-Datei-Fix genügt die Arbeitsakte. Wenn ein Projekt 20 wechselnde Aufgaben mit Abhängigkeiten hat, wird die Auswahl ein eigenes Problem. Das [freiwillige Ledger](../Template/examples/task-ledger/README.md) hält Task, Status, Nachweis und Steps in einer einzigen Datei und erzeugt eine kleine Ansicht der gezielt ausgewählten Aufgabe. Nicht beide Dateien für denselben Auftrag aktualisieren. IDs und Links ins externe Ticketsystem bezeichnen Herkunft, nicht eine zweite Statuswahrheit.

Nach Abbruch zuerst prüfen, ob Git-Diff, Zieldatei und letzter Nachweis zur ausgewählten Task passen. Arbeitet der Mensch mit dem Ledger, kontrolliert dessen Revision veraltete kooperative Schreibvorgänge; sie erkennt nicht, ob ein externes Tool bereits einen Effekt hatte. Ein explizit geplanter oder ausgewählter Step bleibt **nicht freigegeben**. Eine verwaiste Auswahl wird gemeldet, nicht durch eine neue „beste“ Aufgabe ersetzt.

**Abnahmepunkt:** Frischer Prozess rekonstruiert ausgewählte Task, derzeitige Blockade bzw. offenen Step und gespeicherten Nachweis. Das [20-Task-Beispiel](../maintainer/design-04-tasks.md) demonstriert das deterministisch; es allein ist kein Modelltest und keine Gewähr paralleler Commit- oder Netzlaufwerkschreiber.

## Einen alten Arbeitsstand übernehmen

Übernimm Inhalte, keine parallelen Statuskopien. Der damalige aktive Plan enthält Step-Ziele und Prüfungen; `current.yaml`, `activeContext.md` und `RESUME.md` bieten Hinweise auf den zuletzt bekannten Stand. Historische Checkpoints und `CHANGELOG.md` bleiben im Git-Verlauf als Belege erhalten. Der tatsächliche Zustand wird gegen Git und betroffene Dateien abgeglichen, nicht durch Mehrheitsentscheid zwischen alten Dateien.

| Altes Artefakt | Übernahme |
|---|---|
| Spec und aktiver Plan | Ziel, Nicht-Ziele, Step-ID, erlaubte Pfade und akzeptierte Prüfung in die führende Akte oder das Ledger übernehmen. |
| `current.yaml` und `RESUME.md` | Letzten belegten Step, konkrete Blocker und nächsten Kandidaten abgleichen; frühere Freigaben nicht übertragen. |
| `activeContext.md`, Checkpoints und `CHANGELOG.md` | Stabile Fakten nach `.project/context.md`; abgeschlossene Ergebnisse, betroffene Dateien, Prüfung und offene Risiken als Beleg mit Git-Referenz erhalten. Arbeitspuffer nicht als zusätzliche Wahrheit pflegen. |

`idle` bezeichnet einen Auftrag ohne laufende Arbeit, nicht einen geprüften Step. Werte wie `planned`, `blocked` und `verified` gehören zur Step-Zeile. Beispiel: Ein alter Checkpoint behauptet „Build bestanden“, aber der Arbeitsdiff enthält nachweislich eine spätere Änderung. Den alten Lauf mit seiner Revision behalten; die neue Version bleibt für diese Prüfung `not_run`, bis der relevante Lauf wiederholt wurde. Details: [Verifikation](19-verifikation-und-step-abschluss.md) und [Template-Migration](../Template/docs/MODERNISIERUNG.md).
