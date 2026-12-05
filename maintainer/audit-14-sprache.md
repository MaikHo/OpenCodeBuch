# #14 · Sprachprüfung des gesamten Repositorys

**Regel:** Deutsch für die redaktionellen Inhalte, gemeinsam genutzten Prompts, Benutzerhinweise und Dokumentation; Englisch ausschließlich für die eigenständige Buchfassung unter `Book_EN/`. Technische Begriffe und Namen der tatsächlich aufrufbaren Funktionen bleiben benutzbar. Englische Fachbegriffe sind keine Pflicht zur doppelten Erklärung.

## Prüfumfang und Entscheidung

Das [Dateiinventar](sprachinventar-14.tsv) erfasst Git-Dateien und Kandidaten auf `dot/modernisierung` einschließlich versteckter Dateien, optionaler Beispiele, Skripte und Prüfungen. Die Prüfung umfasst die tatsächlichen deutschen und englischen Buchfassungen, den gemeinsamen Einstieg, die Kernvorlage, alle optionalen Rollen/Skills/Commands, Konfigurationen, Repository-Prüfungen und Wartungsnachweise. Code und technische Dateien sind ebenfalls geprüft, aber nicht pauschal übersetzt.

| Bereich | Geprüft und geändert |
|---|---|
| README, Buch und Template-Anleitung | Der Einstieg und die gemeinsame Vorlage sind deutsch. Das englische Buch verweist auf reale, unverändert aufrufbare Namen und erklärt das deutsche Tabellenformat, ohne es als alternative englische Vorlage auszugeben. |
| Agenten, Skills, Commands | Beschreibungen, sichtbare Rollenüberschriften, Prompts und Bedienhinweise sind deutsch. Fach-Skills bleiben gezielt aktivierbar; keine Berechtigungsänderung. |
| Projektdaten und Vorlagen | Vereinheitlichte Aktenüberschriften und kanonische deutsche Step-Tabelle. Der optionale Reader liest die frühere zweisprachige Tabellenversion für vorhandene Projekte weiter; ein Mischformat wird abgelehnt. |
| Optionale Beispiele, Werkzeuge, CI | Lesbare Hilfe, Beschreibungen, Berichte und Ausgaben überprüft. Inhalt eines Git-Diffs, native API-Fehlermeldungen, Bytezähler, Statuswerte und maschinelle Signale behalten ihre vertragsgemäße Form. |
| Wartungsnachweise | Erklärungen deutsch. Versionierte Originalzitate, Referenzen, historisch gelaufene Vergleichsprompts und tatsächlich gemessene Ausgaben werden nicht nachträglich umgeschrieben. |

## Begründete Ausnahmen

- **Stabile Funktionsnamen:** Bestehende eigene Bezeichner wie `/repo-inventory`, `/readme-draft`, `/git-checkpoint`, die Skill-IDs und Agenten-IDs sind als öffentlich dokumentierte technische Aufrufnamen absichtlich unverändert. Sonst würden existierende Eingaben, Übernahmen und Fixtures brechen. Beschreibungen und Inhalte sind deutsch; die Bestandsaufnahme ist nicht an eine englische Rolle gebunden. Auch Verzeichnisse, CLI-Flags und Dateinamen bleiben kompatibel.
- **Technische Schnittstellen:** YAML-/JSON-Schlüssel, Schemawerte, Codebezeichner, fest erwartete JSON-/Statuswerte, Versionsnummern und Originalausgaben externer Programme sind keine Bedienprosa. Synthetische Kennzeichen und der dokumentierte englische Vergleichsprompt des bestehenden Modell-Labors bleiben unverändert, damit alte Testbelege reproduzierbar bleiben.
- **Recht und Quellen:** Der MIT-Lizenztext ist gegenüber `main` bytegleich. Produktnamen, Originalquellentitel und als solche gekennzeichnete Originalmeldungen bleiben in ihrer Originalsprache. Leere Platzhalter enthalten keine zu übersetzende Sprache.

## Abschlussprüfung

- Das Inventar enthält alle 206 Git-Dateien des Prüfstands einschließlich dieser Dokumentation und des Inventars selbst. Der Vergleich der beiden Pfadmengen ergab keine fehlenden oder überzähligen Einträge. Alle 206 Dateien ließen sich als UTF-8 lesen.
- Die statische Prüfung sowie die Laufzeit-Suites mit OpenCode **2.4.4** liefen erfolgreich: Auflösen der Konfiguration, Laden der Kernrollen und Skills, elf native Command-Aufrufe, drei zusätzliche fachliche Read-Fixtures, Review, Freigabe und Pfadgrenzen, Kontextwechsel sowie optionale Status- und Aufgabenbuch-Funktionen. Die Laufzeit-Suites verwenden einen deterministischen lokalen Testanbieter, keine echte Modellinferenz.
- Alle 19 lokalen Fälle für Aufgabenbuch, Ticketaufnahme und Vorschau bestanden. Die neue, deutsche Tabelle und die frühere zweisprachige Tabelle werden beide gelesen. `actionlint` für den CI-Workflow und `git diff --check origin/main` liefen ohne Befund.
- Native CLI-Prüfungen liefen in der Linux-Prüfumgebung. Gehostete CI und echter Ollama-, LM-Studio- oder Cloud-Modelllauf wurden für diesen Sprachstand nicht separat ausgeführt. Die bisherigen Modellergebnisse und offenen Provider-Nachweise sind in [#12](design-12-modelle.md) getrennt dokumentiert.
