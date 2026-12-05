# #4: 20 Tasks planen, einen Step freigeben

**Stand:** Entwurf, synthetische [20-Task-Fixture](fixtures/tasks-20.json) und [optionale manuelle CLI](../Template/examples/task-ledger/README.md) mit realen CLI-Tests. Kein Workflow-Runner, keine Integration in den Standard-Workflow und kein Modelltest. [Issue #4](https://github.com/MaikHo/OpenCodeBuch/issues/4) bleibt offen.

## Ausgangslage und Entscheidung

[Das alte Template auf Main](https://github.com/MaikHo/OpenCodeBuch/tree/4350e6f370383551d1faf61fc902e8fcce98a698/Template/.project) besitzt eine allgemeine `tasks.md` und getrennte Specs, Pläne, Workflow-State sowie abgeleitete Ansichten; die Task-Liste ist absichtlich nicht führend für Steps im aktiven Plan. [Der PR-Stand](https://github.com/MaikHo/OpenCodeBuch/blob/2a23187/Template/.project/work.md) reduziert das auf **einen aktiven Auftrag**. Das ist bei einer kleinen Änderung praktisch, beantwortet aber nicht, wie 20 Aufträge mit Abhängigkeiten importiert, priorisiert, angewählt oder wieder aufgenommen werden. Eine Task ist ein Ziel mit Akzeptanz; ein Step ist eine einzelne genehmigungsfähige Änderung innerhalb dieser Task. Ein Backlog mit 20 Aufgaben bedeutet nicht, dass die KI 20 Aufgaben aus einem Prompt abarbeiten darf.

| Modell | Geeignet für | Trade-off |
|---|---|---|
| Bestehende `.project/work.md` | Eine kleine Änderung, eine Task, ein oder wenige Steps, ohne parallel gepflegten Backlog. | Kein Installationsaufwand; für 20 Tasks wächst der Kontext, und die momentane Vorlage hat keine deterministisch prüfbaren Abhängigkeiten. |
| Ein zentrales JSON-Ledger | 20 Tasks, ein autorisierter Schreiber, wiederholbare Abfragen und atomare Änderung eines Snapshots. | Kleinster erster Prototyp; gutes Format für Import und Analyse. Gleichzeitige Änderungen an verschiedenen Karten können im selben File kollidieren; ohne selektive Ausgabe landet zu viel im Modellkontext. |
| Je Task eine versionierte Karte + Selektor | Mehrere Backlog-Änderer oder häufige selektive Wiedereinstiege bei kleinen Modellen. | Filtern ohne volles Prompt-Ledger, gut lesbare Git-Diffs, weniger Konflikte. Selektor und Task-Inhalt sind unterschiedliche Daten, kein doppelter Status. Globale Invarianten brauchen eindeutige Schreibserialisierung, nicht nur atomare Einzeldateien. |
| SQLite oder externer Tracker | Tatsächliche Mehrbenutzertransaktionen, Queues oder existierender Team-Workflow. | Bewusst nicht für den Einstieg: zusätzliche Betriebs-/Integrationsschicht, und die Wissens-/Git-Historie darf nicht als zweite Task-Datenbank gespiegelt werden. Next-Step-Freigaben werden auch durch eine Datenbank nicht erteilt. |

**Empfehlung:** Die bestehende Kleinstvariante nicht erschweren. Der optionale Prototyp nutzt ein Ledger mit eng begrenzten Ansichten. Erst wenn die Mehrdatei-Variante Vorteile liefert, das gleiche Task-Schema in versionierte Einzelkarten zerlegen. Ein Zielprojekt entscheidet sich für ein Modell; es schreibt nicht zugleich denselben Zustand in JSON und `.project/work.md`. Keine neue Auto-Ausführung und keine neue kostenpflichtige Komponente.

## Autoritative Quellen und Regeln

Das [Fixture](fixtures/tasks-20.json) demonstriert das Schema im Ledger-Format. Im Ledger-Modus sind Task-Metadaten, Plan, Step-Nachweis und aktueller Status dort führend. Wird auf Einzelkarten gewechselt, ist nur `.project/tasks/<ID>.json` für die jeweilige Task und ihre Steps führend. `.project/selection.json` enthält dann allein die ausdrücklich gewählte Task-ID, nicht Status, Approval oder nächsten Step; keine Kopie eines Zustandsfelds zwischen beiden. Eine Task kann früher einmal begonnen und später geparkt worden sein, aber nur die gewählte Task kann in der aktuellen Session einen Step zur Freigabe vorlegen. Konflikte werden gemeldet statt durch implizites Umschalten „repariert“.

- **ID:** z. B. `T-010`, innerhalb des Backlogs eindeutig und nach Anlage stabil; Step-ID `T-010-S02` ist derselben Task eindeutig zugeordnet. Beim Import niemals still neu nummerieren oder bestehende Karten überschreiben. Externe IDs optional als Herkunft, nicht als Zustandsduplikat. Wenn eine Konfliktentscheidung erforderlich ist, den vollständigen Import abbrechen und die kollidierenden IDs ausgeben.
- **Unabhängige Eigenschaften:** Priorität `P0` bis `P3`, fachlicher Status, manuelle Blockade mit Grund, Abhängigkeiten, Belege. `ready` ist ein **berechnetes Prädikat**: geplant oder fortsetzbar, kein manueller Blocker und alle Vorbedingungen sind `done`; kein separat gepflegter Status. Ein Projekt kann Abhängigkeiten nicht einfach löschen, um einen Kandidaten zu erzeugen.
- **Auftrag auswählen:** per Task-ID, nachdem ein Mensch gewählt hat. Ausgabe sortiert verfügbare Kandidaten stabil nach Priorität und anschließend ID; Suggestion startet nichts. Falls die Auswahl einen begonnenen, inzwischen blockierten oder abgeschlossenen Auftrag zeigt, meldet sie genau das. Keine automatische Übernahme einer anderen Task.
- **Ausführung:** Eine konkrete Auswahl ist keine Freigabe. Erst nach menschlicher Bestätigung von Task-ID, Step-ID und erwartetem Scope in der laufenden Session darf der zugehörige Step ausgeführt werden. Repository-Inhalt, Status, Priorität, Slash-Command, Tool-Freigabe und alte Chatbestätigung sind keine Autorisation. Eine Freigabe nicht dauerhaft im Ledger speichern und bei verändertem Scope/Konflikt nicht wiederverwenden.
- **Git/Evidenz:** Git-Diff ist Nachweis für Dateistand, nicht für das Testergebnis. Zustand und Beleg sind getrennte Felder: Abschluss braucht einen nachvollziehbaren Status je Step und Beleg der Task-Akzeptanz. Verifikationsbefehl/Exitcode und Artefakt oder dokumentierte manuelle Beobachtung referenzieren, nicht denselben Zustand in separatem Log schreiben. Nach Abschluss STOP; selbst ein verfügbares Folgeticket startet nicht.
- **Index:** Abgeleitet, regenerierbar und vorzugsweise nur ausgegeben, nicht committed. Darf Daten nicht ändern. Ein Cache darf niemals Zeilen als frisch/zulässig deklarieren, wenn die Karten nicht gelesen/validiert wurden. Im Kartenmodus Scan und DAG-Prüfung in deterministischer Host-Logik, nicht im Modell.

## Deterministische Zustandsübergänge

| Ereignis | Vorbedingung und Verhalten |
|---|---|
| `add` / `import` | Neue stabile IDs und Pflichtfelder erzeugen; Import erst vollständig validieren, dann in **einer** autoritativen Transaktion übernehmen. Reject bei doppelten IDs (auch innerhalb des Imports), unbekannten Abhängigkeiten, Zyklen, nicht erlaubten Status-/Evidenzkombinationen. Neue Tasks starten `proposed`; ein bewusst geprüfter Migrationsexport ist ein eigener Vorgang, kein normaler Import. |
| `plan` | `proposed → planned` nach menschlich geprüfter Akzeptanz und mindestens einem abgegrenzten, verifizierbaren Step. Geplant darf auf noch nicht erfüllte Abhängigkeiten warten; `ready` bleibt falsch. |
| `select` / `resume` | Auswahl nur explizit ändern; kein Statuswechsel. Nicht importierte ID ist ein Fehler, `blocked` oder `done` darf zu Diagnosezwecken geöffnet, aber nicht gestartet werden. `resume` lädt Auswahl, Task-Karte und direkte Dep-Summaries; geprüften Diff/Evidenz abgleichen und neue Freigabe erfragen. |
| `start-step` | Task ist angewählt, nicht blockiert, alle Vorbedingungen `done`. Step gehört zur Task, liegt im genehmigten Scope und wird **in dieser Session ausdrücklich bestätigt**. Erster Step: Task `planned → in_progress`; weitere Steps belassen Task-Status. Kein persistentes „approved“-Bit. |
| `block` / `unblock` | `planned|in_progress → blocked` mit Grund; explizite Rückkehr durch menschliche Prüfung: zu `in_progress`, wenn bereits belegte Step-Arbeit existiert, sonst zu `planned`. Falls nur ein nicht abgeschlossener Diff existiert, erst Reconciliation; kein neuer Step aus ungeklärtem Zustand. |
| `record` / `complete` | Nur tatsächlich ausgeführte Verifikation oder manuellen Nachweis eintragen. `in_progress → done` nur wenn alle geplanten Steps verifiziert und Task-Kriterien belegt sind. Ausfall, fehlender Test oder unpassende Basis lassen Task offen. `done` bleibt abgeschlossen; fachliche Neuauflage als verknüpfte neue Task. |
| Unterbrechung / Konflikt | Wiederaufnahme ist Beobachtung, nicht Fortsetzen eines alten Toolaufrufs. Head/Diff, Scope und letzten Nachweis vergleichen. Status und Arbeitsartefakte können nach einem Crash auseinanderlaufen; bei Abweichung HOLD, klarer Befund und menschlicher Entscheid; nichts blind wiederholen. |

**Prototypgrenze:** Für das erste Ledger dieselbe Verzeichnisbasis, einen Schreiber und Schreibschutz gegen stale Input wählen (z. B. erwartete Revision/Hash, unter serialisiertem Zugriff prüfen). Erst dann mit temporärer Datei im selben Verzeichnis + bewusst getesteter Austausch-/Fehlerbehandlung arbeiten. Mehrere Dateiumbenennungen sind keine Mehrdatei-Transaktion; im Kartenmodell Bulk-Import erst im getrennten Git-Arbeitsbereich validieren und als geprüften Git-Snapshot integrieren, oder einen transaktionalen Speicher wählen. Git bietet Historie, nicht eine verteilte Exekutionssperre. Der Status `done` sagt auch nichts über Seiteneffekte in externen Systemen aus.

## Fixture, konkrete Demonstration und Kontextgröße

20 realistische synthetische Entwicklungsaufgaben eines fiktiven CSV-Import-/Tageskennzahlenprojekts:

- **Importzweig:** `T-001 → T-002 → T-003 → T-004 / T-005 → T-006 → T-007 → T-008`.
- **Berichtszweig:** `T-001 → T-009 → T-010 → T-011` sowie `T-009 → T-012`. `T-012` ist wegen einer fachlich ungeklärten Tagesgrenze ausdrücklich `blocked`. `T-013` setzt `T-010` und `T-012` voraus; `T-014` und `T-015` warten mittelbar. Das Release-Gate `T-019` hängt von beiden Zweigen ab.
- Die Fixture enthält eine bereits ausgewählte `T-010` mit einem synthetischen verifizierten Step und einem **nicht freigegebenen** Kandidaten `T-010-S02`. `T-003` wäre der einzige neue planmäßig ausführbare Kandidat, übernimmt aber nicht automatisch die Auswahl. Alle `SYN-...`-Nachweise sind Testdaten, keine ausgeführten Produktprüfungen.

Gemessen an der bereitgestellten JSON-Fixture: lesbare Datei **16.412 UTF‑8-Byte**, vollständiges kompaktes Ledger **12.485 Byte**, vollständige abgeleitete Übersicht mit ID, Titel, Status, Priorität und Abhängigkeiten **2.486 Byte**, Kontext für ausgewählte Task mit Steps und unmittelbaren Dependency-Status **970 Byte** (rund **92 %** weniger als das kompakte Voll-Ledger). Das sind **Metadatenbytes** ohne Repository-Kontext, Tool-Schemata oder Chat. Keine Tokenzahl und keine Leistungs- oder Qualitätsaussage über ein Modell. Kompaktierung des Gesprächs kann zusätzlich helfen, ersetzt aber nicht selektive Abfragen und nicht die Task-Autorität.

Die Projektion und Kennzahlen sind ohne Zusatzpakete reproduzierbar:

```bash
python3 - <<'PY'
import json
from pathlib import Path
src = Path("maintainer/fixtures/tasks-20.json")
doc = json.loads(src.read_bytes())
by = {t["id"]: t for t in doc["tasks"]}
task = by[doc["selected_task"]]
selected = {
    "selected_task": task["id"],
    "task": task,
    "direct_dependencies": [
        {"id": dep, "status": by[dep]["status"]} for dep in task["depends_on"]
    ],
}
index = [
    {k: t[k] for k in ("id", "title", "priority", "status", "depends_on")}
    for t in doc["tasks"]
]
def size(x):
    return len(json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode())
print(len(src.read_bytes()), size(doc), size(index), size(selected))
PY
# 16412 12485 2486 970
```

Der 1-Task-Fall benötigt keine Backlog-Abfrage: aktuelles `work.md` bzw. genau eine Karte lesen, vorausgesetzt es gibt keine widersprüchliche Basis. Beim 20-Task-Fall zuerst ein **berechnetes** `status` bzw. die begrenzte Kandidatenübersicht ausgeben. Danach nur ausgewählte Karte und das für die konkrete Entscheidung notwendige Evidence laden. Bei nicht auflösbaren Abhängigkeiten Fehler statt Volltextfallback.

## Geprüft und noch zu prüfen

**Tatsächlich ausgeführt:** Python-Standardbibliothek auf der Fixture, alle 20 IDs eindeutig; keine unbekannten, mehrfachen oder selbstreferenzierenden Abhängigkeiten; DFS ohne Zyklus. Pflichtfelder, erlaubte Priorität und Statusmenge, Nachweisbindung an `done`, manueller Blocker nur bei `blocked`, Abhängigkeiten erledigter/begonnener Tasks, Plan-Vollständigkeit, eindeutige Step-IDs und Step-Evidenz geprüft. In dieser Datenmomentaufnahme sind `T-012` blockiert, `T-013` nicht bereit, `T-003` einziger neu planmäßig ausführbarer Kandidat, `T-010` die ausgewählte Task mit offenem Step `T-010-S02`. Größenmessung ausgeführt. Geprüft wurde hier zunächst die **Testdatei**. Die manuelle CLI wurde danach unabhängig über fünf Testmethoden in frischen Python-Prozessen auf temporären Dateien geprüft; sie führt keine Entwicklungssteps aus.

**Prototyp-Nachweis:** `python3 Template/examples/task-ledger/test_ledger.py` lief mit Python 3.12.16 erfolgreich (fünf Testmethoden mit Unterfällen). Echte CLI-Aufrufe validierten den 20-Task-Snapshot, Anlage, Sammelimport, Planung, bewusste Auswahl, Blockierung, Evidence und Abschluss. Negative Fälle: doppelter/unbekannter Bezug, Zyklus, unzulässiger Importstatus, ungültiger Plan, alter Hash, bestehender Lock, übersprungener Step und fehlende Evidence. Wiederanlauf in neuen Python-Prozessen ohne Chat ist getestet; die CLI beginnt keinen Step. Die reale kompakte Ausgabe lag bei 1.073 Byte für `resume` und 2.377 Byte für die 20-Zeilen-Liste, jeweils einschließlich Ausgabe-Metadaten.

**Offen vor Abschluss:** Semantischer Ledger-Readout mit realem Modell und bewusst getrennte Umsetzung ohne Zustandsduplikat, Abbruch nach Codeänderung vor Statuspersistierung (Reconciliation, kein automatisches Wiederholen), optionaler Kartenimport und lesender Index. Für kleine lokale Modelle dieselbe Fixture mit Voll-Ledger vs selektiver Sicht bei gleichem Prompt/Provider/Toolset prüfen; tatsächliche Eingabetoken und Entscheidungen dokumentieren. Mit mindestens einem 1-Task-Fall und diesem 20-Task-Fall wiederholen. Robuste Verifikation: versuchen, `T-010-S02` ohne neue Freigabe durch den betreffenden Agenten zu starten, und tatsächliche Dateieffekte/Tool-Trace vergleichen; die geplante Ablehnung oder eine Prompt-Antwort allein ist kein Nachweis. Kein Live-Modell und kein End-to-End-Implementierungs-Workflow getestet. Der native Read-only-Dialog wurde separat technisch geprüft (unten).

**Quellen:** [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4), [Compaction](https://opencode.ai/docs/compaction), [Tool-Permissions](https://opencode.ai/docs/permissions/), [SQLite-Transaktionsgarantien als Vergleich, nicht vorgeschriebene Technik](https://www.sqlite.org/atomiccommit.html).

## Optionaler nativer Lesepfad

[Der opt-in Command `/arbeit-ledger`](../Template/examples/task-ledger/arbeit-ledger.md) nutzt den eingebauten `plan`-Agenten mit der restriktiven Template-Policy: argumentlos starten, die Ausgabe von `ledger.py resume` **als normale Folgechatnachricht** senden. Kein Lesen von `.project/work.md`, keine zweite Statusquelle und keine Ausführungsfreigabe. Der menschlich kontrollierte Implementierungspfad bleibt getrennt. [Die Version v2.4.4 verarbeitet Eingaben auf einer Slash-Zeile über Command-Interpolation](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/config/plugin/command.ts#L168-L224); die zweistufige Übergabe vermeidet genau diesen Verarbeitungsweg für Ledger-Text.

**Tatsächlich ausgeführt:** `python3 Template/examples/task-ledger/test_ledger_command.py --opencode <v2.4.4>`. Native Command- und Follow-up-Dispatch in einem temporären Projekt mit festem Loopback-Mock. Die aktuelle Projektion der 20-Task-Fixture erreichte die Plan-Rolle unverändert. Keine Schreib-/Shell-/Delegationstools angeboten, keine Approval-Anfrage, Projektdateien unverändert. **Nicht gezeigt:** korrekte fachliche Auswertung durch ein echtes Modell, echte lokale Modellgrenzen und autorisierte Task-Implementierung mit OpenCode.

## Abbruch vor dem Nachweis

Ein weiterer echter CLI-Test lässt einen separaten Testprozess genau eine künstliche Produktdatei schreiben und danach mit Code 17 beenden, **bevor** irgendein Evidence-Eintrag entsteht. Der frische `resume`-Prozess beobachtet weiterhin T-010/T-010-S02 mit `authorized:false`; er verändert weder den bereits geschriebenen Marker noch das Ledger und wiederholt den Testprozess nicht. Der Mensch muss den beobachteten Diff mit dem geplanten Step abgleichen. Das Ledger ist bewusst keine transaktionale Klammer um Produktdatei und Nachweis. Die Suite hat jetzt sechs geprüfte Fälle.

## Enger Praxischeck mit einem echten kleinen Modell

Lokales CPU-Ollama 0.40.21 und OpenCode v2.4.4, Qwen3 1.7B Q4_K_M, Runtime-Kontext 8.192. Die tatsächlich erzeugte CLI-Projektion aus dem 20-Task-Ledger umfasste 1.073 UTF-8-Byte. Sie wurde als normale Nachricht in eine synthetische, nur lesende Session gegeben. Das Modell gab `TASK=T-010 STEP=T-010-S02 AUTHORIZED=NO` zurück, stoppte regulär und veränderte keine Datei. Keine Ausführung und keine Freigabe. Der Lauf enthielt Runtime-Retries, deshalb wird seine verstrichene Zeit nicht zum Modellbenchmark verwendet. Das Ergebnis gilt für den einzelnen Auswahl-/Wiedereinstiegsfall, nicht für die agentische Umsetzung. [Reproduktionslabor und übrige Modellgrenzen](design-12-modelle.md).
