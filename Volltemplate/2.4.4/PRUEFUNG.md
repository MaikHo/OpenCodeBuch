# Tests und Grenzen · OpenCode-Volltemplate 2.4.4

Die folgenden Aufrufe gelten für die Wurzel des **entpackten Volltemplates**, nicht für das separate Dokumentations-ZIP. Verwende Python 3; für die integrierte SQLite-Engine mindestens 3.10. Die Tests schreiben in temporäre Testverzeichnisse.

| Test aus der Wurzel des Volltemplates | Stand bei der Dokumentationsprüfung am 15.12.2026 |
| --- | --- |
| `python3 examples/task-admin/test_task_admin.py` | **15/15 bestanden.** Der Test verwendet die Python-Engine-Kopie unter `examples/task-admin/`. Diese und die aktive Engine unter `.opencode/task-admin/` sind bytegleich. |
| `python3 examples/step-preview/test_preview.py` | **5/5 bestanden.** Deterministische Markdown-Vorschau. |
| `python3 examples/ticket-intake/test_preview.py` | **8/8 bestanden.** Synthetische Eingaben liegen bei. Kein externes Ticket erzeugt. |
| `python3 examples/task-ledger/test_ledger.py` | **Nicht als Einzelpaket bestanden:** von sechs Tests endeten drei mit Fehler, weil `maintainer/fixtures/tasks-20.json` fehlt. Im ursprünglichen vollständigen Repository wurden sechs erfolgreiche Tests dokumentiert. |
| `examples/task-admin/test_native.py`, `examples/task-admin/test_model.py`, `examples/state-writer/test_state_writer.py`, `examples/task-ledger/test_ledger_command.py` | **Nicht eigenständig lauffähig:** der Start bricht wegen fehlender Host-Fixtures ab. Diese vier Programme erwarten Hilfsdateien unter `tools/` und das Layout des ursprünglichen Repositorys; je nach Test auch Daten unter `maintainer/fixtures/`. |

## Tests aus dem vollständigen Quell-Checkout

Nur wenn du bewusst einen **vollständigen** Checkout am [gepinnten Quellstand](HERKUNFT.md) prüfst, gelten die Pfade mit dem dortigen Vorlagen-Unterordner und die [Repository-Prüfanweisungen](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/MODERNISIERUNG.md). Die mitgelieferten Testprogramme wurden nicht geändert; fehlende Fixtures sind absichtlich nicht nachinstalliert. Ein grüner Test im Quell-Checkout ist kein Beleg dafür, dass der Test direkt im ZIP lauffähig ist.

## Früherer nativer Paketnachweis

Vor der Dokumentationskorrektur wurde OpenCode **2.4.4 Linux x64** mit einer temporären, an das entpackte Paket angepassten Testumgebung geprüft. Sie verwendete die ausgelieferten Agenten, das Plugin und die Engine, echte temporäre SQLite-Daten und einen kontrollierten Modell-Mock auf Loopback. Geprüft wurden unter anderem Rollenwechsel, Werkzeugangebot, Aufgabenaufnahme und Wiederaufnahme sowie die Trennung von Nachweis und menschlicher Freigabe. Dieser separate Aufbau war **nicht** der unveränderte Aufruf von `test_native.py` aus dem ZIP und liegt nicht bei.

**Grenzen:** Kein erneuter nativer OpenCode-Lauf für diese reine Dokumentationsänderung. Keine Prüfung realer Modelle, kein nativer Windows-/macOS-Test des Volltemplates und keine Prüfung realer Projektdaten. Unter Windows reichen `py -3` oder `python` allein nicht: `python3 --version` muss im Startkontext von OpenCode funktionieren. OpenCode und Python gemeinsam in WSL sind eine mögliche Alternative, keine bestätigte Windows-Abnahme.
