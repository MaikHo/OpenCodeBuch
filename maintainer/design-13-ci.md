# #13: Automatische Qualitätskontrolle

[Issue #13](https://github.com/MaikHo/OpenCodeBuch/issues/13) · [Workflow](../.github/workflows/quality.yml)

## Welche Nachweise entstehen?

| Auslöser / Lauf | Nachweis | Grenze |
|---|---|---|
| PR mit Ziel `main`, Push auf `main` oder `dot/modernisierung` | Linux und macOS: `python3 tools/check.py` prüft Template-Verträge, relative Dokumentpfade, DE/EN-Kapitelstruktur, Bash-Syntax, den Python-Logfilter sowie den POSIX-Chunk-Ablauf inklusive unvollständiger, bereits verwendeter und veralteter Ergebnisse. | Strukturprüfung ist keine semantische Übersetzungs- oder Modellprüfung. Bash-Parsen ist keine Ausführung der OCR-/PDF-Labore. |
| Dieselben Ereignisse, Windows | PowerShell-AST für beide Beispiele; beide Inventarvarianten mit synthetischen Testdateien und fehlendem Pfad; beide Git-Checkpoint-Varianten in einem leeren temporären lokalen Git-Repository. | Kein Volltest von OpenCode, POSIX-Schritten, WSL oder PowerShell 5.1. Die Checkpoints werden hier auf dem fehlerfreien Pfad ausgeführt; die Weitergabe von Fehlern bei jedem einzelnen Git-Unterbefehl ist nicht belegt. |
| Manuell, Eingabe `native: true`, Ubuntu x64 | Offizielles OpenCode-2.4.4-Archiv laden, SHA-256 vor Entpacken prüfen; `tools/check.py --opencode …` prüft native Konfiguration, Discovery, ausgewählte aufgelöste Berechtigungen und einen deterministischen Modellstream über Loopback. | Keine reale Modellinferenz, keine Hosted-Provider-Zugangsdaten, keine Aussage über native macOS-/Windows-Kompatibilität. Details zu zusätzlichen Command-, Review- und Freigabe-Fixtures nur nach eigener tatsächlicher Ausführung berichten. |

## Entscheidungen

- `pull_request`, nicht `pull_request_target`. Tests von PR-Quellcode laufen mit lediglich `contents: read`, Checkout persistiert keine Credentials, keine Projekt-Secrets, kein Upload, kein Schreibzugriff auf Git, PR oder Issues. Für die Beispiele werden keine kostenpflichtigen Dienste oder selbst gehosteten Runner eingerichtet. Die standardmäßigen GitHub-Runner bleiben Voraussetzung; Image-Updates der festen OS-Labels sind nicht ausgeschlossen.
- Immutable Action-Pins zu den offiziellen Release-Tags: [checkout v6.1.0](https://github.com/actions/checkout/releases/tag/v6.1.0) (`d23441a48e516b6c34aea4fa41551a30e30af803`) und [setup-python v6.3.0](https://github.com/actions/setup-python/releases/tag/v6.3.0) (`ece7cb06caefa5fff74198d8649806c4678c61a1`). Python ist auf Patchlevel `3.13.11` festgelegt. Die Basissuite verwendet die Standardbibliothek.
- Native CLI separat: Der Download ist über 100 MB groß und nicht nötig für jede Dokumentkorrektur. Plattform und Release-Datei sind explizit: [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4), Linux x64; SHA-256 `c70a43cb2fbbf9724aaba2c7fa47124f5af434f382083fab01508e08ed51c93c`. Schon ein abweichendes Byte führt zum Abbruch. Für die manuelle Auswahl muss GitHub den Workflow auf dem Default-Branch kennen; dieser Branch-Nachweis behauptet nicht, dass die Schaltfläche schon vor dem Merge funktioniert.
- Relevante Funktionsverträge besser als starre Soll-Anzahlen: Pflichtfähigkeiten nach Rollen, Commands und Skills prüfen, die für den dokumentierten Workflow tatsächlich gebraucht werden. Zusätzliche Erweiterungen sollen nicht allein wegen ihrer Anzahl die Basissuite brechen. Plattformübergreifend werden Syntax, Ausführung und fachliches Ergebnis getrennt ausgewiesen.

## Prüfprotokoll der Umsetzung

- Lokal, **Linux x86_64 / Python 3.12.16**: Workflow-YAML geladen; Aktionen, Trigger und Token-Rechte geprüft; `actionlint 1.7.11` und `bash -n` für alle Bash-Blöcke bestanden.
- Lokal, Linux x86_64: Der exakte Download-Schritt des Workflows prüfte die SHA-256-Summe, entpackte das offizielle Binary und bestätigte die Ausführbarkeit. `python3 tools/check.py` und die native Variante mit OpenCode 2.4.4 bestanden (einschließlich lokaler deterministischer Streaming-Fixture). Diese lokalen Python-Läufe verwenden nicht den in GitHub konfigurierten Python-Patchlevel.
- **Nicht lokal ausgeführt:** PowerShell-/Batch-Windows-Job, macOS-Job und kein GitHub-gehosteter Workflow-Lauf. Diese Jobs sind Prüfungen, keine bereits bestätigte Kompatibilitätsaussage. Nicht Teil dieses Nachweises: echter lokaler oder Cloud-Modellanbieter, native OpenCode-CLI unter macOS/Windows, OCR-/PDF-Werkzeugkette und vollständige fachliche Übereinstimmung der Sprachausgaben.

Quellen: [GitHub: sichere Verwendung von Actions](https://docs.github.com/en/actions/reference/security/secure-use) · [Workflow-Syntax und Berechtigungen](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions#permissions) · [Standard-Runner](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) · [workflow_dispatch](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow).

## Integration der neuen Verhaltensverträge

Die PR- und Push-Basis führt neben den vorhandenen Prüfungen die Ledger-CLI-Tests und die zwei Kontextmessungen aus. Der optionale manuelle Linux-Job umfasst zusätzlich echten Command-Dispatch, Review, Rollenübergang/Toolentscheidungen, explizite Skill-Ladung und unabhängige Kontext-Sessions mit lokaler deterministischer Fixture. Dieser Job braucht keine Credentials und misst keine Qualität eines echten LLM. Die neue Workflow-Datei muss auf dem Default-Branch verfügbar sein, bevor reguläres `workflow_dispatch` darüber zuverlässig genutzt werden kann; PR-/Push-Läufe sind davon getrennt.

Die Smoke-Fälle sind auf Linux vor dem Einchecken ausgeführt worden. Erst konkrete GitHub-Run-URLs belegen die gehosteten Jobs und die anderen Plattformen; lokale YAML- und Bash-Prüfungen zählen nicht als deren Ausführung.

## Gehostete Erstläufe

Für den gepushten Workflow-Stand `79a98ed03b874886c484f96cd01391f8d5e6a20e` lief die Matrix tatsächlich auf GitHub:

- [Pull-Request-Lauf 47436012759](https://github.com/MaikHo/OpenCodeBuch/actions/runs/47436012759): Ubuntu 24.04, macOS 15 und Windows-Skript-Smoke jeweils **success**.
- [Push-Lauf 47436012856](https://github.com/MaikHo/OpenCodeBuch/actions/runs/47436012856): dieselben drei Jobs **success**.

Der manuelle native Linux-Job wurde in beiden automatischen Runs erwartungsgemäß **übersprungen**. Die darin referenzierten nativen Testskripte wurden separat lokal mit dem gepinnten OpenCode v2.4.4 ausgeführt. Damit sind die ausgeführten Repository- und Windows-Skriptprüfungen plattformbezogen nachgewiesen; keine Aussage über native OpenCode-/Modellläufe auf macOS oder Windows.
