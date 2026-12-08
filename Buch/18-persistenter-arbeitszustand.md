# 18. Persistenter Arbeitszustand

Der Chat darf verschwinden. Im Kern der Vorlage bleiben zwei kurze Dateien führend:

| Datei | Inhalt |
|---|---|
| `.project/context.md` | Langlebige, belegte Projektdaten, technische Grenzen, wichtige Pfade. |
| `.project/work.md` | Aktuelle Spec und Nicht-Ziele, Steps mit IDs und Status, erlaubter Scope, Prüfkriterien, tatsächliche Evidenz, Blocker und nächster Vorschlag. |

Zustände haben keine Autorisierungswirkung. Ein nächster Step ist ein Vorschlag. Zum Wiederanlauf das Arbeitsverzeichnis und relevante Diffs kontrollieren, dann festhalten, was bereits nachweisbar erledigt und was noch offen ist. Eine abgebrochene Session kann Änderungen hinterlassen, auch wenn sie keinen Stand dokumentiert hat. Nicht still überschreiben oder fälschlich abschließen.

## Mehr Zustand erst bei konkretem Bedarf

Eine Datei reicht für einen aktiven Arbeitsstrang. Mehrere unabhängige Teams brauchen ggf. getrennte Tickets oder Git-Historie, nicht eine Kette von Zustandskopien. Laufzeit-Checkpoints für einen produzierenden Orchestrator sind ein anderes Problem: Sie speichern ausführbaren Zustand und brauchen ggf. transaktionale Übergänge und Idempotenz. Die Markdown-Akte dieses Templates ist eine menschlich prüfbare Übergabe, keine Exactly-once-Garantie.

## Praxisfall: Erst sichern, dann den Auftrag übergeben

Bei einem Nutzungslimit kann SleepyToken einen zweiten Coding-Agenten mit derselben Spezifikation und Arbeitskopie weiterarbeiten lassen. Im [geprüften Quellstand](https://github.com/erkamyaman/sleepytoken/blob/2e3d7b59e1b8be8fc5f92865f36d38d559e045e0/src/night.rs#L693-L773) wird der Auftrag aber wieder auswählbar, bevor die Übergabenotiz geschrieben und der Git-Checkpoint versucht wird. Ein zweiter Worker *kann* dadurch früher starten als beabsichtigt. Das ist ein Befund aus dem Quellcode, kein eigener Lauf.

**Im OpenCode-Workflow:** Agent A beendet die Arbeit im freigegebenen Scope. Sichere den Commit oder einen überprüfbaren Arbeitsstand und notiere in der führenden Akte die Revision, offene Prüfungen und den nächsten Schritt. Erst wenn diese Angaben zusammenpassen, kann Agent B nach gültiger Freigabe und Prüfung der Revision übernehmen. Fehlen sie, bleibt der Step blockiert. Ein `DONE.md` oder ein erfolgreicher Prozess-Exit gilt nicht als Abnahme. Für einen asynchronen Runner muss die Publikation der Artefaktreferenz und die Freigabe zur Übernahme im führenden Ledger als ein Zustandsübergang sichtbar werden; der [technische Nachweisentwurf](https://github.com/MaikHo/AI-KnowledgeBase/blob/5c491e65e95383ff186b4086c211e923bf182418/wissen/agentic/coding-harness-erinnerung-nachweis-freigabe.md#sleepytoken-erst-den-checkpoint-sichern-dann-den-auftrag-übergeben) beschreibt die Grenze. Das Template bekommt dafür keine zweite Akte und keinen neuen Runner.

## Ein Auftrag oder ein Backlog?

Für einen Ein-Datei-Fix genügt die Arbeitsakte. Bei 20 wechselnden Aufgaben mit Abhängigkeiten wird die Auswahl ein eigenes Problem. Wähle **eine** maßgebliche Akte für denselben Auftrag:

| Variante | Einsatz und Verantwortung |
|---|---|
| Markdown im Kern: `.project/work.md` | Ein aktiver Arbeitsstrang, Git-Diff und menschlich geprüfte Übergabe. Die Standardbefehle lesen diese Akte. |
| [Optionales JSON-Aufgabenbuch](../Template/examples/task-ledger/README.md) | Der Mensch pflegt Aufgaben, Status, Nachweise und Steps. Eine kleine Ansicht zeigt gezielt den ausgewählten Task; eine verwaiste Auswahl wird gemeldet, nicht durch einen anderen Task ersetzt. |
| [Optionale KI-Aufgabenverwaltung mit SQLite](../Template/examples/task-admin/README.md) | Die KI nimmt Aufgaben auf, pflegt Status und Nachweise und schlägt eine ausführbare Aufgabe vor. Dazu die passende OpenCode-Rolle bewusst wählen; der Mensch erteilt Freigabe und Abnahme über die getrennte lokale CLI. Die SQLite-Akte bleibt maßgeblich; eine optionale Markdown-Projektion ist nur die Übergabe an die Kernbefehle, keine zweite Statusquelle. |

IDs oder Links ins externe Ticketsystem bezeichnen die Herkunft, nicht eine zweite Statuswahrheit. Nach Abbruch zuerst Git-Diff, Zieldateien und letzten Beleg mit der Akte abgleichen. Revisionen helfen gegen veraltete kooperative Schreibvorgänge; eine Transaktion kann weder den Git-Diff noch externe Effekte zurückrollen. Ein geplanter, ausgewählter oder vorgeschlagener Step ist **nicht freigegeben**. Für SQLite liest die bewusst gewählte Rolle `projekt-aufgaben-fortsetzen` in einer frischen Session nur den nächsten Vorschlag; sie startet nichts.

**Abnahmepunkt:** Ein frischer Prozess kann aktuelle Arbeit, Blocker bzw. offenen Step und gespeicherten Nachweis ohne Chat rekonstruieren. Dafür gibt es das [deterministische 20-Task-Beispiel für JSON](../maintainer/design-04-tasks.md) und [getrennte CLI-, native und Echtmodell-Nachweise für SQLite](../maintainer/design-15-task-admin.md). Keines belegt eine verteilte Synchronisation zwischen Klonen, Netzlaufwerken oder voneinander unabhängigen Git-Arbeitskopien.

## Einen alten Arbeitsstand übernehmen

Übernimm Inhalte, keine parallelen Statuskopien. Der damalige aktive Plan enthält Step-Ziele und Prüfungen; `current.yaml`, `activeContext.md` und `RESUME.md` bieten Hinweise auf den zuletzt bekannten Stand. Historische Checkpoints und `CHANGELOG.md` bleiben im Git-Verlauf als Belege erhalten. Der tatsächliche Zustand wird gegen Git und betroffene Dateien abgeglichen, nicht durch Mehrheitsentscheid zwischen alten Dateien.

| Altes Artefakt | Übernahme |
|---|---|
| Spec und aktiver Plan | Ziel, Nicht-Ziele, Step-ID, erlaubte Pfade und akzeptierte Prüfung ins gewählte führende Format übernehmen. |
| `current.yaml` und `RESUME.md` | Letzten belegten Step, konkrete Blocker und nächsten Kandidaten abgleichen; frühere Freigaben nicht übertragen. |
| `activeContext.md`, Checkpoints und `CHANGELOG.md` | Stabile Fakten nach `.project/context.md`; abgeschlossene Ergebnisse, betroffene Dateien, Prüfung und offene Risiken als Beleg mit Git-Referenz erhalten. Arbeitspuffer nicht als zusätzliche Wahrheit pflegen. |

`idle` bezeichnet einen Auftrag ohne laufende Arbeit, nicht einen geprüften Step. Werte wie `planned`, `blocked` und `verified` gehören zur Step-Zeile. Beispiel: Ein alter Checkpoint behauptet „Build bestanden“, aber der Arbeitsdiff enthält nachweislich eine spätere Änderung. Den alten Lauf mit seiner Revision behalten; die neue Version bleibt für diese Prüfung `not_run`, bis der relevante Lauf wiederholt wurde. Details: [Verifikation](19-verifikation-und-step-abschluss.md) und [Template-Migration](../Template/docs/MODERNISIERUNG.md).
