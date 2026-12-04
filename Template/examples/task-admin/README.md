# Optionale KI-Aufgabenverwaltung

Die KI erfasst, strukturiert, priorisiert und pflegt Aufgaben in einer persistenten Akte. Du entscheidest über unklare Anforderungen, den Umfang der Umsetzung und die endgültige Abnahme. Keine kopierten Ledger-Projektionen und keine manuellen Status-, Nachweis- oder Archivbefehle im normalen OpenCode-Ablauf.

Das Beispiel ist eine **bewusst aktivierbare Alternative** zum [manuell geführten JSON-Aufgabenbuch](../task-ledger/README.md), kein Austausch der Standardvorlage. Verwende für denselben Auftrag nur **eine** maßgebliche Akte. Die Standardbefehle rund um `.project/work.md` werden nicht automatisch auf diese Akte umgestellt.

## Installation und Grenzen der Rechte

Voraussetzungen: OpenCode **2.4.4**, Python **3.10+** auf dem Pfad und ein bereits vorhandener Projektordner `.project/`. Prüfe vor dem Kopieren das [Overlay samt Installationshinweisen](overlay/README.md) und die [Python-Engine](task_admin.py). Beides ist ausführbarer Projektcode. Nicht aus ungeprüften Branches oder fremden Arbeitskopien laden.

1. Übernimm ausschließlich die Inhalte des [Overlay-Verzeichnisses](overlay/) in dein Projekt und kopiere `task_admin.py` nach `.opencode/task-admin/task_admin.py`. Keine vorhandenen Agenten oder Einstellungen überschreiben. Die Laufzeitdateien `.project/tasks.sqlite`, `.project/tasks.sqlite-journal`, `.project/tasks.sqlite-wal` und `.project/tasks.sqlite-shm` lokal halten, nicht in Git einchecken. Starte OpenCode neu.
2. Prüfe `opencode debug config` und `opencode debug agents`. `projekt-plan` bleibt Standard. Wähle bewusst `projekt-aufgabenpflege` für Aufgaben und Status oder `projekt-nachweispflege` für einen vorhandenen Prüfbeleg. Die Aufgabenpflege soll nur `aufgabenverwaltung`, `aufgabe_anlegen` und `aufgabe_status_setzen` sehen. Die Nachweispflege soll nur `nachweis_stand` und `nachweis_melden` sehen. Keine dieser Rollen darf Projektdateien ändern, Shell-Befehle ausführen oder delegieren. Bei anderen effektiven Rechten Integration nicht verwenden.
3. Verwende **normale Chatnachrichten** in der passenden Rolle, keine fremden Inhalte als Slash-Command-Argumente. Die Rollenwahl ist bewusster als ein automatisch von einem anderen Agenten ausgelöster Command.

Die Plug-in-Schnittstelle bietet keine fachliche Freigabe und keinen Pfadparameter. Die lokal gestartete Python-Anwendung arbeitet auf einer festen SQLite-Akte und interpretiert Prüfbefehle als **Text**, nicht als Befehl. Die gesonderte menschliche CLI ist keine Authentifizierung: Wer auf Betriebssystem-Ebene die Datenbank oder das Plug-in ändern oder die CLI beliebig starten kann, liegt außerhalb dieser Vertrauensgrenze. Nicht zusammen mit ungeprüften globalen Richtlinien, frei zugänglicher Shell oder nicht vertrauenswürdigen Git-Änderungen an Agentencode betreiben.

## Beispiel: von der Anforderung bis zum Archiv

1. **Aufnehmen.** In `projekt-aufgabenpflege`: „Erfasse für den CSV-Import Aufgaben für Kopfzeilenprüfung, Fehlermeldungen und Regressionstest. Verknüpfe Abhängigkeiten und schlage den wichtigsten freien Schritt vor. Frag mich bei einer unklaren fachlichen Annahme.“ Die Rolle liest den Stand, bildet strukturierte Tasks und speichert sie. Für einzelne Aufgaben kann sie das kürzere Werkzeug `aufgabe_anlegen` statt der Sammelaufnahme nutzen. Das Werkzeug erwartet die aktuelle Revision neben den Task-Feldern und lehnt fehlende oder alte Revisionen ab. Weitere Klarstellungen in natürlicher Sprache reichen; die Rolle kann noch nicht freigegebene Tasks überarbeiten und muss Konflikte aktiv prüfen.
2. **Umfang genehmigen.** Du prüfst die konkrete Änderung samt erwartetem Test. Bestätige nur diesen Scope bewusst im Terminal des Projekts, z. B. `python3 .opencode/task-admin/task_admin.py human authorize T-001`. Der Dialog zeigt den Stand und fordert die Task-ID sowie eine Begründung an. Übergib den genehmigten Scope an den separaten, bei dir kontrollierten Umsetzungskanal. Der Eintrag in der Akte schaltet keine OpenCode-Rechte frei und startet keine Umsetzung. Wenn du dafür die unveränderten Kernbefehle verwendest, benötigen diese weiterhin einen passenden, lesenden Schritt in `.project/work.md` und die ausdrückliche Bestätigung in derselben OpenCode-Sitzung. Dieser kleine Handoff ist noch nicht automatisiert. Führe in der Markdown-Akte keinen zweiten Statusverlauf; maßgeblich für Verwaltung bleibt SQLite.
3. **Status und Tests erfassen.** Sage in der Aufgabenpflege z. B. „T-001 ist nach meiner Freigabe begonnen“. Für den Status verwendet sie `aufgabe_status_setzen` mit Task-ID, Revision, neuem Status und Begründung. Für einen tatsächlichen Prüfbeleg wechsle zur Nachweispflege. Beispiel: „Der CSV-Test für T-001 lief mit Exitcode 0; Beleg: CSV-FIXTURE-1.“ Sie liest den Task und speichert den Beleg auf genau dieser Revision. Task-ID und Revision muss sie beim Schreiben nicht erneut erzeugen. Status, Archiv oder Testausführung sind in dieser Rolle nicht verfügbar. Ohne gesehenen Testlauf meldet sie `not_run`, keinen erfundenen Erfolg. Eine fehlende Meldung nach einem Abbruch bedeutet **nicht**, dass die Änderung nie passiert ist: erst den tatsächlichen Diff und Teststand lesen, nicht blind erneut ausführen.
4. **Prüfen und abnehmen.** Du prüfst Diff, Testprotokoll und gemeldeten Stand. `python3 .opencode/task-admin/task_admin.py human accept T-001` bindet die ausdrückliche Abnahme an die gezeigten Daten. Bei geänderten Revisionen zeigt der nächste Versuch den frischen Stand. Falls nötig, lässt sich eine bestehende Freigabe mit `human revoke T-001` widerrufen; der Widerruf in der Akte beendet keine bereits laufende OpenCode-Sitzung. Diese separat stoppen.
5. **Archiv und Neustart.** In der Aufgabenpflege: „Archiviere abgenommene Aufgaben und schlage die nächste freie vor.“ Die KI archiviert nur menschlich abgenommene Tasks. Deren IDs, Historie und Abhängigkeiten bleiben in der Datenbank. Nach einem Neustart genügt in derselben Projektarbeitskopie: „Lies die Akte und schlage die nächste sinnvolle Aktion vor.“ Keine implizite Genehmigung aus einem früheren Chat; vorhandene Freigabedaten sind Nachweise, keine Session-Policy.

Es gibt keine automatische Übergabe von einer OpenCode-Umsetzungssitzung an diese Pflegerolle. Wenn ein anderes Modell oder eine andere Sitzung implementiert, muss der Nachweis übergeben werden. Hier übernimmt die KI **die Verwaltung**, nicht die Übertragung oder die fachliche Abnahme der Implementierung. Lokale Modelle können insbesondere bei vielen Anforderungen unplausible Abhängigkeiten angeben; die Engine prüft Zyklen, IDs und Zustände, nicht die fachliche Korrektheit eines Plans.

## Format, Ablösung und Sicherung

- Die Engine führt eine transaktionale SQLite-Akte mit Schema und Revision, Task-ID, Titel, Scope, geplanter Prüfung, Priorität (1–100), Abhängigkeiten, Zustand, Freigabe, gemeldeten Nachweisen und Änderungsverlauf. Gleichzeitige Schreiber dürfen keine Änderung auf veraltetem Stand übernehmen. Identische Aufnahmen und zuletzt identische Nachweise werden nicht mehrfach eingetragen. Beim Neuplanen bleiben vorherige Scope-Daten erhalten.
- Vorgeschlagen wird laufende Arbeit ohne ausstehende Abnahme; anschließend höhere Priorität, mehr direkte offene Folgeaufgaben und stabile ID. Abhängigkeiten gelten erst nach menschlicher Abnahme als erfüllt, auch wenn ein Task danach archiviert wurde.
- Das bisherige JSON-Ledger nicht löschen oder parallel fortschreiben. Vor einer Migration dessen Revision sichern. Lass die KI **offene** Aufgaben aus einer geprüften Aufgabenauswahl mit stabilen IDs, Zielen, Abhängigkeiten und geplanten Prüfungen neu erfassen. Wenn offene Tasks von bereits erledigten abhängen, die erfüllte Voraussetzung in den neuen Scope aufnehmen und diese Ablösung einmal überprüfen. Frühere Status, Schritte und Nachweise bleiben im alten Ledger lesbar; es wird keine alte Genehmigung importiert und kein abgeschlossener Task erneut ausgeführt. Eine verlustfreie automatisierte Konvertierung ist nicht Teil dieses Beispiels.
- Die SQLite-Datei ist lokal, nicht zwischen Klonen automatisch synchron. Vor Rechnerwechsel die Akte mit der SQLite-Backup-API sichern oder OpenCode und alle Schreiber beenden und die konsistente Akte kopieren. Für Multi-Worktree-/Team-Synchronisierung wäre ein gesonderter Entwurf nötig. Der Gewinn gegenüber dem alten JSON ist Transaktionssicherheit für lokale Schreiber; der Preis sind fehlende normale Git-Diffs der Arbeitsakte und ein ausführbares optionales Plug-in.

## Prüfungen

```bash
python3 Template/examples/task-admin/test_task_admin.py
python3 Template/examples/task-admin/test_native.py --opencode /pfad/zu/opencode
# Optional: bereits lokal bereitgestelltes Modell; keine Cloud-URL.
python3 Template/examples/task-admin/test_model.py --opencode /pfad/zu/opencode \
  --url http://127.0.0.1:11434/v1 --model qwen3:1.7b
# Diagnose getrennt: eine Zeile lesen und genau eine weitere aufnehmen.
python3 Template/examples/task-admin/test_model.py --opencode /pfad/zu/opencode \
  --url http://127.0.0.1:11434/v1 --model qwen3:1.7b --isoliert --ohne-thinking --einzelwerkzeug
# Nur die isolierte Nachweisrolle mit vorbereiteter Test-Akte prüfen:
python3 Template/examples/task-admin/test_model.py --opencode /pfad/zu/opencode \
  --url http://127.0.0.1:11434/v1 --model qwen3:1.7b --nachweisprobe --ohne-thinking --temperatur 0
```

Die Echtmodell-Diagnose arbeitet ausschließlich auf einer temporären synthetischen Akte und einem Loopback-Endpoint. Sie zählt angebotene und tatsächlich strukturierte Tool-Aufrufe, Argumentbytes und zurückgesandte Tool-Resultate, ohne Chat- oder Tool-Inhalte zu protokollieren. `--ohne-thinking` setzt den Ollama-kompatiblen HTTP-Parameter `reasoning_effort=none`; verwende ihn nicht ungeprüft bei anderen Anbietern.

Der CLI-Test verwendet getrennte Prozesse, 20 synthetische Tasks samt Abhängigkeiten und prüft Wiederaufnahme ohne vorherigen Chat, Blockierung, Priorität, Kollisionen, Widerruf, Nachweise, Abnahme, Archivierung und Wiederholung. Eine native Fixture prüft separat das tatsächliche Tool-Angebot und die Schutzgrenzen; beides ist kein Nachweis der fachlichen Qualität eines Modells. Die [Architekturentscheidung und tatsächlichen Ergebnisse](../../../maintainer/design-15-task-admin.md) führen die Ebenen getrennt auf.
