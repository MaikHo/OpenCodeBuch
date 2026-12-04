# Modernisierung auf OpenCode v2

Arbeitsbranch: `dot/modernisierung` · Ausgangsstand: `4350e6f370383551d1faf61fc902e8fcce98a698` · Zielversion: [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4), überprüft am 4. Dezember 2026.

## Bestandsaufnahme und Entscheidung

Der bisherige Kern setzt auf Spec → Plan → einzeln freigegebenen Step → Verifikation → STOP. Persistenz verdoppelte sich jedoch über Plan, Arbeits-YAML, Active Context, Resume und Checkpoints. 15 Agenten, 20 Commands und 10 Kern-Skills verteilten denselben Prozess auf viele Einstiegspunkte. Die Provider-Beispiele duplizierten V1-Permissions.

Der erste PR hat den Kern auf wenige Rollen, Commands und Skills sowie zwei dauerhafte Projektdateien und eine providerneutrale V2-Policy reduziert. Die Nachprüfung bewertet jede verlorene Fähigkeit einzeln. Der aktuelle Stand trennt lesende Step-Vorschau und ausdrücklich menschlichen Wechsel zur Umsetzungsrolle. Tests und Arbeitsnachweis bleiben von der Schreibrolle unabhängig. Technologieregeln und Tests bleiben Eigentum des Zielprojekts. Keine automatischen Subagenten-Kaskaden und keine MCP-/Plugin-Pflicht.

Die Entscheidungsgründe und Zuordnung der alten Namen stehen in [Template-Migration](Template/docs/MODERNISIERUNG.md). [Deutsch](Buch/INHALT.md) und [Englisch](Book_EN/CONTENTS.md) behalten die alten Kapitelpfade und ergänzen Integrationen und ein Abnahmelabor. Die MIT-Lizenz wurde gegen den Ausgangscommit verglichen und ist bytegleich.

## Fertiggestellte Etappen

- [x] Ausgangsstand, Release-Artefakt, V2-Dokumentation und Schema abgeglichen.
- [x] Template umgesetzt; Provider-Profile von der V2-Policy getrennt.
- [x] Buchfassungen, Template-Dokumentation und Migration auf den tatsächlichen Kern abgestimmt.
- [x] Reproduzierbare Prüfungen für Template, Docs und ausgewählte Skripte hinzugefügt und ausgeführt.
- [x] Änderungen für Übernahme von diesem Branch vorbereitet. Merge bleibt beim Maintainer.

## Ausgeführte Prüfungen

**Umgebung:** Linux x86_64, Python 3.12, Git, Shell; OpenCode-Binärdatei v2.4.4 aus dem Release-Tag. Ihr SHA-256 wurde gegen das Digest der GitHub-Release-API geprüft. Die OpenCode-Checks verwenden ein isoliertes temporäres Projekt und eine eigene Konfigurations-/Datenumgebung.

| Prüfung | Beobachtung |
|---|---|
| `python3 tools/check.py` | V2-JSON, Template-Inventar, Kapitelnummern beider Sprachen, lokale Markdown-Dateipfade und Bash-Syntax geprüft. |
| Text-Chunking und Logfilter | Echter Lauf: Wiederverwendung des Laufordners und fehlende Ergebnisse werden abgelehnt; fremdes Chunks-Ergebnis gelangt nicht in die Ausgabe. Python-Logfilter mit synthetischem Log ausgeführt. |
| `python3 tools/check.py --opencode /pfad/zu/opencode` | CLI lädt Projektkonfiguration und die aktuell erforderlichen Rollen, Commands und Skills. Regeln der aufgelösten Rollen stichprobenartig ausgewertet. |
| Lokaler Streaming-Durchstich | Dieselbe CLI lieferte über eine deterministische OpenAI-kompatible Loopback-Fixture den erwarteten Marker. Kein echter LLM-Aufruf und kein Cloudkonto. |
| Git-Diff und Lizenz | `git diff --check` und Vergleich der Lizenz mit dem Ausgangscommit. |

**Nicht ausgeführt:** echte lokale Ollama-/LM-Studio-Modelle, Cloud-Provider, interaktive Tool-Freigaben, produktive MCP- und Plugin-Aufrufe, OCR-/Office-Läufe sowie PowerShell-/Batch-Läufe. Der Policy-Test prüft aufgelöste Regeln, nicht deren vollständige Durchsetzung für beliebige reale Prozesse. Keine Qualitätsgarantie für kleine Modelle; siehe [Modell- und Workflow-Labor](Buch/24-labor-und-technische-abnahme.md).

## Wiedereinstieg

Branch auschecken, Git-Stand und Prüftabelle vergleichen. In einem Wegwerfprojekt mit dem gewünschten Modell das [Labor](Buch/24-labor-und-technische-abnahme.md) ausführen. Read, abgelehnten Schritt, bestätigten Schritt und Neustart separat nachweisen; Ergebnisse in der tatsächlichen Projektakte, nicht im Chat festhalten. Keine Modelle, Cloud-Abos oder Add-ons für die Repo-Prüfungen erforderlich.

## Nachprüfung nach dem ersten PR

Die erste Implementierung ist die Vergleichsbasis, nicht die endgültige Abnahme. [Arbeitsstand zu #2–#13](maintainer/ARBEITSSTAND.md) enthält Reihenfolge, Abhängigkeiten, Prüfkriterien und Wiederaufnahme.
