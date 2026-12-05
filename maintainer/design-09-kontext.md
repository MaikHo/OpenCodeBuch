# #9 · Schlanker Einstieg, optional modularer Projektkontext

**Status: Design, gemessene synthetische Dateiprobe und nativer Durchstich mit skriptgesteuertem Loopback-Provider; keine Änderung der Standardvorlage und keine Abnahme mit echtem Modell.** Grundlage: [ursprüngliches `main` (4350e6f)](https://github.com/MaikHo/OpenCodeBuch/tree/4350e6f370383551d1faf61fc902e8fcce98a698), [PR #1](https://github.com/MaikHo/OpenCodeBuch/pull/1) mit [geprüftem Stand 6dc8268](https://github.com/MaikHo/OpenCodeBuch/tree/6dc82680e471ab2c625d404bfa9bda869746926b), [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4) und [Issue #9](https://github.com/MaikHo/OpenCodeBuch/issues/9).

## Befund und Vorschlag

Das alte [Kontext- und Arbeitszustandsmodell](https://github.com/MaikHo/OpenCodeBuch/blob/4350e6f370383551d1faf61fc902e8fcce98a698/Template/.project/README.md) unterscheidet Projektziel, Architektur, Entscheidungen, technische Regeln und Arbeitszeitpunkte explizit. Das ist bei mehreren Domänen sinnvoll. Plan, aktuelles YAML, Active Context, Resume und Checkpoints enthielten allerdings überlappende Angaben. Die [moderne context.md](../Template/.project/context.md) plus [work.md](../Template/.project/work.md) beseitigt diese Pflegepflicht, lädt aber alle stabilen Themen auf einmal, sobald eine bloß zusammengeführte Kontextdatei groß wird.

**Entscheidungsvorschlag: Standard klein belassen; Modularität optional.**

| Ebene | Vorlage für ein kleines Projekt | Größeres Projekt mit separaten Fachbereichen |
|---|---|---|
| Stabile Orientierung | `.project/context.md`: Ziel, Einstieg, zentrale Grenzen, Verifikation und Quellen. | Gleicher Pfad, jetzt als kurzer Index nach konkreten Anwendungsfällen und Modulen. Globale Regeln dort nur, wenn sie wirklich überall gelten. |
| Modulwissen | Kein neuer Ordner. | Optionale `.project/context/suche.md`, `identitaet.md`, `abrechnung.md`, `betrieb.md` usw. Fach- und Technikmodule dürfen getrennt sein, wenn sie sich im Projekt unabhängig ändern. Module direkt oder gezielt aus Index lesen, nicht alle aus Gewohnheit. |
| Entscheidung und Beleg | Link in der Kontextdatei auf Code, Test, ADR oder dokumentierte Begründung; kein doppelter Volltext. | Ein maßgeblicher ADR, Codepfad oder Testbeleg pro Aussage; das Modul erläutert Auswirkungen, der Index verlinkt nur und wiederholt keinen fachlichen Befund. |
| Aktiver Zustand | `.project/work.md` mit Baseline, Scope, nächstem Vorschlag und geprüftem Zustand. | Gleiches Prinzip. Auf Module, Task-ID und Evidenz verlinken; keine zweite Kopie des Backlogs und keine Rückschreibung einer Freigabe. Die Trennung von **Backlog** und aktiver Arbeitsakte bleibt von [#4](https://github.com/MaikHo/OpenCodeBuch/issues/4) abhängig. |

Eine sinnvolle erste Lesereihenfolge ist `AGENTS.md` → `.project/context.md` → `.project/work.md` → die zur Frage passenden Module und benötigten Belege. Bei einer Teilfrage genügt oft eine kleine Quellstelle. Wenn das Routing nicht passt: fehlende Domäne nennen, gezielt nach Belegen suchen oder einen Menschen fragen; nicht aus dem Namen eines Moduls auf dessen Geltungsbereich schließen. Die Module sind **normale versionierte Markdown-Dateien**. Sie sollen nicht pauschal als `instructions` registriert, als fremde Skills installiert oder an jedem Unterordner zu zusätzlichen Always-read-Regeln werden.

### Aktualisierung und Widersprüche

- **observed**: Befund mit Pfad, Stelle und überprüftem Stand; Teststatus gesondert notieren. **decided**: menschlich verantworteter Entscheid mit Datum/Commit/ADR. **unknown**: unbelegte Behauptung, noch offener Nachweis. **conflict**: nenne beide Fundstellen und die konkrete Abweichung; keine stille Auflösung.
- Kleine Module über die ursprüngliche Quelle aktualisieren: Ändert sich eine Entscheidung, verlinkt der Index weiterhin das Modul; das Modul passt nur Einordnung und Referenz an. Historie lebt in Git, keine manuelle Kopie in mehreren Dashboards. Ein Source-Link ist keine Ausführungsanweisung.
- Bei Restart gilt: Arbeitsakte und tatsächlichen Git-/Dateistand abgleichen. Stehen sie im Widerspruch, nicht blind fortsetzen oder automatisiert neue Dateien ändern. Der zuletzt belegte Stand und der nächste **mögliche** Schritt sind nicht mit dessen Freigabe gleichzusetzen.

## Reproduzierbarer Versuch

Die [Fixture](fixtures/context/) enthält ein kleines Notizexport-Projekt mit einem stabilen Kontext und einer separaten Arbeitsakte sowie einen synthetischen Bibliotheksportal-Verbund mit sechs Themenbereichen. Es gibt keinen Produktivcode. Die `work.json`-Dateien sind reine Maschinenlese-Fixtures, **kein Wechsel des Standardformats** von `.project/work.md` auf JSON. [probe.py](fixtures/context/probe.py) verwendet nur die Python-Standardbibliothek.

```bash
python3 maintainer/fixtures/context/probe.py notiz-export
python3 maintainer/fixtures/context/probe.py katalog-zugriff
python3 maintainer/fixtures/context/probe.py mahngebuehr-restart
```

**Methode:** Beide Varianten lesen dieselbe aktive Arbeitsakte und dieselben für die jeweilige Frage relevanten Belege. „Flat vollständig“ besteht aus einer tatsächlich temporär geschriebenen Datei mit Index und allen sechs Modultexten. „Modular“ liest den Index und gezielt die zwei benötigten Module. Beide Varianten verwenden dieselben Textquellen. Gemessen ist die Summe der UTF-8-Inhaltsbytes der jeweiligen ausgewählten Dateien, ohne Transport-/Promptformat. Ein hartcodiertes Routing-Manifest ersetzt die menschliche oder modellgestützte Auswahl aus dem Index; es ist **keine** Abhängigkeit des Vorschlags. Die letzte Spalte zählt es zusätzlich vollständig mit, obwohl es normalerweise Entscheidungslogik statt Modellinput wäre. Die Dateiöffnung ist hier eine hypothetische Kontextauswahl, nicht Gesamtheit der Betriebssystem-I/O-Aufrufe.

| Szenario | Flat vollständig | Modular | Modular mit Routing-Manifest |
|---|---:|---:|---:|
| Klein: Notizen-Export | 2 Dateien · 972 B | Nicht benötigt | Nicht benötigt |
| Katalog: Können berechtigte Treffer belegt werden? | 4 Dateien · 5.364 B | 6 Dateien · 2.990 B (**−44,3 %**) | 7 Dateien · 3.444 B (−35,8 %) |
| Betrieb: Was ist beim Wiederanlauf der Mahngebühr bekannt? | 4 Dateien · 5.449 B | 6 Dateien · 2.945 B (**−46,0 %**) | 7 Dateien · 3.399 B (−37,6 %) |

**Ergebnis und Nachweis:** Bei der Katalogfrage bleiben der synthetische ADR und das entgegenstehende Konfigurationsartefakt getrennt sichtbar. „Autorisierung korrekt umgesetzt“ ist nicht belegt. Ein Negativlauf in einer temporären Kopie ersetzte den widersprechenden Konfigurationswert durch einen neutralen Platzhalter. Die Probe lehnte das mit Exit 1 ab, statt den aus dem Modul abgeleiteten Konflikt als belegt auszugeben. Für die Wiederaufnahme wurde der Runner in einem **separaten Python-Prozess aus einem anderen Arbeitsverzeichnis**, ohne Sitzungsspeicher, erneut gestartet; die Ausgabe war unverändert. Rekonstruiert wurden Work-ID, Baseline, Scope, `T-014`, Akzeptanz und der ausdrückliche Status „Integrationstest nicht ausgeführt“. Es wurde kein Testschritt gestartet; die neue Prozessausgabe verlangte weiterhin eine frische menschliche Freigabe.

**Grenze des Ergebnisses:** Bytevergleich auf Linux mit Python 3.12.16; die Zahlen sind kein OpenCode-, Modell-, Tokenizer-, Retrieval- oder Millisekunden-Benchmark. Vollständiges Lesen der großen Flat-Datei ist nur eine Baseline: Mit präzisen Abschnittslinks und gezieltem Zeilenlesen kann eine gut strukturierte Einzeldokument-Variante ebenfalls wenige Bytes laden. Modularität kostet zusätzliche Dateien und Navigationsschritte; sie lohnt sich, wenn stabile Domänen regelmäßig *unabhängig* gebraucht und gepflegt werden. Eine kleine Datei künstlich zu splitten liefert hier keinen Nutzen.

## Native v2.4.4-Dateizugriffe und neue Session

[native_probe.py](fixtures/context/native_probe.py) baut daraus ein temporäres Git-Projekt mit frischem HOME/XDG, aktueller Projekt-Policy und einem **deterministischen** OpenAI-kompatiblen HTTP-Provider auf Loopback. Die Arbeitsakte wird für diesen Lauf als `.project/work.md` eingerichtet. Die echte OpenCode-CLI (`run --standalone`, Agent `projekt-plan`) sendet Requests und führt die vom Fixture-Server vorgegebenen `read`-Aufrufe aus. Der Server bestätigt nicht allein die Aufrufparameter: Die tatsächlich gelieferten Tool-Ergebnisse müssen bei jeder Datei die erwarteten Belegfragmente enthalten.

```bash
python3 maintainer/fixtures/context/native_probe.py --opencode /pfad/zu/opencode
```

| Tatsächlich ausgeführter Lauf | Beobachtung |
|---|---|
| Katalogfrage | 5 native Dateizugriffe: Index, Suche, Identität, ADR und Konfigurationsartefakt. Kein Zugriff auf Ledger, Ausleihe, Oberfläche oder aktive Arbeitsakte. Konflikt gemeldet, tatsächliche Zugriffstrennung nicht belegt. |
| Neue Sitzung zur Wiederaufnahme | 6 native Zugriffe: Index, Arbeitsakte, Abrechnung, Betrieb, Ledger- und Recovery-Beleg. Ausgabe aus der gelesenen Akte: `DEMO-L`, synthetischer Stand L7, nächster **Vorschlag** `T-014`, Integrationstest nicht ausgeführt, Freigabe keine. Kein Zugriff auf Katalog, Ausleihe oder Oberfläche. |

**Ergebnis:** OpenCode v2.4.4, Linux, Exit 0. Die beiden CLI-Aufrufe lieferten unterschiedliche Session-IDs, der erste Frage-Marker war im zweiten Provider-Transkript nicht vorhanden, und die Projektdateiinhalte (außerhalb von `.git`) waren am Schluss bytegleich. Die abgeglichenen registrierten Werkzeuge boten keine Schreib-, Shell- oder Delegationswerkzeuge an. Der skriptgesteuerte Provider wählt die Dateipfade ausdrücklich vor; dies ist ein Integrationstest des **realen Tool- und Sessionpfads**, kein Nachweis, dass ein echtes Modell den Index autonom verfolgt, einen Test nicht fälschlich freigibt oder bei allen Projekten dieselben Inhalte auswählt. Er führt auch keinen produktiven Wiederanlauf aus. Die Zahl der nativen Read-Aufrufe ist von der oberen Bytebaseline getrennt; die Katalogfrage braucht in der nativen Probe keine Arbeitsakte.

## Migration und nächste Abnahme

1. **Maßgeblichen Stand sichern:** Historische Dateien im Git-Stand belassen. Nur aktuell relevante stabile Informationen übertragen. Bereits offene Konflikte mitzunehmen ist wichtiger als perfekte Formatierung.
2. **Altbestand funktional zuordnen:** `projekt.md` → Index/Einführung, `architecture.md` und Architektur-Fingerprint → navigierbare Zuständigkeiten und Modulverweise, `tech.md` → projektdominante Tests/Technik oder entsprechendes Modul, `entscheidungen.md` → ADR-Referenzen. Bei einem Bereich genügt weiterhin ein einziges Dokument.
3. **Aktive Angaben trennen:** Plan, Baseline, Status und Prüfbeleg einmal in die führende Arbeitsakte (oder den späteren getrennten Task-Vertrag) übertragen. `current.yaml`, Resume und Active Context danach nicht parallel als weitere Wahrheiten fortschreiben. Keine Autorisierung migrieren.
4. **Gestuft ausprobieren:** An zwei echten Fragen aus verschiedenen Domänen vorab festlegen, welche Belege erforderlich sind. Über den nativen Fixture-Nachweis hinaus mit dem gewünschten echten Modell in jeweils neuer OpenCode-Sitzung Dateizugriffe und fachliche Antwort aufzeichnen. Separat ausprobieren, ob gezielte Zeilen/Abschnittslinks eines einzelnen Dokuments ebenso gut funktionieren. Optional zusätzlich tatsächliche Input-Token mit demselben Provider vergleichen. Negative Probe mit fehlendem oder widersprüchlichem Beleg; ein neuer Arbeitslauf darf nicht ungefragt einen Step starten.
5. **Erst dann Produktentscheidung:** Modul-Index nur anbieten, wenn Zugriffsliste, fachliche Treffer und Wartbarkeit diesen Zusatz rechtfertigen. Danach Vorlage und DE/EN-Buch gemeinsam aktualisieren, unter anderem Kapitel 6, 7 und 18. Kein Abschluss des Tickets anhand des synthetischen Ergebnisses allein.

## Technische Quellen

- [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4), [Instructions im Release-Quellbaum](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/instructions.mdx), [Compaction im Release-Quellbaum](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/compaction.mdx).
- [OpenCode Instructions](https://opencode.ai/docs/instructions/) beschreibt das Nachladen von lokalen Instruktionsdateien bei der Erkundung. Die hier vorgeschlagenen fachlichen Module sollen dagegen **bewusst** als Daten geladen werden. [OpenCode Tools](https://opencode.ai/docs/tools/) dokumentiert begrenzte Dateizugriffe; eine zusammengefasste Sitzung ist laut [Compaction-Dokumentation](https://opencode.ai/docs/compaction/) verlustbehaftet und ersetzt keinen versionierten Stand.
- [Technisches Handbuch: Context Compaction](https://github.com/MaikHo/Agentic-AI-Engineering-Technisches-Handbuch/blob/a0a06a943b6ab518344daf072d3dc32fd3bc8b52/03_Prompt_und_Context_Engineering/04_Context_Compaction.md) als ergänzende, kritisch gelesene Designperspektive, nicht als Primärquelle für OpenCode-Laufzeitverhalten.
