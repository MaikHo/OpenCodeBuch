# #6: Native Lesepfade mit synthetischen Projektdaten

Stand: 2026-12-04, Basis `bd2e9c8`. Ergänzung zur [Alt-Neu-Matrix](audit-06-commands.md), nicht zu verwechseln mit dem [reinen Dispatch-Smoke](../tools/command_fixture.py).

## Ausgeführt

Der [Test](../tools/command_semantics_fixture.py) hat drei echte Aufrufe über OpenCodes [`session.command` API](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/protocol/src/groups/session.ts) gestartet. Die Session begann jeweils in `projekt-step`. Die native Command-Auflösung wechselte zu `projekt-plan`, übergab das konkrete Argument und führte die durch den deterministischen SSE-Loopback-Anbieter angeforderten nativen `read`-Aufrufe aus.

| Command | Beobachteter Pfad | Ergebnis im Test |
|---|---|---|
| `/repo-inventory` | `AGENTS.md`, `.project/context.md`, `modules/catalog/Catalog.csproj`, `modules/catalog/Program.cs` | Getrennt korrelierte Read-Rückgaben mit Dateipfad, `net8.0` und dem Einstiegspunkt; persistierte Fixture-Zusammenfassung nennt Pfade und behauptet keinen Build. |
| `/bug-dataflow` | `AGENTS.md`, `.project/work.md`, `ui/CounterView.cs`, `ui/CounterViewModel.cs`, `domain/CounterState.cs` | Read-Rückgaben zeigen die Spur von `Increment(delta)` bis `Value += delta + 1`. Der kontrollierte Rückgabetext verweist auf die betroffenen Pfade und trennt das vorgeschlagene manuelle Szenario vom nicht ausgeführten Test. |
| `/git-checkpoint` | `.project/work.md` zu T-010, keine bereitgestellten Git-Artefakte | Fehlender Nachweis als eigener Testfall: nativer Arbeitsstand gelesen, Fixture-Antwort fordert Status, Diffs und Commit an und kennzeichnet den Step nicht als verifiziert. OpenCode führt dazu keine Git-Befehle aus. |

Der Test prüft **Funktionsargument, Tool-Aufruf-ID, erwarteten Pfad und Inhalt der nativen Tool-Antwort**. Persistenz allein oder ein Marker im Benutzertext reicht nicht. Keine der drei Sessions bot Edit, Write, Patch, Shell, Code Mode oder modellseitige Delegation an; keine Kind-Session entstand. Aus den erwarteten Read-Aufrufen war die absichtlich anderweitig geänderte Datei `reports/control.txt` ausgeschlossen, ihr Inhaltsmarker gelangte nicht zum Anbieter. Vor/nach jedem Command verglich der externe Testtreiber Projektbytes, Git-Status, gestagten und ungestagten Diff sowie HEAD. Der absichtlich vorhandene Fremd-Diff blieb unangetastet.

## Reproduzieren und einordnen

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/command_semantics_fixture.py \
  --opencode /pfad/zur/opencode-v2.4.4/opencode
```

**Lokal bestanden:** Linux x64, Python 3.12.16; [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4), Linux-x64-Archiv SHA-256 `c70a43cb2fbbf9724aaba2c7fa47124f5af434f382083fab01508e08ed51c93c`. Das Archiv mit `sha256sum` geprüft. Es werden ein frisches HOME/XDG, temporäres Projekt und eine Byte-/Git-Kontrollaufnahme verwendet. Der Testanbieter hört nur auf Loopback und nutzt keinen Modell-API-Key.

**Grenze:** Der Testanbieter entscheidet nicht selbst über Scope, Suche, Diagnose oder Formulierung. Reads und Antworten sind testprogrammiert, die gelieferten Dateiinhalte und Native-Tool-Ausführung sind real. Das zeigt Verdrahtung, Rollenwechsel, Evidence-Transport und unveränderten Zustand in diesen Szenarien; es beweist weder fachliche Modellqualität noch einen erzwungenen Scope gegen ein abweichendes Modell. Nicht ausgeführt: echte Ollama-/LM-Studio-/Cloud-Inferenz, Ausführung des synthetischen C#-Codes, Windows und macOS. Separat geprüft werden [Review](audit-11-review.md) und [Freigaben](runtime-10-evidence.md).

Quellen: [Issue #6](https://github.com/MaikHo/OpenCodeBuch/issues/6) · [OpenCode v2.4.4: Commands](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/commands.mdx) · [Tools: Read](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/tools.mdx#read).
