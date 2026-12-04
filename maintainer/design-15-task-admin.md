# #15 · KI-gestützte Task-Verwaltung mit getrennten Freigaben

## Entscheidung

Der Kernworkflow bleibt der kleinste sinnvolle Einstieg. Für größere lokale Aufgabenlisten wird die KI-Verwaltung als optionaler Modus ergänzt: eine ausdrückliche Pflegerolle, ein enges OpenCode-Tool, eine lokale transaktionale Akte und ein getrennter menschlicher Kanal für Umfang und Abnahme. Das Modell liefert Bedeutung und Begründung, die Engine prüft Form, Abhängigkeiten, Status und Revision. Native Projektberechtigungen schützen getrennt die wirksame Produktarbeit.

| Option | Nutzen | Grenze / Entscheidung |
|---|---|---|
| Natives `todowrite` | Sehr kleine Liste für das Modell in einer laufenden Sitzung | In v2.4.4 experimentell und aus; der getaggte Tool-Vertrag enthält Inhalt und Status, aber keine Projektakte, Abhängigkeiten, separate Freigaben und nachvollziehbare Übernahme in eine frische Sitzung. Allenfalls private Checkliste zusätzlich zur Akte. |
| Bestehendes JSON-Ledger (#4) | Diff-freundlich, gute Mehrschritt-Evidenz, explizite Auswahl und Wiederaufnahme | Mensch muss Zustand aktualisieren und Text projizieren. Eine KI mit generischem Edit-Recht könnte Freigaben und Nachweise umschreiben. Als unveränderte manuelle Alternative beibehalten, nicht Standard der KI-Variante. |
| Skill oder Slash-Command mit direktem Markdown/JSON-Edit | Geringe Setup-Kosten, Git-Diff jederzeit lesbar | Prompt und Schreibrecht alleine prüfen keine Statusübergänge, keine konfliktfreie Aktualisierung und keine fachliche Abnahme. Ein Skill bleibt Anleitung, kein Autorisierungsmechanismus. Keine freien Shell-Aufrufe aus dem Workflow. |
| Projekt-Ledger mit schmalem OpenCode-Plug-in | Modell muss keine Shell-Syntax oder Python-CLI bedienen. Fester Datenpfad, geringer Kontext für Vorschlag, explizite Admin-Operationen und Revision. | Bewusste Installation von vertrauenswürdigem Code, SQLite-Datei statt Git-Diff, keine verteilte Gleichzeitigkeit. Als lokales Beispiel umgesetzt. |
| Externer Tracker/MCP | Gemeinsames Team-Backlog, Rollen und Audit je nach Plattform | Externe Seiteneffekte, Zugangsdaten, Schema- und Verfügbarkeitsabhängigkeit. Nicht für den lokalen Standard notwendig; ausgewählte Schnittstellen später separat prüfen. |

Versionierte Quellen: [v2.4.4-Release](https://github.com/anomalyco/opencode/releases/tag/v2.4.4), [Todo-Schema und Implementierung](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/tool/plugin/todo.ts), [Flag](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/schema/src/config/flag.ts). Aktuelle Einordnung: [OpenCode-Berechtigungen](https://opencode.ai/docs/permissions/), [Server-Plug-ins und Permission Assert](https://opencode.ai/docs/build/plugins/server/), [SQLite-Transaktionen](https://sqlite.org/lang_transaction.html).

## Daten- und Freigabegrenze

`intake` und `refine` übersetzen Anforderungen in eine vorläufige Akte. Vor Ausführung prüft die Engine Änderungsrechte und den Task-Graph; die KI kann sich keinen Freigabedigest als Recht aneignen. `view` und `propose` lesen die Akte. `progress` und `evidence` führen nur den erlaubten Verwaltungszustand fort, nicht Produktbefehle. Die menschliche Freigabe bindet Scope und geplante Prüfung an den geprüften Stand. `accept` ist getrennt und bindet sich an den gezeigten Nachweis. Erst danach kann `archive` die Aufgabe aus der aktiven Liste nehmen. Archiv ist ein terminaler, weiterhin lesbarer Zustand, keine Löschung.

SQLite und Revision sichern lokale kooperierende Schreiber ab. Sie liefern keine manipulationssichere Identität gegenüber Administratoren, keine Versionsverwaltung der DB und keine Atomarität zwischen Produktcode, einem externen Testergebnis und der Akte. Ein abgeschnittener Lauf wird durch Inspektion und Abgleich, nicht Wiederholung auf Verdacht, aufgenommen. Die Implementierung ist nicht nebenwirkungsfrei außerhalb ihrer Prozessgrenzen: ein bewusst installiertes Server-Plug-in ist grundsätzlich vertrauenspflichtiger Code.

## Verifizierte Ebenen

- **CLI/SQLite:** zehn Tests ausgeführt; 20-Task-Aufnahme, Abhängigkeit und Zyklus, Priorisierung, Wiederaufnahme in neuen Prozessen, Konkurrenz, wiederholte Eingaben, Widerruf, archivierte Abhängigkeiten, getrennte Abnahmen, kein Ausführen gemeldeter Prüfbefehle.
- **Native OpenCode-Integration v2.4.4:** 19 Fälle mit echtem Projekt-Plug-in und echter SQLite-Engine, aber deterministischem lokalem Modell-Dummy. Geprüft: nur Pflegerolle erhält das Tool; fremde Rolle, Pfade, Symlink, Selbstfreigabe und ungeprüftes Archiv werden abgewiesen. Aufnahme von 20 Tasks, Überarbeiten, Blockieren, Wiederanlauf in neuem Server, Nachweis und Archiv nach getrennt in der Testumgebung eingespielten menschlichen Gate-Ereignissen. Produktdatei und bisherige Markdown-Akte blieben unverändert. Kein kostenpflichtiger Dienst.
- **Menschlicher CLI-Dialog:** In einem temporären Linux-Pseudoterminal wurde die Scope-Freigabe an der sichtbaren Task-ID bestätigt und in der Akte nachgelesen. Das prüft den interaktiven CLI-Einstieg, nicht den OpenCode-TUI-Dialog der Produktumsetzung.

- **Echte Modellprobe, Ollama 0.40.21 / CPU, `qwen3:1.7b` Q4_K_M, Runtime-Kontext 8192, OpenCode 2.4.4:** Der freie Intake-Prompt erzeugte in 110,0 s nicht beide erwarteten Einträge. Ein zweiter, expliziter Qwen-Kurzprompt (mit [`/no_think`](https://qwenlm.github.io/blog/qwen3/)) erzeugte sie ebenfalls nicht (50,2 s). Keine echte Wiederaufnahme oder vollständige administrative Modellabnahme aus diesen beiden Läufen ableitbar. Der sichtbare Werkzeugname im Mitschnitt ist allein kein Nachweis eines erfolgreichen Aufrufs.
- **Noch nicht automatisiert:** Übergabe des genehmigten Scopes an den ursprünglichen, Markdown-basierten Umsetzungsweg und Rückgabe seines Prüfnachweises an die Pflegerolle. Die native Umsetzung bleibt getrennt und verwendet weiterhin ihren eigenen menschlichen Freigabepfad. Eine nur lesende bzw. eng an den Scope gebundene Projektion wäre der nächste Schritt, ohne eine zweite führende Arbeitsakte einzuführen.
- **GitHub CI:** [Lauf 47442112045](https://github.com/MaikHo/OpenCodeBuch/actions/runs/47442112045) für den Implementierungscommit war grün auf Linux und macOS sowie für den Windows-Skript-Kurztest. Der Workflow-Job für echte OpenCode-Runtime war dort erwartungsgemäß übersprungen; seine Prüfung lief separat lokal.
- **Weiterer echter Modelllauf mit `qwen3:4b` Q4_K_M:** Gleiche OpenCode-/Ollama-Versionen und 8192 Runtime-Kontext, CPU, expliziter Kurzprompt. Nach 120,0 s noch nicht abgeschlossen und ohne nachgewiesene Aufnahme der zwei Aufgaben; die ausstehende Generierung wurde beendet. Das ist eine Laufzeitgrenze in dieser Prüfung, kein Beweis, dass das Modell grundsätzlich keine Tools nutzen kann.
- **Nächster belastbarer Versuch:** Zuerst eine gefüllte Mini-Akte mit einem einzigen lesenden Tool-Aufruf auf dem echten Provider prüfen, danach einen einzelnen Schreibaufruf. Getrennt messen, ob das Modell das Tool auswählt, der Provider den Aufruf strukturiert überträgt und der Speicher erfolgreich aktualisiert wird. Erst bei verlässlichem Verhalten Mehrfachaufnahme und vollständigen Verwaltungsablauf abnehmen. Berechtigungen dafür nicht aufweiten.

## Folgetest: wo der Schreibpfad scheitert

Der [Echtmodelltest](../Template/examples/task-admin/test_model.py) protokolliert jetzt getrennt das angebotene Werkzeug, strukturierte `tool_calls` im SSE-Strom, Argumentlänge und anschließend zurückgesendete Tool-Ergebnisse. Der DB-Zustand bleibt eine unabhängige Abnahme. Keine Chat- oder Tool-Inhalte werden protokolliert. Der Loopback-Relay setzt bei Bedarf [`reasoning_effort=none` im HTTP-Request](https://github.com/ollama/ollama/blob/v0.40.21/openai/openai.go#L595-L606); das ist eine kontrollierte Testoption, kein geänderter Template-Standard.

Mit **OpenCode 2.4.4**, **Ollama 0.40.21** (Linux/CPU), **`qwen3:1.7b` Q4_K_M**, 8192 Runtime-Kontext:

| Fall | Tool- und Provider-Spur | Tatsächlicher Zustand |
|---|---|---|
| Einzel-Lesen in frischer OpenCode-Sitzung, synthetisch vorbefüllt | 23,7 s; angebotene und gewählte `aufgabenverwaltung`, 16 Argumentbytes, Ende `tool_calls`; im Folge-Request kam ein Werkzeugresultat beim Modell an. | Richtiger nächster Task `T-041`; Akte unverändert. **Bestanden.** |
| Einzel-Intake, vollständiges Schema | 10,4 s; das Werkzeug wurde angeboten, aber der Provider lieferte `stop` ohne strukturierten Aufruf oder Argumente. | Kein neuer Task. **Nicht bestanden.** |
| Eingangsprüfung zum gesamten Lebenszyklus, zwei Aufgaben | 32,6 s; Werkzeug angeboten, strukturierten Aufruf nicht erhalten. | Intake nicht bestanden; Fortschritt, Archiv und Modell-Wiederaufnahme in dieser Serie nicht ausgeführt. |

Damit funktioniert der tatsächliche Datenweg mindestens für den Leseaufruf. Für die beobachteten Schreibversuche ist kein SQLite- oder Berechtigungsfehler belegt: Die Anforderung erreichte das freigegebene Werkzeug nicht als strukturierter Aufruf. Der Vergleich variiert Prompt und API-Profil; er beweist nicht, dass die Reasoning-Option allein den Unterschied bewirkt.

Die verengte **Diagnose-Variante** mit demselben Namen und nur einem Intake-Kandidaten bestand beim 1.7B-Modell: frisches Lesen erneut nach 27,5 s, einzelne Aufnahme nach 19,0 s, strukturierter Aufruf mit 182 Argumentbytes plus separates Tool-Resultat, Revision um genau eins erhöht. Daraus folgt keine pauschale Zuverlässigkeit, aber ein konkreter Ansatz: Eine gezielte Eingabe statt des universellen Schemas senkt die Last der Einzelaufnahme.

Das Overlay bietet dafür `aufgabe_anlegen` als natives Werkzeug neben der bestehenden Sammelaufnahme an. Der schmale Vertrag delegiert an genau dieselbe administrative `intake`-Operation; kein Pfadparameter und keine neue fachliche Berechtigung. Der ergänzte native Test bestätigte jetzt **22 Fälle**, darunter erlaubte Einzelaufnahme, abgewiesener Aufruf aus der Planungsrolle und wiederholte identische Aufnahme ohne zweite Revision.


**Echte Abnahme des neuen Einzelwerkzeugs (kein Schema-Rewrite):** Qwen3 1.7B las in 35,2 s mit dem unveränderten nativen Angebot beider Werkzeuge. Für die nächste Aktion wählte das Modell tatsächlich `aufgabe_anlegen`: 152 Argumentbytes, strukturierter `tool_calls`-Abschluss, Tool-Resultat im nächsten Request, neuer geplanter Task `T-042` mit Priorität 50 in der Akte und genau eine neue Revision. Der bestehende Task blieb unverändert. **Einzelaufnahme bestanden**, keine produktive Implementierung und noch keine allgemeine Freigabe für kleine Modelle.
