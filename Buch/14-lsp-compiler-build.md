# 14. LSP, Compiler und Build sind nicht dasselbe

| Signal | Erkennt | Beweist nicht |
|---|---|---|
| LSP / Editor | Symbole, Diag­nosen im Workspace, Navigation. | Einen sauberen Build in der Zielumgebung. |
| Compiler / Build | Syntax, Typen und die konfigurierte Buildkette für dieses Ziel. | Komponentenverhalten, Plattformintegration, fachliche Korrektheit. |
| Tests | Die ausgeführten Erwartungen für Daten und Plattform des Laufs. | Ungetestete Fälle oder allgemeine Produktionsreife. |

## Auswahl statt Ritual

Für eine .NET-Änderung kann ein gezieltes `dotnet test <Projektpfad>` effizient sein; bei C++ die vorhandenen Presets und Tests statt neu erfundener Compilerflags verwenden. Für ein Dokument kann ein Link- und Konsistenztest passender sein. Befehl, Umgebung, Ergebnis, Exit-Code und Grenzen dokumentieren. Eine CI ist ein unabhängiges Gate auf dem richtigen Commit, kein Ersatz für lokale Angaben, wenn sie nicht gelaufen ist.

**Versionsgrenze:** Ein externer Editor kann einen LSP anbieten. OpenCode v2.4.4 akzeptiert zwar alte `lsp`-Konfiguration und bewahrt sie, startet aber keine Language Server, liefert keine LSP-Tools und erzeugt keine LSP-Diagnosen. Ein vorhandener V1-Schlüssel belegt deshalb keine nutzbare Funktion. Als Ersatz einen konkreten projektspezifischen Lint-, Typecheck- oder Compilerlauf wählen. [Getaggter V1-Migrationsleitfaden](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/migrate-v1.mdx#L450-L458).

## Fall: Eine öffentliche Methode ändert ihren Vertrag

1. **Orientierung:** Aufrufer, Testprojekt und die Build-Konfiguration (z. B. global.json/Directory.Build.props oder CMake-Preset) belegen. LSP-Referenzen können fehlen, wenn ein Projekt, ein Target oder generierter Code nicht geladen ist.
2. **Build:** Nur den im Repo dokumentierten Build für das betroffene Ziel ausführen. Ein lokaler Build einer Konfiguration sagt nichts über andere Frameworks, Plattformen oder Optionskombinationen aus.
3. **Verhalten:** Einen gezielten Test an der geänderten öffentlichen Schnittstelle ausführen. Wenn der Test nur eine alte Überladung erreicht oder der Filter keinen Treffer auswählt, ist die geänderte Schnittstelle nicht verifiziert.
4. **Beleg:** Lauf, Commit bzw. Diff, Projekt/Filter, Umgebung, Exitcode und Zahl der relevanten Tests notieren. Fehler oder Testlücke getrennt vom Vorschlag des Agents melden.

In der aktuellen Standardvorlage führt der Mensch den Prüfbefehl aus; die lesende Review-Rolle erhält einen bereinigten Ausschnitt. Testwerkzeuge sind eine andere Vertrauensgrenze als das Lesen des Codes: Pakete, Build-Hooks und Testprozesse bewusst in einer passenden Umgebung ausführen.

Ein Compilerlauf ist wiederum nur ein Teil eines Builds: Projektauflösung, Abhängigkeiten, Codegenerierung, Ressourcen und plattformspezifische Schritte können eigene Hürden sein. Wenn im Plan `dotnet build` für das betroffene Ziel steht, zählt ein Editor-Hinweis oder irgendein anderer grüner Teillauf nicht als Nachweis. Führe den geplanten Lauf tatsächlich aus oder vereinbare eine begründete Alternative und trage Abweichung und Ergebnis ein.
