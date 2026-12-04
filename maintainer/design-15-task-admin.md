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
