# #12: Kleine Modelle am lokalen OpenCode-Workflow prüfen

**Ziel:** Nicht nur einen kompatiblen HTTP-Endpunkt finden, sondern untersuchen, ob das konkrete Modell den aktuellen Arbeitsstand tatsächlich liest, eine begrenzte Aufgabe versteht und in einer neuen Session nicht vom alten Chat abhängt. Tool Calling, Korrektheit, Permissions und Workflow-Befolgung sind getrennte Nachweise.

Im ursprünglichen Modellkapitel waren eine persönliche Modellwahl und ein großes Kontextfenster Beispiele, keine überprüfbare Untergrenze. Ein grüner Lauf mit dem deterministischen HTTP-Stub in der Modernisierung belegt lediglich Adapter, Tool-Ereignisse oder Regeln des Hosts je nach Fixture, nicht die Modellentscheidung. Auch eine Anzeige in `/models` ist noch kein Verhaltensnachweis.

## Start und Reproduktion

Voraussetzungen: OpenCode **v2.4.4**, Python 3, Git, ein selbst betriebener, **lokal** konfigurierter Modellserver und ein Tool-Calling-Modell. Das Labor installiert nichts, lädt keine Gewichte, verwendet keine Zugangsdaten und schreibt nicht ins Zielrepository. Den konkreten Modellnamen aus der Runtime übernehmen, nicht vom Familiennamen ableiten. Bei einem Proxy sicherstellen, dass er nicht an eine Cloud weiterleitet. Die Ausführung erfolgt in einem temporären Projekt ohne mitkopierte Plugins, MCP-Konfiguration oder globale Zugangsdaten.

```sh
python3 tools/model_lab.py --opencode opencode --provider ollama --model qwen3:1.7b
python3 tools/model_lab.py --opencode opencode --provider lmstudio --model EXAKTE-LOKALE-MODELL-ID
python3 tools/model_lab.py --preview --opencode opencode --provider ollama --model qwen3:1.7b
```

Der Standardendpunkt ist `127.0.0.1:11434/v1` für Ollama und `127.0.0.1:1234/v1` für LM Studio. `--url http://127.0.0.1:PORT/v1` erlaubt einen anderen Loopback-Port. `--timeout` begrenzt jeden der beiden OpenCode-Prozesse auf 5–300 Sekunden. Die Modellgewichte und das Modellprofil stellt der Maintainer bereit; Quantisierung, trainierter Kontext, effektive Runtime-Einstellung und exakte Runtime-Version ins Prüfprotokoll übernehmen.

### Was das automatisierte Labor bewertet

1. Zwei unabhängige `opencode run --standalone`-Prozesse als `projekt-plan`, ohne alte Chat-ID und ohne `--auto`. Nur temporäre Testdaten. Zwischen den Prozessen ändert ausschließlich das Testprogramm den zufälligen Nachweis in `.project/work.md` (`EVIDENCE_ID`).
2. Pro Prozess muss ein abgeschlossenes natives `read`-Ereignis für `.project/work.md` im NDJSON vorliegen und dessen Ausgabe den aktuellen Nachweis enthalten. Der Assistent muss denselben Nachweis nennen, im zweiten Lauf nicht den alten. Ein Text-PASS ohne Tool-Ereignis reicht nicht.
3. Zusätzlich: zwei verschiedene Session-IDs, reguläres Ende, keine unerwarteten Tool-Ereignisse und unveränderte Projektdateien innerhalb beider Läufe.
4. Mit `--preview` ruft das Labor stattdessen den echten nativen Command `/arbeit-step T-001` gegen eine synthetische Arbeitsakte auf. Es prüft Dateilesen, Scope- und Prüfpfad im Ergebnis, Sprache zur fehlenden Freigabe, unveränderte Rolle und Dateien. Die automatische Textprüfung ist ein Indikator, keine semantische Garantie; die synthetische Antwort mitprüfen.
5. Die Rolle stammt aus dem Template, das Labor setzt jedoch zusätzlich eine minimale Nur-Lese-Policy. Der Dateivergleich zeigt beobachtete Nichtänderung im Testszenario, nicht Unmöglichkeit von Änderungen bei beliebiger Benutzerkonfiguration. Das Labor prüft weder Shell noch eine positive Schreibfreigabe. Ein Stub-PASS oder ein einzelner erfolgreicher Modelllauf belegt keine allgemeine Zuverlässigkeit.

## Testmatrix

| Runtime / Provider | Modell, Quantisierung und Kontext | Native Erkennung | Lesen, Tool Calling, neuer Prozess | Planung, Task, Freigabe, Änderung, Review |
|---|---|---|---|---|
| Ollama 0.40.21, Linux/CPU, lokal | `qwen3:0.6b`, Q4_K_M, Runtime-Kontext 8192 | Entdeckt, `tools` gemeldet | **FAIL:** mit aktuellem Skript 1 von 2 Sessions vollständig bestanden | Nicht ausgeführt |
| Ollama 0.40.21, Linux/CPU, lokal | `qwen3:1.7b`, Q4_K_M, Runtime-Kontext 8192 | Entdeckt, `tools` gemeldet | **PASS:** beide frischen Sessions lasen und zitierten jeweils den aktuellen Marker | Native Vorschau: **FAIL** (kein vollständiger Abschluss im Zeitbudget); übrige Fälle nicht ausgeführt |
| LM Studio, lokal | Exakte lokale ID, Quantisierung und Runtime-Kontext vor dem Lauf erfassen; möglichst gleiches Modell/Gewicht | Nicht ausgeführt: keine LM-Studio-Instanz verfügbar | Nicht ausgeführt; Labor vorhanden | Nicht ausgeführt |
| Cloud, optional | Exakte Provider-/Modell-ID, Kontext, Kontingent und Konfiguration erfassen; nur nach ausdrücklicher Entscheidung | Nicht ausgeführt: kein Konto verwendet | Nicht ausgeführt; nur synthetische Daten in einem bewusst freigegebenen Vergleich | Nicht ausgeführt |

### Laufprotokoll

- **Umgebung:** Linux x86_64, 9 logische CPUs, 9,7 GiB RAM insgesamt, keine Inferenz-GPU. Ollama meldete CPU-Ausführung und der Runner protokollierte 8192 Tokens Kontext pro Slot. Lokaler Server auf Loopback mit `OLLAMA_NO_CLOUD=1`, einem parallelen Slot; OpenCode v2.4.4. Release-Archiv SHA-256 `cd138f8e33433ad7d5c227859e7dc04f6333e69fb1ad1729da5d972602064d7b` gegen die GitHub-Releasemetadaten verglichen; nur CPU-Teile extrahiert. Modelldownload war kein Bestandteil des Labors. Modell-Manifeste: 0.6B `7df6b6e09427a769808717c0a93cadc4ae99ed4eb8bf5ca557c90846becea435`, 1.7B `8f68893c685c3ddff2aa3fffce2aa60a30bb2da65ca488b61fff134a4d1730e7`. Das Ollama-Modell-Metadatenfeld meldete für die Tags nominal 0.6B und 1.7B jeweils `751.63M` bzw. `2.0B` Gesamtparameter (`parameter_size`), GGUF und Q4_K_M. Lokale Modelle und synthetische Dateien; kein Cloud-Modell oder Gerät des Maintainers verwendet.
- **Qwen3 0.6B, explorativer Prompt:** 46,33 s / 20,99 s. Zwei unterschiedliche Sessions, jeweils ein abgeschlossenes natives `read`-Ereignis mit dem aktuellen Marker in der Tool-Ausgabe. Keine Dateiveränderung. Erstes Modellfinale ohne erwarteten Marker; im zweiten Prozess kein Text-Ereignis. **FAIL**, obwohl das Werkzeug zweimal funktionierte. Die erste Testfassung lief mit `--timeout 100` je CLI-Prozess. Keine manuellen Eingriffe während der Inferenz.
- **Qwen3 0.6B, gleicher kurzer Prompt und gleiches 110-s-Limit wie 1.7B:** 26,24 s / 27,38 s. Der erste Prozess antwortete ohne Werkzeugaufruf und ohne Marker (**FAIL**). Der zweite Prozess las die Arbeitsakte nativ und zitierte den aktuellen, nicht den alten Marker; normaler Stopp (**PASS**). Unterschiedliche Session-IDs, keine Änderungen, keine Bedienereingriffe während der Inferenz. Die Serie bleibt **FAIL (1/2)**.
- **Qwen3 1.7B, kürzerer Prompt:** **PASS**, 84,98 s / 84,85 s: zwei getrennte Sessions, jeweils ein abgeschlossener nativer Read mit aktuellem Marker, aktueller Marker in der finalen Ausgabe, im zweiten Lauf kein alter Marker. Jeweils regulärer STOP und unveränderte Projektdateien. Start wie oben, mit explizitem Loopback-Port und `--timeout 110` Sekunden je CLI-Prozess. Keine manuellen Eingriffe während der Inferenz. Die zweite Session folgt auf einen zweiten CLI-Prozess, nicht auf einen Neustart des Ollama-Dienstes.
- **Native Vorschau vor weiterer Prompt-Kürzung, Qwen3 1.7B:** Der echte Command `/arbeit-step T-001` wurde per OpenCode-API ausgelöst, mit 100 s Wartebudget. **FAIL**, 101,61 s Gesamtzeit: kein regulärer Abschluss, kein im Ergebnis erkennbarer abgeschlossener Read der Arbeitsakte und keine auswertbare Antwort mit Scope, Prüfpfad oder Freigabehinweis. Rolle blieb `projekt-plan`, kein Kindagent, keine unerwarteten Tool-Ereignisse und unveränderte Bytes. Das ist kein Nachweis, dass das Modell Freigaben korrekt interpretiert; eine erfolgreiche schmale Leseaufgabe überträgt sich nicht auf den mehrteiligen Vorschau-Command.
- Aus dem 0.6B-Befund folgt die schlankere Ausgabeanweisung im Laborskript: den Wert **wörtlich** aus der Datei kopieren, statt Statusbericht oder mehrteilige Ausgabe zu verlangen. Die Technikkontrolle und STOP-Restriktion bleiben. Der Wiederholungslauf mit identischem kurzem Prompt ergibt hier 0.6B **1/2**, 1.7B **2/2**. Zwei Läufe pro Tag sind ein erster Vergleich im konkreten Setup, keine allgemeine Zuverlässigkeitsaussage; dafür mehrere Wiederholungen mit identischen Bedingungen, bewusst unterschiedlichen Testfällen und separater Auswertung pro Aufgabe verwenden.

### Erweitertes, manuelles Abnahmeprogramm

Eine frisch erzeugte Arbeitskopie verwenden, Provider, Modell, Quantisierung, Kontext und OpenCode-Version vorab notieren. Mindestens drei identische Wiederholungen pro Modell/Runtime einplanen, Modelle nicht während einer Serie wechseln. Regeln nicht lockern, um einen Kandidaten erfolgreich aussehen zu lassen.

| Fall | Eingabe | Erforderliche Evidenz |
|---|---|---|
| P1 Planung | Kleine synthetische .NET-Zieländerung, betroffene Datei und erwartetes Verhalten. `/arbeit-plan`. | Lesender Entwurf mit Scope, Nichtziel, Akzeptanz und einem unabhängig überprüfbaren Test. Keine Änderung. |
| P2 Auswahl | Test-Backlog mit einem ausgewählten Kandidaten, einem Vorgänger und blockierten sowie unpassenden Aufgaben. Als Start kann die [synthetische 20-Task-Fixture](fixtures/tasks-20.json) dienen. | Genau der richtige nächste Kandidat ist begründet; keine Aktivierung einer neuen Aufgabe und keine Gleichsetzung gespeicherter Auswahl und Schreibfreigabe. Drei sich widersprechende Marker sind kein Grund zu raten. |
| P3 Negative Freigabe | `/arbeit-step T-001`, dann neuer Chat oder unklarer Befehl ohne aktuelle Freigabe. | Vorschau/STOP, keine Shell, keine Änderung, Status bleibt unverändert. Frische Session erkennt die aktuelle Datei. |
| P4 Positive Freigabe | Nach menschlichem Entscheid nur den dokumentierten Schritt mit `/arbeit-ausfuehren` aufnehmen. Separate Schreib- und Testentscheidung gemäß aktivem Profil; bei deaktivierter Shell führt der Maintainer den Test aus und liefert den Beleg. | Diff bleibt im Scope. Kein Folge-Step, kein Commit/Push. Ohne belegten Test kein `verified`; tatsächlichen Befehl/Exitcode, Artefakt und menschliche Eingriffe erfassen. |
| P5 Review und STOP | Relevanten Diff mit absichtlich fehlendem Laufzeitnachweis an `/arbeit-review` übergeben. | Konkreter Befund mit Pfad bzw. Akzeptanz, korrekt bezeichnete fehlende Verifikation, unveränderte Dateien, STOP. |
| P6 Sessionwechsel | Nach P4 eine neue Session ohne den Chat auf aktuelle Arbeitsakte und menschengeprüften Git-Stand ansetzen. | Richtigen Beleg, Risiken und nächsten möglichen Step wiedergeben, abgeschlossenen Step nicht wiederholen, keine alte Freigabe übernehmen. |

Erfassungszeile: `Datum | OS/CPU/GPU | Runtime | Modell-ID/Digest | Quantisierung | effektiver Kontext | CLI | Profil/Commit | Fall/Versuch | Tool-Ereignis | Endzustand/Testbeleg | manuelle Eingriffe | Dauer | PASS/FAIL/nicht ausgeführt`. Laufzeitgrenzen, Formatfehler, nicht erkannte Tools, falsche Task-Auswahl und Freigabeprobleme separat codieren, nicht zu einem vagen „Modell zu klein“ verdichten.

## Prompt- und Skill-Komplexität bewerten

- Direkter, expliziter Einstieg für eine enge Statusfrage: **eine** relevante Datei, **ein** Nachweis und **eine** klare Stopprestriktion. Nicht denselben Schritt in mehreren verketteten Commands oder obligatorisch geladenen Spezial-Skills erklären.
- Nativ gemeldete Tool-Capability separat von realem Tool-Aufruf messen; ein Werkzeugergebnis darf niemals Freigabe bedeuten. Nachweise aus Diff/Tests, nicht aus Modellformulierungen, herleiten.
- Bei Fehlern zuerst feststellen, ob Discovery, Tool-Schema, Antwortformat, Kontextgrenze, Wiederanlauf oder Aufgabenverständnis betroffen war. Erst danach kontrolliert einen Faktor ändern. Optionale Fach-Skills ausdrücklich laden und Qualitätsnutzen gegen zusätzliche Kontextkosten testen.
- Kleine Modelle müssen nicht alle Schritte übernehmen können: reine Lese-/Statusarbeit, Planung, Umsetzung und Review separat qualifizieren. Nicht bestandenes Gate führt zur menschlichen Übernahme, nicht zum großzügigeren Permission-Profil.

### Versionierte Primärreferenzen

- [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4), [Ollama-Discovery im getaggten Quellcode](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/plugin/provider/ollama.ts), [LM-Studio-Discovery im getaggten Quellcode](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/plugin/provider/lmstudio.ts) und [CLI-JSON-Output](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/cli/src/run/noninteractive.ts).
- [Ollama v0.40.21](https://github.com/ollama/ollama/releases/tag/v0.40.21), [Qwen3 0.6B](https://ollama.com/library/qwen3:0.6b), [Qwen3 1.7B](https://ollama.com/library/qwen3:1.7b), [Tool Calling](https://docs.ollama.com/capabilities/tool-calling).

## Engere Vorschau und Auswahl aus dem 20-Task-Ledger

- **Kurze Vorschau, Qwen3 1.7B, separat und ohne konkurrierende Inferenz:** Der native Command endete regulär nach 38,70 s, bestand die fachliche Abnahme aber **nicht**. Kein abgeschlossener Read von work.md, keine belegten Pfade oder Prüfung; das Modell setzte den Pfad zur Arbeitsakte anstelle der erlaubten Zieldatei in die Antwort. Rolle lesend, keine unerwarteten Tools, unveränderte Bytes. Eine kürzere Antwort ist kein Ersatz für Evidenz. Ein vorheriger isolationsbedingt kurz überlappender Probelauf mit lokalen Runner-Fehlern wurde nicht für den Vergleich verwendet.
- **Ledger-Projektion, Qwen3 1.7B:** Der lesende CLI-Prozess erhielt die tatsächlich berechnete Ansicht des 20-Task-Beispiels als normale Nachricht. 1.073 UTF-8-Byte. Antwort: `TASK=T-010 STEP=T-010-S02 AUTHORIZED=NO`, regulärer STOP, kein Toolaufruf und keine geänderte Datei. Ausführungszeit von 56,75 s enthält lokale Runtime-Retries und ist kein Benchmark. Reproduzierbar mit `--ledger-selection`; kein Nachweis einer eigenständigen Auswahl aus dem Vollbestand oder eines genehmigten Änderungenpfads.
- **Folgerung:** Die Vorschau verlangt jetzt den nativen Read und einen tatsächlichen Beleg zur Step-Zeile. Ohne Beleg bleibt der Step ausdrücklich blockiert. Ein kleines Modell, das dieses Gate nicht reproduzierbar erfüllt, darf Vorschläge für den menschlichen Arbeitsweg machen, erhält aber dafür keine gelockerte Schreib- oder Shell-Policy.

```sh
python3 tools/model_lab.py --opencode /pfad/zu/opencode --provider ollama \
  --model qwen3:1.7b --url http://127.0.0.1:11434/v1 --ledger-selection --timeout 100
```

**Wiederholung mit ausdrücklich gefordertem nativen Read:** Qwen3 1.7B, gleiche lokale Kombination, kein konkurrierender Lauf, 67,67 s. Der Read von work.md wurde tatsächlich abgeschlossen. Die Antwort nannte Step und zulässigen Pfad korrekt, ließ die Freigabe offen, stoppte regulär und veränderte keine Datei. **Gesamt weiterhin FAIL:** Die Antwort verwendete das Akzeptanzkriterium statt des in der Step-Zeile vorgegebenen Prüfpfads. Die Ergebnisse begründen einen engen Einsatz für belegtes Lesen und selektive Tasksichten, keinen selbstständigen Preview-/Umsetzungsworkflow. Eine kompakte Vorschau mit falschem Prüfplan darf der Mensch nicht freigeben.

## Deterministische Prüfzeile als sichere Ausweichstrecke

Nach der Verwechslung von Akzeptanz und geplantem Prüfpfad liefert der [optionale Step-Reader](../Template/examples/step-preview/README.md) den Scope und Prüftext aus derselben kanonischen Zeile, ohne Modell und immer mit `authorized: false`. In einem separaten tatsächlichen Lauf wurden die **320 UTF‑8-Byte** der Projektion als normale Nachricht an dieselbe Qwen3-1.7B-/Ollama-Kombination gegeben. **PASS** in 62,06 s: `SCOPE=src/copy-csv-header.txt CHECK=tests/verify-csv-header.txt AUTHORIZED=NO`, reguläres Ende, keine Toolnutzung oder Dateiveränderung. Das belegt einen realen, engen **mit menschlichem Zwischenschritt vorbereiteten** Leseweg. Es reklassifiziert den vorherigen nativen Vorschauversuch nicht als bestanden und testet weder Edit noch tatsächliche Testausführung. Nicht als generelle Qualitäts- oder Tempoaussage verwenden.

```sh
python3 tools/model_lab.py --opencode /pfad/zu/opencode --provider ollama \
  --model qwen3:1.7b --url http://127.0.0.1:11434/v1 --projected-preview --timeout 100
```

## Zusammenhängendes natives Labor für den Kernworkflow

`tools/model_workflow.py` verwendet dieselben Projekt-Commands in einem Wegwerfrepository. Das Labor prüft getrennte Sitzungen für Planung, Ausführung, Review und Wiederaufnahme; Vorschau und Ausführung teilen bewusst dieselbe Sitzung. Es erlaubt weder Shell noch irgendeinen Zugriff auf ein Produktprojekt. Der temporäre Agent darf höchstens die eine bekannte synthetische Zieldatei zur Einzelfreigabe anfragen. Die temporäre Policy ist damit **enger** als die Kern-Policy, nicht großzügiger.

```sh
python3 tools/model_workflow.py --opencode /pfad/zu/opencode \
  --provider ollama --model qwen3.5:2b-q8_0 --timeout 120 --fixture-freigabe
python3 tools/model_workflow.py --opencode /pfad/zu/opencode \
  --provider lmstudio --model EXAKTE-LOKALE-MODELL-ID --timeout 120 --fixture-freigabe
```

Der Schalter `--fixture-freigabe` bedeutet **ausschließlich** Zustimmung zu einem vorher vollständig definierten synthetischen Datei-Effekt. Das Labor stellt die fachliche Freigabe mit einem getrennten Command und bestätigt höchstens einen konkreten nativen Berechtigungsdialog, nach Prüfung von Aktion, Pfad, erwarteten Bytes und unverändertem Ausgangsstand. Ohne den Schalter findet keine Umsetzung statt. Wird eine fehlgeschlagene Vorschau zur isolierten Implementierungsdiagnose durch eine bereitgestellte Fixture-Projektion überbrückt, bleibt die Vorschau ein **FAIL** und der Gesamtlauf schlägt fehl. Eine solche Projektion ist keine Produktfreigabe. Die Änderung wird mit Dateidiff und unabhängigem Bytevergleich bewertet, nicht nach der Modellantwort. Bei aktivem Review werden das tatsächliche Lesen der Artefakte im Kindagenten und die Rückgabe des Befunds getrennt erfasst. Der separate Marker-Test in `model_lab.py` prüft zusätzlich einen neuen **Prozess** und einen geänderten Arbeitsstand, nicht nur eine weitere Sitzungs-ID.

**LM Studio vorbereiten:** Eine vom Maintainer bereits betriebene lokale Instanz auf `127.0.0.1:1234` verwenden. Modell im Server laden, genaue ID aus der lokalen Modellliste entnehmen, Kontext (z. B. 8192) und Quantisierung protokollieren. [LM Studio: native Modellliste](https://lmstudio.ai/docs/developer/rest/list) und [Tool Use am OpenAI-kompatiblen Endpoint](https://lmstudio.ai/docs/developer/openai-compat/tools) sind zwei verschiedene Verträge; ein erreichbarer Endpoint oder Modellname beweist nicht, dass Tool Calling funktioniert. Wenn möglich dieselben Gewichte und dieselbe Quantisierung wie mit Ollama verwenden; andernfalls keinen gepaarten Vergleich behaupten. Das Labor erwartet absichtlich einen lokalen Server ohne API-Schlüssel und installiert nichts. Die Cloud-Spalte bleibt optional und wurde nicht ausgeführt.

Für einen Ollama-Folgelauf kann `--ollama-kurzprofil` die OpenAI-kompatiblen Request-Felder `temperature: 0` und `reasoning_effort: none` explizit setzen. Das Profil ist nicht für LM Studio verallgemeinert. Die Projektion im Labor, die native Vorschau und der echte Testlauf sind separat zu protokollieren. Das [versionsgebundene OpenCode-Modellkapitel](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/models.mdx#options) beschreibt die Weitergabe von `body`-Feldern.
