# 14. LSP, Compiler und Build sind nicht dasselbe

| Signal | Erkennt | Beweist nicht |
|---|---|---|
| LSP / Editor | Symbole, Diag­nosen im Workspace, Navigation. | Einen sauberen Build in der Zielumgebung. |
| Compiler / Build | Syntax, Typen und die konfigurierte Buildkette für dieses Ziel. | Komponentenverhalten, Plattformintegration, fachliche Korrektheit. |
| Tests | Die ausgeführten Erwartungen für Daten und Plattform des Laufs. | Ungetestete Fälle oder allgemeine Produktionsreife. |

## Auswahl statt Ritual

Für eine .NET-Änderung kann ein gezieltes `dotnet test <Projektpfad>` effizient sein; bei C++ die vorhandenen Presets und Tests statt neu erfundener Compilerflags verwenden. Für ein Dokument kann ein Link- und Konsistenztest passender sein. Befehl, Umgebung, Ergebnis, Exit-Code und Grenzen dokumentieren. Eine CI ist ein unabhängiges Gate auf dem richtigen Commit, kein Ersatz für lokale Angaben, wenn sie nicht gelaufen ist.

Werkzeugfähigkeiten (etwa Sprachserver, Unterstützung auf Windows und SDK) sind installations- und versionsabhängig. Das Template installiert keinen LSP und verlangt keinen plattformfremden Build.
