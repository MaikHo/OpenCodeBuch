# 4. Projekt und Template einrichten

Übernimm aus dem [Template](../Template/README.md) gezielt `AGENTS.md`, `opencode.json`, `.opencode/` und `.project/`. Führe vorhandene Regeln und Einstellungen zusammen, statt sie zu überschreiben. Insbesondere eine vorhandene `opencode.jsonc` und die neue `opencode.json` nicht als zwei konkurrierende Wahrheiten behandeln. Beispiele und Provider-Snippets sind keine Pflichtelemente.

## Von der alten Struktur wechseln

1. Den Ausgangsstand in Git sichern. Aus den bisherigen Kontext-, Architektur- und Technikdateien nur belegte, langlebige Informationen in `.project/context.md` zusammenführen.
2. Aktive Spezifikation, Plan, nächsten Step und den jüngsten Prüfbeleg in `.project/work.md` übertragen. Den alten Verlauf im bisherigen Commit oder Archiv behalten, aber nicht aus mehreren Statusdateien parallel weiterarbeiten.
3. Alte `net-*`-/`cpp-*`-Rollen und Commands nicht blind mitkopieren. Wiederverwendbare fachliche Regeln an der kleinsten sinnvollen Stelle erhalten, nicht technologiespezifische Agenten duplizieren.
4. Erst nach Einsicht in den Diff das Template einmal in einem Test-Repository ausführen. Die Installations- und Rechteprüfung in [Kapitel 15](15-governance-und-permissions.md) ist wichtiger als ein sauberer Dateibaum.

## Übernahme als überprüfbarer Diff

Bei einem bestehenden Repo zuerst seinen Git-Stand sichern und fremde Änderungen markieren. Vergleiche `AGENTS.md`, `opencode.json`, Rollen, Skills, Commands und Arbeitsakte, bevor du Dateien zusammenführst. Alte Branch-Namen, Frameworks, Testpfade und Provider nicht aus dem Beispiel übernehmen. Insbesondere keine vollständige Provider-Datei über die Projekt-Permissions kopieren.

Prüfbeispiel: Kopiere das Template in ein synthetisches Git-Repo mit einem bestehenden Agenten gleichen Namens. Bestimme, welche Konfigurationsquelle geladen wird, bevor du die Rolle nutzt. Ein Read darf nur die beabsichtigte Datei nutzen; unbekannten globalen Code oder unerwartete Berechtigungen zuerst klären. Der Skill-/Profil-Test ist unabhängig davon, ob die spätere Fachanwendung überhaupt schon kompiliert. [Praktische Migrationsschritte](../Template/docs/MODERNISIERUNG.md).

### Was aus einem bestehenden Projekt erhalten bleibt

| Vorhanden | Übernahme |
|---|---|
| `AGENTS.md` mit Buildvorgabe | Buildvorgabe behalten; die Regeln zu Vorschau, Freigabe, Nachweis und STOP ergänzen. |
| `opencode.jsonc` mit lokalem Provider | Eine gemeinsame Projektkonfiguration zusammenführen. Anschließend Provider und wirksame Permissions getrennt prüfen. |
| `activeContext.md` mit offenem Step, Plan und früherem Testergebnis | Stabile Fakten nach `.project/context.md`; ID, Scope, Prüfweg und tatsächlichen Befund **einmal** in `.project/work.md` übertragen. Unbekannte oder veraltete Befunde entsprechend markieren. Keine alte Freigabe übernehmen. |
| `.gitignore` mit projektspezifischen Einträgen | Übernehmen, nicht durch Beispiele ersetzen. Mit Diff und einer frischen Session prüfen, ob der Work-State noch nachvollziehbar und im vorgesehenen Repo sichtbar ist. |

Mehrere Aufgaben bleiben optional ein eigener Entwurf: Beim [Task-Ledger](../Template/examples/task-ledger/README.md) für dieselbe Arbeit nicht parallel einen zweiten Status in der Arbeitsakte pflegen.
