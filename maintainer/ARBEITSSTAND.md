# OpenCodeBuch: Nachprüfung der Modernisierung

**Einziger Schreib-Branch:** `dot/modernisierung` · [PR #1](https://github.com/MaikHo/OpenCodeBuch/pull/1) · Merge bleibt beim Maintainer.

**Vergleichsstände:** `main` zum Auditbeginn `4350e6f370383551d1faf61fc902e8fcce98a698`; erster Modernisierungsstand `2a23187f45bdc9ed538a6800a787d8586f87a6cb`. Laufzeitziel zunächst weiterhin [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4): Ein Versionswechsel kommt erst nach belegtem Nutzen und einem erneuten Lauf der zugehörigen Prüfungen.

## Reihenfolge und Abhängigkeiten

| Ticket | Arbeit und Abhängigkeit | Abschlussbeleg |
|---|---|---|
| [#2](https://github.com/MaikHo/OpenCodeBuch/issues/2) Navigation | Unabhängig als Einstieg verbessern; bei späteren Änderungen zusammen mit dem Template nachführen. | Beide README-Dateien stimmen mit dem Dateibaum überein; Links geprüft. |
| [#3](https://github.com/MaikHo/OpenCodeBuch/issues/3) Rollen | Vollständiger Alt-Neu-Audit vor Änderungen. Rollenentscheidung mit #6, #7 und #10/#11 zusammenführen. | Jede alte Rolle zugeordnet; Rechte- und Kontextvorteil praktischer Spezialrollen geprüft. |
| [#6](https://github.com/MaikHo/OpenCodeBuch/issues/6) Commands | Jede alte Bedienoberfläche einzeln vergleichen. Wiederherstellung setzt geklärten Zustandsvertrag #4/#9 und Grenzen #10 voraus. | Zweck, Eingaben, Seiteneffekte, Ersatz sowie registrierte und tatsächlich aufgerufene Commands. |
| [#7](https://github.com/MaikHo/OpenCodeBuch/issues/7) Skills | Eigenständige Wissensinventur; dann mit #3/#6 zusammenführen. | Jedes alte Skill-Wissen zugeordnet, Fachregeln mit Beispielen und geladenem Skill belegt. |
| [#10](https://github.com/MaikHo/OpenCodeBuch/issues/10) Governance | Vor Freigabe mutierender neuer Funktionen. Mit #11 Ausgangsverhalten reproduzieren; Prompt und technische Grenze unterscheiden. | Echte negative und positive, isolierte Versuche mit Nachweis für Scope und Neustart. |
| [#11](https://github.com/MaikHo/OpenCodeBuch/issues/11) Reviewer | Eigenständiger Laufzeittest des vorhandenen Pfads; endgültige Rollenpolitik mit #3/#10 abgleichen. | Tatsächlicher Aufruf, Agent und Ergebnis, sichere Artefakte, negative Schreib-/Delegationstests. |
| [#4](https://github.com/MaikHo/OpenCodeBuch/issues/4) Tasks | Mit #9 Zustands-/Quellenvertrag festlegen. Prototyp und 20-Task-Szenario vor Integration in #5/#6. | Nachgewiesene Übergänge und Wiederanlauf; kein Übergang ohne Freigabe. |
| [#9](https://github.com/MaikHo/OpenCodeBuch/issues/9) Kontext | Kleines und großes Beispiel unabhängig modellieren; mit #4 Schnittstelle zu aktiver Arbeit festlegen. | Tatsächlich geladene Dateien oder Kontextgröße vergleichen; Herkunft, Migration und Neustart. |
| [#5](https://github.com/MaikHo/OpenCodeBuch/issues/5) Tickets | Baut auf #4 (führender Status), #7 (optionaler Skill) und #10 (externe Schreibfreigabe) auf. | Trockenlauf, Dublettenerkennung und Verknüpfung ohne Statusspiegelung. |
| [#13](https://github.com/MaikHo/OpenCodeBuch/issues/13) Qualität und CI | Frühe Testbasis parallel zu #10/#11; endgültige Regressionstests nach neuen Verträgen. | Verhaltensverträge statt starrer Dateizahl; gepinnte, gering privilegierte CI und echte Run-Ergebnisse. |
| [#12](https://github.com/MaikHo/OpenCodeBuch/issues/12) Modelllabor | Fixture und Testmatrix früh festlegen. Reale Modellläufe erst sinnvoll, wenn #4/#9/#10/#11 einen überprüfbaren Ablauf liefern. | Provider-, Modell- und Umgebungsbeleg je Lauf oder ausdrücklich nicht ausgeführt. |
| [#8](https://github.com/MaikHo/OpenCodeBuch/issues/8) Buch | Kapitel-Audit jetzt; endgültige Korrektur und DE/EN-Abnahme gegen die tatsächlich verifizierten Verträge. | Kapitelweise nachvollziehbare Belege, tiefe Beispiele und semantischer DE/EN-Abgleich. |

## Ergebnisse dieser Runde

- **#2 Navigation:** umgesetzt und geprüft. Voraussetzungen, beide Buchfassungen, neue/bestehende Projekte und alle zentralen Pfade sind direkt auffindbar.
- **#3:** [alle 15 ursprünglichen Rollen](audit-03-agenten.md) erfasst. Eine wesentliche verlorene Grenze ist die Trennung von Code- und Arbeitsstands-Schreibrechten. `projekt-review` erhält kein Diff selbst aus Git; .NET-/C++-Prüfrubriken sind nur teilweise erhalten.
- **#6:** [alle 20 ursprünglichen Commands](audit-06-commands.md) erfasst. Drei bestehende Primary-Commands mit echter v2.4.4-Command-Route und Loopback-Fixture auf Prompt- und Rollenwahl geprüft. Inventar und README-Entwurf lesend wiederhergestellt und beide tatsächlich über den nativen Session-Command-Endpunkt geprüft. Kein Edit/Shell/Subagent im Modellangebot. Übrige Teilaufgaben offen.
- **#7:** [alle zehn Kern-Skills, Beispiel-Skills und Autoren-Vorlage](audit-07-skills.md) erfasst. Fachregeln für Architekturbelege, .NET und Verifikation sind von doppelter Zustandsbuchhaltung getrennt bewertet.
- **#8:** [kapitelweise Prüfliste beider Sprachen](audit-08-buch.md) mit Alt-Neu-Abgleich, konkreten Lücken und offenen Abnahmen.
- **#11:** [Review-Integrationstest](audit-11-review.md): Der bewusst gestartete Command erreichte genau einen Review-Child und lieferte das Ergebnis an den Parent. Der Child las die bereitgestellten Nachweise; Edit und weitere Delegation waren nicht verfügbar. Keine zusätzliche Freigabe und konsistente Anleitung in Template und beiden Sprachen.
- **#10:** [Schutzgrenzen und isolierte Prüffälle](audit-10-governance.md). Der aktuelle Ablauf verwechselt Tool-Popup und menschliche Scope-Freigabe zwar nicht im Text, erzwingt deren Reihenfolge aber nicht technisch.

- **#10 laufende Vertiefung:** [native Prüfbelege](runtime-10-evidence.md): lesende Vorschau, getrennte menschliche Freigabe, einzelne Tool-Entscheidungen und Schutzregeln praktisch geprüft. Der Step-Agent darf die Arbeitsakte nicht mehr schreiben. Vorherige Vorschau, fachlicher Scope und STOP sind weiterhin ihre eigenen menschlichen Kontrollen; keine automatische Modellgarantie.

Diese Audits sind keine Abnahme der Tickets #3/#6/#7/#8/#10 und noch keine Entscheidung, alle Empfehlungen umzusetzen.

## Fortsetzung ohne geplante Wartezeit

- **#3 und #7:** 15 Altrollen und zehn Kern-Skills einzeln bewertet. Fachwissen als bewusst ladbare Profile; eine separate optionale Statusrolle hat einen nachgewiesenen schmaleren Dateizugriff. Code-Rolle schreibt nicht in die Arbeitsakte. Native Rolle, Read und Edit-Grenze wurden mit synthetischen Testdateien geprüft.
- **#5:** [Ticket-Entwürfe](design-05-ticketing.md) mit acht CLI-Dry-Run-Tests, stabilen Quellen-IDs, Konfliktabbruch und optionalen Tracker-Referenzen. Native Skill-Ladung geprüft, keine externe Veröffentlichung.
- **#6:** Weitere lesende Einstiege für Analyse, Dataflow, Kontext, Git-Evidenz und Abschlussprüfung ergänzt; echte native Dispatch-Tests. Der unabhängige Abschluss im Mehr-Task-Modell bleibt bewusst menschlich.
- **#9:** [Kontextprobe](design-09-kontext.md) für ein kleines Projekt und sechs Fachbereiche. Selektive Dateimenge 44–46 % kleiner als vollständiges Flat-Lesen im Test; zwei getrennte native Sessions, kein übernommener Chat oder Freigabe.
- **#13:** [Gehostete CI-Matrix](design-13-ci.md) für Ubuntu, macOS und Windows-Skripte grün. Optionaler echter OpenCode-Job wurde in den automatischen Läufen nicht gestartet; dieselben nativen Fixtures liefen isoliert lokal.

Nächste Arbeit wird nicht bis zu einer willkürlichen Zeit zurückgehalten. Bei tatsächlicher Unterbrechung zuerst den PR-Stand sowie Validierungsbelege nachlesen; keinen Test als ausgeführt ankreuzen, der nur geplant, simuliert oder auf anderem Stand geprüft wurde.

## Entscheidungsregel

Pro Fähigkeit zuerst den Vertrag benennen: Auslöser, Eingabe, Kontext, Rechte, Seiteneffekte, Ergebnis und Abnahme. Eine natürliche Integration kann einen alten Mechanismus ersetzen, aber nur wenn sie dieselbe benötigte Funktion nachvollziehbar erfüllt. Spezialwissen kann als optionaler Skill statt in einem zweiten Agenten leben; eine eigene Rolle ist sinnvoll, wenn sie einen messbaren Kontext-, Modell- oder Rechtevorteil liefert. Keine Zielzahl für Dateien.

## Wiederaufnahme

1. PR und offene Issues auf neue Maintainer-Entscheidungen prüfen.
2. Tatsächlichen HEAD des Modernisierungsbranches und Referenzstände oben prüfen. Ungeprüfte Audit-Empfehlungen nicht als bereits umgesetzte Architektur behandeln.
3. Je Ticket eine nachvollziehbare Prüfliste führen. Befunde, Änderungen, Quellen und echte Ergebnisse als Kommentar im jeweiligen Issue festhalten. Nur schließen, wenn alle dortigen Akzeptanzkriterien erfüllt sind.
4. Vor Merge immer getrennt lesen: statische Belege, Laufzeit-Fixture, interaktive menschliche Freigabe, echter Anbieter bzw. echtes Modell. Keine davon ersetzt die andere.

## Wiedereinstieg nach den echten Modellläufen

**Geschlossen nach Nachweis:** #2, #3, #4, #5, #7, #9, #11 und #13. **Offen:** #6, #8, #10 und #12. Der PR bleibt ungemergt. Bei Abweichung vom tatsächlichen Issue-Stand gilt GitHub; diese Liste ist ein datierter Wiederaufnahmehinweis, kein zweiter Tracker.

- #4: 20-Task-Ledger und Abbruchtest plus gezielte echte 1.7B-Auswertung in lesender Session; keine genehmigte Modellimplementierung behauptet.
- #10: Versionierte [Governance-Belege](runtime-10-evidence.md) zeigen native Toolgrenzen. Die Vorschau hängt fachlich weiterhin von richtigem Read und richtiger Wiedergabe ab. Direkter Ausführungsaufruf und STOP haben keine behauptete automatische Schutzwirkung.
- #12: [Echte CPU-Tests](design-12-modelle.md) ermöglichen schmale Statusarbeit, aber nicht pauschal die native Vorschau oder mutierende Modellarbeit. Same-prompt Serien sind noch klein. LM Studio nicht verfügbar und Cloud nicht ausgeführt; keine produktive Berechtigung lockern.

**Nächster freier Arbeitsschritt:** die übrigen Kapitel anhand der [Prüfliste](audit-08-buch.md) semantisch mit Ausgangsfassung, aktuellem Template und getaggten Primärquellen abgleichen, insbesondere Spec/Plan-Vertrag, Umfang der Skripte und Funktionen der alten Vorlage. Die dabei berührten #6-Einstiege mit konkreten fachlichen Fixtures bewerten. Modelltests werden nur mit klarer Fragestellung und isolierter Runtime wiederholt; nicht auf ein besseres zufälliges Ergebnis hin optimieren.

## Abschluss des Buch-, Workflow- und Sprachabgleichs

- **#6:** Die 20 früheren Commands wurden einzeln zugeordnet. Native Belege für Inventar, Datenfluss und fehlende Git-Abnahme ergänzen den reinen Aufrufnachweis.
- **#8:** [25 Kapitelpaare fachlich abgeglichen](audit-08-buch.md), einschließlich Rückbezug auf `main`, Template, Primärquellen und Kennzeichnung nicht gelaufener Beispiele.
- **#10:** [Abnahmen und Grenzen](runtime-10-evidence.md): Der optionale Reader liefert eine nachvollziehbare Vorschau, keine Freigabe. Die menschliche Scope-Freigabe und STOP bleiben getrennt von nativen Tool-Berechtigungen.
- **#14:** [Sprachprüfung und Inventar](audit-14-sprache.md). Gemeinsam verwendete Inhalte sind deutsch, die englische Buchfassung bleibt englisch. Stabile Aufrufnamen und Schnittstellen wurden nicht umbenannt.
- **#12 bleibt offen:** Die deterministisch vorbereitete Kurzvorschau funktionierte in einem tatsächlichen Qwen3-1.7B-Lauf über Ollama; ungefilterte native Vorschau und mutierende Modellarbeit sind nicht pauschal abgenommen. Der nächste konkrete Versuch ist ein durchgängiger Lauf mit interaktiver Freigabe, kleinem Dateieingriff, Review und Wiederaufnahme; LM Studio wurde noch nicht ausgeführt. Die Testmatrix und Anleitung liegen in [design-12-modelle.md](design-12-modelle.md).

## Bericht und administrative KI-Aufgabenpflege

- **#16:** [Architekturbericht V1 → V2](../ARCHITEKTURBERICHT-V1-V2.md) mit genauen Git-Ständen, begründeten Kurskorrekturen und gleichartigem Praxisbeispiel, veröffentlicht in PR #1. Main und MIT-Lizenz bleiben unverändert.
- **#15:** [Optionale Aufgabenpflege](../Template/examples/task-admin/README.md) mit getrennter Pflegerolle und lokaler transaktionaler Akte. Die KI führt den Verwaltungszustand, die fachlichen Gates bleiben separat. [Nachweise und Grenzen](design-15-task-admin.md).
- **#15 bleibt offen:** Die deterministische Laufzeit- und Zustandsprüfung ist grün; die isolierten echten Modellläufe belegen keine erfolgreiche Aufnahme mit Abhängigkeit. Die bestehende Markdown-Umsetzung hat noch eine manuelle Übergabe. Nächster konkreter Einstieg: im [Prüfplan](design-15-task-admin.md) den echten Tool-Aufruf zuerst lesend und dann als Einzelmutation isolieren.
- **#15 mit echtem Modell weiter eingegrenzt:** Lesen und eine echte Einzelaufnahme waren erfolgreich. Die vollständige Wiederholung scheiterte an falsch strukturierten Eingaben. Die Rolle hat jetzt eine nativ geprüfte Schrittgrenze; fachliche Freigaben sind unverändert getrennt. Details im [Folgetest](design-15-task-admin.md#folgetest-wo-der-schreibpfad-scheitert).

- **#15, flacher Einzelvertrag:** Zwei echte Modell-Aufnahmen mit korrekter Abhängigkeit und lesende Wiederaufnahme in einer frischen Session nachgewiesen. Der folgende Statuswechsel scheiterte am generischen Werkzeugvertrag; der Testzustand blieb freigegeben, aber nicht begonnen. [Vergleich und nächste konkrete Probe](design-15-task-admin.md#flacher-eingabevertrag-der-einzelaufnahme). `#15` bleibt offen.
- **#15, enger Statusvertrag:** Echter Modellaufruf speicherte `in_progress` nach separater Prüffreigabe. Der untersuchte erweiterte Nachweisweg speicherte zwar den synthetischen Beleg, erlaubte dem Modell danach aber einen unerbetenen administrativen Statuswechsel. Zusätzliche Werkzeuge wurden deshalb nicht in das Overlay übernommen; nächster Versuch ist eine auf den aktuellen Auftrag begrenzte Tool-Auswahl. [Protokoll](design-15-task-admin.md#schmaler-vertrag-für-statusänderungen).
- **#15, isolierter Nachweis:** Status- und Archivwerkzeuge sind in `projekt-nachweispflege` nicht erreichbar. Eine einmalige Bindung an den gelesenen Task-Stand hält die Revisionsprüfung aufrecht; 41 native Fälle sind lokal grün. Qwen3 speicherte genau einen Beleg ohne Statusänderung, schloss die Sitzung vor der Zeitgrenze aber nicht ab. [Prüfprotokoll](design-15-task-admin.md#getrennte-nachweisrolle). #15 bleibt offen.
- **#15, Abschluss und Archiv:** Qwen3 speicherte den Beleg und schloss mit einer werkzeuglosen Quittung ab. Der getrennte echte Archivlauf nach menschlicher Fixture-Abnahme und die lesende Wiederaufnahme bestanden. Die optionale Arbeitsplan-Projektion ist über Terminal und read-only Parser geprüft. Die phasengebundene Planung ist nativ geprüft; echte Fachauftragsprobe siehe [aktuellen Abschnitt](design-15-task-admin.md#fachauftrag-in-phasen-statt-paralleler-einzelaufrufe).
- **#15, zusammenhängende Verwaltungsprobe:** Der Statuswechsel gelang; die Nachweisphase scheiterte am parallelen Aufruf und einem Anbieterfehler, ohne die Akte zu beschädigen. Die Nachweisrolle zeigt nun je Phase nur ein Werkzeug. In der ersten Fachauftragsprobe fing die Engine eine Selbstreferenz ab. Nächster Schritt: beide Abläufe mit dem präziseren Vertrag und frischer Sitzung wiederholen, dann Aufnahme bis Archiv auf derselben Akte testen. [Prüfprotokoll und Reproduktion](design-15-task-admin.md#weitere-modellbefunde-und-phasentrennung).
- **#15, Graph und fachliche Klärung:** Qwen3 entfernte bei der Korrektur der Selbstreferenz auch die nötige Abhängigkeit. Der Aufnahmevertrag trennt jetzt Tasks und Abhängigkeitskanten. Die nachweislich missverstandene reine Rückfrage läuft über die vorhandene lesende Kernrolle ohne Ledger-Werkzeuge. Nächster Einstieg: `test_model.py --planprobe --lebenszyklus --statuswerkzeug --ohne-thinking --temperatur 0 --timeout 210` gegen einen lokalen Ollama-Server ausführen und die einzelnen Ergebnisse getrennt bewerten.
- **#15, flüchtiger Entwurf:** Nachdem das Modell die Kantenliste im gemeinsamen Tool-Aufruf wiederholt ausgelassen hatte, ist ihre Erfassung auf eine eigene Phase begrenzt. Der Ledger-Schreibvorgang bleibt atomar. Der Modell-Gesamttest läuft mit dem neuen Vertrag und einer separat lesenden Fachfrage; erneuter Einstieg über dieselbe Reproduktion.
- **#15, Modellgrenze und Klärungsrolle:** Qwen3 1,7B entwarf im ersten getrennten Lauf nur eine von zwei Aufgaben. Die Akte blieb unverändert. Die allgemeine Planungsrolle antwortete in der isolierten Rückfrageprobe mit Slash-Commands statt einer Frage. Die neue werkzeuglose Klärungsrolle ist nativ geprüft. Nächster Modellvergleich: Qwen3 4B mit identischen Kriterien, und `--klaerprobe` separat in der neuen Rolle ausführen.
- **#15, Fachfrage echt bestanden:** Die werkzeuglose Klärungsrolle mit spezifischem Modellkontext stellte unter Qwen3 1,7B die richtige Frage, ohne die SQLite-Akte zu ändern. Einzelstatus schließt nach Erfolg ebenfalls werkzeuglos ab; die native Prüfung ist grün. Unabhängig offen: fachlich vollständige Aufnahme und zusammenhängender Zyklus. Siehe [Prüfprotokoll](design-15-task-admin.md#weitere-modellbefunde-und-phasentrennung).
- **#15, Verwaltung bis zum Archiv belegt:** Eine Qwen3-1.7B-Fixture speicherte Status, tatsächlichen Beleg und Archiv nach separater menschlicher Abnahme in derselben Akte. Die Wiederaufnahme mit dem breiten Werkzeugmenü blieb ohne Lesewerkzeugaufruf. Wiederhole mit `--archivprobe` und der neuen reinen Wiederaufnahmerolle. Der zweite fachliche Planungstest mit Qwen3.5 2B prüft dagegen die gesamte Kette aus leerer Akte.
- **#15, Verwaltungsabnahme 5/6:** Archiv- und Neustartprobe mit der reinen Wiederaufnahmerolle bestand. Offen ist nur noch die natürliche Planung mit richtiger Abhängigkeit und Priorisierung. Qwen3.5 2B lieferte beide Tasks, aber eine unzulässige Priorität und ein unbelegtes Detail im Entwurf. Die Aufnahmepriorität nutzt deshalb fachliche Stufen statt nackter Zahlen. Nächster Schritt: erneute echte Planprobe im Einzelprozess.
- **#15, Entwurf fachlich näher am Auftrag:** Qwen3.5 2B entwarf beide Tasks mit richtigen relativen Prioritäten, fügte aber zur richtigen Kante eine Selbstreferenz hinzu. Die Akte blieb unverändert. Nächster Versuch: nur für den gewählten Entwurf zulässige Kanten als Enum anbieten; dieselbe Modellprobe ohne Lockerung wiederholen.
- **#15, natürliche Planung bestanden:** Qwen3.5 2B legte T-001 und T-002 mit Prioritäten 80 und 50 an, speicherte genau die notwendige Abhängigkeit und rief T-001 als ausführbaren Vorschlag ab. Keine Umsetzungsfreigabe. Die Verwaltungs- und Klärproben sind separat belegt. Details im [Abnahmenachweis](design-15-task-admin.md#abnahmenachweis-der-natürlichen-planung).

## Abschlussrunde: #12 und Gesamtprüfung

Der vorangehende Abschnitt enthält historische Zwischenstände. Auf GitHub ist #12 das letzte noch offene Modernisierungsticket (#2–#11 und #13–#16 sind geschlossen; überprüft am 05.12.2026). Der optionale KI-Pfad ist in beiden Buchfassungen, im Rollenvertrag und in der Template-Dokumentation mit derselben führenden SQLite-Akte beschrieben. Die Architekturentscheidung und die Grenze zur Standardvorlage stehen im [V1–V2-Bericht](../ARCHITEKTURBERICHT-V1-V2.md). Das [Modelllabor](design-12-modelle.md#zusammenhängendes-natives-labor-für-den-kernworkflow) prüft den eigentlichen Kernworkflow statt nur HTTP-Transport. Ein fehlgeschlagenes Modell-Gate bleibt ein negatives Ergebnis, auch wenn ein deterministischer Teiltest bestanden ist.

**Ergebnis #12:** [Laufprotokoll und Reproduktion](design-12-modelle.md#gemessener-zusatzlauf-am-abschlussstand). Lesen und die technische Freigabeisolation sind belegt. Der Qwen3.5-2B-Kernlauf mit echten Modellentscheidungen hat Planung, sichere Scope-Wiedergabe, wirksamen Edit und vollständige Review-Rückgabe nicht bestanden. Der isolierte Review las beide Artefakte, lieferte aber vor dem Zeitlimit kein Ergebnis. LM Studio und Cloud sind ausdrücklich nicht live geprüft. Ein abgeschlossener Prüfauftrag ist keine pauschale Modellfreigabe. [Gesamtprüfung](abschlusspruefung.md) und [erweiterter V1–V2-Bericht](../ARCHITEKTURBERICHT-V1-V2.md) gehören zum Modernisierungsbranch; der Merge bleibt beim Maintainer.
