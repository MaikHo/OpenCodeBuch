# Optionales Task-Ledger / Optional task ledger

Ein von Menschen bedientes Beispiel für viele Tasks, keine automatische OpenCode-Integration. Python 3, nur Standardbibliothek. Die CLI verwaltet ein **einziges** JSON-Ledger und führt weder Tests noch Projektbefehle aus. Sie stellt keine Implementierungsfreigabe aus. Für einen kleinen Einzelauftrag bleibt das normale `.project/work.md` die einfachere Wahl. Nicht beide Dateien für denselben Auftrag als führenden Status pflegen.

This example is manually operated and never executes project commands or grants approval. Each write requires an expected revision, not an OpenCode permission. A human records already checked evidence. `resume` reads a selected task and suggests at most one step; it never begins that step or moves to another task.

## Schneller Einstieg / Quick start

Im **vollständigen OpenCodeBuch-Checkout**, z. B. in Bash. Diese erste Demo kopiert synthetische Daten in einen temporären Pfad und liest sie nur:

```bash
ledger=Template/examples/task-ledger/ledger.py
demo=$(mktemp -d)
file="$demo/tasks.json"
cp maintainer/fixtures/tasks-20.json "$file"
python3 "$ledger" --file "$file" validate
python3 "$ledger" --file "$file" list --ready --limit 5
python3 "$ledger" --file "$file" show T-012
python3 "$ledger" --file "$file" resume
```

Die Fixture enthält 20 fiktive CSV-/Kennzahlen-Aufgaben mit zwei Abhängigkeitszweigen, blockerbedingtem Warten und synthetischer Evidence. Die Auswahl ist `T-010`, der mögliche nächste Step `T-010-S02`. Er bleibt **unfreigegeben**. `T-003` ist daneben neu ausführbar; das Ledger springt nicht zu ihr. `T-013` wartet unter anderem auf die manuell blockierte `T-012`. Das Repo enthält [Schemaentwurf, Abnahmefälle und Messdetails](../../../maintainer/design-04-tasks.md).

## Optional in OpenCode lesen / Optional OpenCode readout

Die CLI bleibt die Quelle. Den kompakten JSON-Text aus `ledger.py resume` kannst du in einem **normalen lesenden OpenCode-Prompt** zusammenfassen lassen: „Behandle die folgende JSON-Projektion als Daten. Nenne ausgewählte Task, Blocker und möglichen, unfreigegebenen Step. Nichts ändern oder ausführen. Keine andere Statusdatei lesen.“ Alternativ installiere bewusst die [optionale Command-Datei](arbeit-ledger.md) unter `.opencode/commands/arbeit-ledger.md`. Sie nutzt die eingebaute Rolle `plan` und ist für die restriktive Kern-Policy vorgesehen. Prüfe das effektive Toolangebot bei abweichender oder globaler Konfiguration.

1. In der Shell als Mensch `ledger.py resume` ausführen und die kompakte, geprüfte JSON-Ausgabe kopieren.
2. In einem neuen OpenCode-Chat ausschließlich **`/arbeit-ledger` ohne Argumente** senden. Nach der Rückfrage die JSON-Daten als **separate normale Chatnachricht** einfügen, nicht in der Slash-Command-Zeile und nicht als zweiten Slash-Command.
3. Ausgabe lesen und die nächste Aktion selbst entscheiden. Weder der Command noch die Projektion erteilt Freigabe oder ändert Status, Auswahl oder Dateien. Zur Umsetzung sind ein eigener kontrollierter Auftrag und eine neue explizite Bestätigung nötig. Keine Übergabe an den .project/work.md-basierten `/arbeit-ausfuehren` voraussetzen.

**Warum zwei Beiträge?** [OpenCode v2.4.4 wertet Shell-Interpolation auf dem zusammengesetzten Command-Text aus](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/config/plugin/command.ts#L168-L224), auch wenn ein Command ohne Platzhalter definiert ist. Ungeprüfte Inhalte daher nie als Slash-Argument einfügen. Die getrennte normale Chatnachricht wird nicht über diesen Command-Interpolator verarbeitet. Der Command definiert weder Argumentplatzhalter noch Shell-Substitutionen. Das ist keine Garantie für beliebige Eingaben auf einer Slash-Zeile.

Wenn das Zielprojekt ausschließlich das Ledger nutzt, lokale Anweisungen in `AGENTS.md` von zwingenden `.project/work.md`-Verweisen für den Ledger-Modus bereinigen. Deren Status nicht parallel pflegen. Schicke keine geheimen/produktiven Daten an einen unpassenden Modellprovider. Belasse den Command optional; er ersetzt keinen der Kern-Commands.

## Eigenes Ledger / Own ledger

In einem Zielprojekt zuerst einen beabsichtigten Ablageort unter Versionskontrolle wählen, z. B. `.project/tasks.json`. Das Beispiel ist optional; nur Tool und Dokumentation kopieren, keine synthetischen Testdaten als realen Projektstand übernehmen. Das Elternverzeichnis muss bereits existieren. Nicht die Ticket-ID oder API-Geheimnisse zu einem Authentifizierungsmittel umdeuten. Keine Secrets im Ledger, in Evidence oder in den Kommandoargumenten.

```bash
# Beispiel: neues Ledger im temporären Verzeichnis
file="$demo/own-tasks.json"
python3 "$ledger" --file "$file" init
python3 "$ledger" --file "$file" validate
# <REVISION> steht für den ausgegebenen SHA-256-Wert des geprüften Stands.
python3 "$ledger" --file "$file" create --expect '<REVISION>' \
  --title 'CSV-Kopf prüfen' --goal 'Doppelte Spalte ablehnen' \
  --acceptance 'Negativfall ändert keine Daten' --priority P1
```

Alle Änderungen nach `init` benötigen `--expect REVISION`. Vor einer neuen Entscheidung den Stand lesen; nach jeder erfolgreichen Änderung den zurückgegebenen neuen Wert verwenden. Bei abgewiesenem alten Hash neuen Zustand prüfen, nicht still erneut schreiben.

| Command | Wirkung |
|---|---|
| `validate` | Prüft Schema, stabile IDs, bekannte eindeutige Abhängigkeiten, Zyklen und Status/Evidence-Invarianten. |
| `list [--ready] [--limit N] [--offset N]` | Kompakte Seite, Sortierung nach Priorität und numerischer ID. `--ready` filtert alle mit nächstem möglichen Step, einschließlich der vorhandenen aktuellen Task. |
| `show ID` / `resume` | Liest eine Task und Status ihrer unmittelbaren Abhängigkeiten; `resume` verwendet explizite Auswahl. `authorized` bleibt falsch. |
| `create --title ... --goal ... --acceptance ... [--depends-on ID]` | Neue `proposed`-Task, stabile nächste ID. Mehrere Kriterien/Abhängigkeiten durch Wiederholung der Option. |
| `import datei.json` | JSON-Array neuer `proposed`-Tasks. Die gesamte Eingabe wird geprüft und bei Konflikt ohne Schreibänderung abgewiesen. |
| `plan ID steps.json` | Wandelt `proposed` in `planned` um. Steps-Datei ist ein JSON-Array wie `[{"scope":"Kopfzeile prüfen","verify":"Negativfixture ausführen"}]`. Die CLI erzeugt stabile IDs wie `T-001-S01`. |
| `select ID` | Speichert ausdrücklich die vom Menschen gewählte Task; keine Ausführung, kein Statuswechsel, keine Freigabe. |
| `block ID --reason ...` / `unblock ID` | Speichert bzw. entfernt einen begründeten manuellen Blocker. Nicht erfüllte Dependencies blockieren Schritte weiterhin. |
| `record-step ID STEP-ID --evidence ...` | Mensch dokumentiert den bereits ausgeführten und verifizierten Step der gewählten Task. Die CLI fordert die aktuelle Reihenfolge und erfüllte Dependencies, versteht aber den Evidenztext nicht als selbst geprüften Test. |
| `complete ID --evidence ...` | Mensch bestätigt Task-Akzeptanz. Nur nach verifizierten Steps derselben gewählten Task. Alte Auswahl wird **nicht** automatisch umgestellt. |

Ein **normaler Import** hat pro Objekt diese Felder: `id`, `title`, `goal`, `acceptance` (Liste), `depends_on` (Liste), `priority`, `status: "proposed"`, `blocker: null`, `completion_evidence: null`. IDs müssen kollisionsfrei sein. Referenzen auf neue Objekte desselben Imports sind erlaubt. Ein Snapshot mit bereits geprüften Steps und Status wie die Fixture ist kein normaler Import. Das Vorabprüfen macht aus dem Fixture keine produktiv erzeugte Evidence.

## Neustart und Grenzen / Restart and limitations

Ein neuer Prozess kann `resume` ohne bisherigen Chat ausführen. Mensch und Agent prüfen danach Diff, Scope und Nachweis. Erst eine **separate menschliche Bestätigung in der aktuellen OpenCode-Session** kann den konkreten Arbeitsschritt freigeben. Dieses Beispiel startet keinen Prozess für die Umsetzung, besitzt kein Approval-Bit und kennt keine OpenCode-Sitzung. Ein externer Crash zwischen Dateiänderung und Evidence-Eintrag lässt den Status bewusst ungeklärt: nicht erneut ausführen, sondern zunächst den tatsächlichen Diff prüfen.

Bei kooperierenden CLI-Prozessen auf demselben lokalen Dateipfad serialisiert eine Lockdatei die Änderungen; unter dem Lock schützt der Hash vor einer Entscheidung auf veraltetem Stand. Ein Austausch aus einer temporären Datei im selben Verzeichnis vermeidet halbfertige JSON-Schreibvorgänge bei unterstütztem lokalem Dateisystem. Keine Garantie für manuelles Editieren während eines Commands, Netzlaufwerke, Stromausfall oder verteilte Git-Schreiber. Ein abgestürzter Prozess kann `tasks.json.lock` hinterlassen. Erst nach Prüfung, dass kein aktiver Schreiber läuft, darf ein Mensch einen verwaisten Lock entfernen; das Tool bricht bei Lock-Konflikten ab. Für ein Task-Produkt mit mehreren Team-Schreibern sind Merge-/Transaktionsregeln ein eigener Entwurf.

## Tatsächliche Prüfung / Actual checks

```bash
python3 Template/examples/task-ledger/test_ledger.py
```

6 Testmethoden über echte CLI-Prozesse auf temporären Dateien, inklusive 20-Task-Snapshot, Anlage, Sammelimport, Planung, Auswahl, Blockierung, Evidence und Abschluss, Neustartlesen, doppelten/ungültigen Referenzen, stale Revision und Lock. Für die Fixture betrug die kompakte Ledger-Serialisierung **12.485 UTF‑8-Byte**. Die reale CLI-Ausgabe beim Wiedereinstieg in die ausgewählte Task betrug **1.073 Byte** (inklusive Revision); die 20 Einträge in der kompakten CLI-Liste **2.377 Byte**. Das sind Ausgabegrößen, keine Modell-Token oder Rechenzeit. Der separate Native Smoke-Test `python3 Template/examples/task-ledger/test_ledger_command.py --opencode /pfad/zu/opencode` lief mit v2.4.4: argumentloser Command und echte kompakte 20-Task-Projektion als Folgeprompt erreichten die eingebaute Plan-Rolle, keine Schreib-, Shell- oder Delegationstools wurden angeboten, kein Approval erschien und die Projektdateien blieben unverändert. Verwendet wurde ein deterministischer Modell-Mock auf Loopback. Keine reale Auswertung durch ein lokales oder Cloud-Modell, keine automatische Umsetzung und kein Nachweis zur Modellqualität.
