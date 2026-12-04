# Modernisierung auf OpenCode v2

Arbeitsbranch: `dot/modernisierung` · Ausgangsstand: `4350e6f370383551d1faf61fc902e8fcce98a698` · Zielversion: [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4), überprüft am 4. Dezember 2026.

## Bestandsaufnahme

Der bisherige Kern setzt auf Spec → Plan → einzeln freigegebenen Step → Verifikation → STOP. Persistenz verdoppelt sich jedoch über Plan, Arbeits-YAML, Active Context, Resume und Checkpoints. 15 Agenten, 20 Commands und 10 Kern-Skills verteilen denselben Prozess auf viele Einstiegspunkte. Die Provider-Beispiele duplizieren V1-Permissions. Die Buchfassungen enthalten wertvolle technische Entscheidungen, die nicht verloren gehen sollen.

## Beschlossene Richtung

- Native V2-Konfiguration im Projektroot; keine Pflicht zu Plugins, MCP, Skripten oder Tools außerhalb OpenCode.
- Wenige Rollen, Shortcuts und Skills; persistenter Kontext und Arbeitszustand in kleinen Markdown-Dateien. Die Freigabe des Menschen wird nicht aus einem Statusfeld abgeleitet.
- Lokale und Cloud-Provider getrennt vom Workflow einrichten. Optionale Beispiele bleiben als Beispiele erkennbar.
- DE und EN gemeinsam gegen die reale Template-Struktur prüfen. MIT-Lizenz unverändert lassen.

## Stand

- [x] Ausgangsstand und aktuelle Upstream-Version identifiziert.
- [ ] Template und Migrationstexte umgesetzt.
- [ ] Beide Buchfassungen gegengeprüft.
- [ ] Reproduzierbare Tests ausgeführt und Grenzen dokumentiert.
- [ ] Pull Request an `main` geöffnet; Merge bleibt beim Maintainer.

## Wiedereinstieg

Arbeitsbranch lesen, Commit-Verlauf und die Prüfschritte dieses Dokuments abgleichen. Aktuelle offene Aufgaben zuerst an ihrem tatsächlichen Git-Stand verifizieren. Nie einen Test abhaken, nur weil die Dokumentation ihn beschreibt.
