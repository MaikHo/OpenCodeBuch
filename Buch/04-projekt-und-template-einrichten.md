# 4. Projekt und Template einrichten

Übernimm aus dem [Template](../Template/README.md) gezielt `AGENTS.md`, `opencode.json`, `.opencode/` und `.project/`. Führe vorhandene Regeln und Einstellungen zusammen, statt sie zu überschreiben. Insbesondere eine vorhandene `opencode.jsonc` und die neue `opencode.json` nicht als zwei konkurrierende Wahrheiten behandeln. Beispiele und Provider-Snippets sind keine Pflichtelemente.

## Von der alten Struktur wechseln

1. Den Ausgangsstand in Git sichern. Aus den bisherigen Kontext-, Architektur- und Technikdateien nur belegte, langlebige Informationen in `.project/context.md` zusammenführen.
2. Aktive Spezifikation, Plan, nächsten Step und den jüngsten Prüfbeleg in `.project/work.md` übertragen. Den alten Verlauf im bisherigen Commit oder Archiv behalten, aber nicht aus mehreren Statusdateien parallel weiterarbeiten.
3. Alte `net-*`-/`cpp-*`-Rollen und Commands nicht blind mitkopieren. Wiederverwendbare fachliche Regeln an der kleinsten sinnvollen Stelle erhalten, nicht technology-spezifische Agenten duplizieren.
4. Erst nach Einsicht in den Diff das Template einmal in einem Test-Repository ausführen. Die Installations- und Rechteprüfung in [Kapitel 15](15-governance-und-permissions.md) ist wichtiger als ein sauberer Dateibaum.
