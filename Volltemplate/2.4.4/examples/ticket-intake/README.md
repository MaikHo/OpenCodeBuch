# Optionale Ticketaufnahme

Dieses Beispiel trennt **Entwurf**, **lokalen Arbeitsstatus** und **externe Referenz**. Es ist im Volltemplate als Beispiel enthalten, aber weder als Skill noch als Integrationspfad standardmäßig aktiv. Skill und Prüfhelfer veröffentlichen nichts. Der Helfer verarbeitet vorbereitete Entwürfe deterministisch; er zerlegt keine natürliche Sprache selbst.

Es prüft vorbereitete Entwürfe lokal und gibt einen unverbindlichen Vorschlag aus. Es legt weder Tickets an noch schreibt es Dateien. Das [lokale Aufgabenbuch](../task-ledger/README.md) ist für den Umsetzungsstand maßgeblich; Ticketlinks sind Metadaten, kein externer Status und keine Freigabe.

## Schnellprobe (Python 3, Standardbibliothek)

Aus der Wurzel des entpackten Volltemplates:

```bash
intake=examples/ticket-intake
python3 "$intake/preview.py" \
  --ledger "$intake/fixtures/ledger.json" \
  --links "$intake/fixtures/links.json" \
  --candidates "$intake/fixtures/candidates.json"
python3 "$intake/test_preview.py" -v
```

Der [synthetische Auftrag](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/examples/ticket-intake/fixtures/anforderung.md) wurde in [drei vorbereitete Entwürfe](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/examples/ticket-intake/fixtures/candidates.json) geschnitten. Kopfzeilenprüfung ist bereits als `T-001` bekannt. Vorschlag: Diagnose als `T-002` nach `T-001`; Regressionstest als `T-003` nach der Diagnose. Die jeweiligen Prüfungen sind vorgesehen, aber **nicht ausgeführt**. Die Vorschau verändert keine Datei und ruft keinen Dienst auf. Die maschinenlesbaren Treffergründe bleiben unverändert: `stable source` für einen stabilen Quellbezug, `normalized title/scope` für normalisierten Titel und Umfang.

| Dokument | Führende Information |
|---|---|
| `ledger.json` | Task-ID, Ziel, akzeptierte Kriterien, Abhängigkeiten, Auswahl, Arbeitsstatus und Nachweis. In einem realen großen Projekt ausschließlich das [Aufgabenbuch der Schemaversion 1](../task-ledger/README.md) hierfür nutzen. |
| `links.json` | Pro Aufgaben-ID eine lesbare Umfangsangabe zur Dublettenprüfung, stabile Quellenverweise und optional eine bestätigte externe Ticket-URL. Kein Status, keine Freigabe und keine Geheimnisse. |
| `candidates.json` | Zu prüfende Entwürfe, insbesondere Nicht-Ziele und geplante Prüfmethode. Die Eingabe ist kein Arbeitsauftrag. |

Quellenreferenz in der Form `DOCUMENT#section` mit stabilem Teilbezug wählen, etwa `REQ-CSV-004#diagnostics`. Bei neuer Revision einer Quelle bleibt die Teil-ID möglichst gleich; zur nachvollziehbaren Belegstelle im Entwurf die konkrete Revision und den Pfad zusätzlich notieren. Freitextsuchergebnisse oder ein Titel allein sind kein Beleg. Umfangsangaben sind lesbare Begriffe, **keine** Durchsetzung eines Pfad- oder Berechtigungsfilters.

### Dublettenprüfung und Grenzen

- Prüft bekannte stabile Quellenbezüge sowie normalisierte Paare aus Titel und Umfang (Unicode NFKC, Casefolding, zusammengefasste Leerzeichen, ungeordnete Liste der Umfangsangaben). Keine semantische oder externe GitHub-/GitLab-Suche. Ähnliche Ziele mit anderen Quellen/Fassungen separat vom Menschen überprüfen.
- Gleicher bekannter Quellbezug bei geändertem Titel oder Umfang, widersprechende Kandidaten, fehlende Angaben zum Umfang bei gleichem Titel, doppelte Eingaben oder nicht auflösbare Abhängigkeiten halten die gesamte Vorschau an: Exit 2, kein Teilimport, keine Dateiveränderung. Bei einem bekannten Treffer mit geänderten Abnahmekriterien, Ziel, Abhängigkeiten oder Priorität ebenfalls zuerst klären, nie still ersetzen. Ein Treffer korrigiert keine Umfangs- oder Quellenangaben.
- Ein syntaktisch zulässiges `https`-Issue-URL-Format beweist weder Existenz noch Zielberechtigung. Der Helfer ruft keine URLs ab. Maximal 512 KiB pro Eingabedatei und 100 Entwürfe pro Sammelprüfung. Kein Schutz gegen parallele menschliche Änderungen oder verteilte Idempotenz; die Revisionswerte kennzeichnen gelesene Stände.

### Bewusster Übergang zur lokalen Pflege

1. Probe und menschliche Kontrolle zuerst. `ledger_import_proposal` ist das Datenformat des lokalen Aufgabenbuchs der Schemaversion 1; im Vorschlag steht jede neue Aufgabe auf `proposed`. `review_notes` enthält den Nachweisplan, nicht das tatsächliche Ergebnis. Für eine fachliche Übernahme auch Nicht-Ziele und die Quellbelege anhand des geprüften Entwurfs nachvollziehbar halten.
2. **Nach** ausdrücklicher Genehmigung den geprüften Abschnitt separat als JSON-Array speichern. Links- und Kandidatenrevision erneut vergleichen. Nur wenn unverändert, den bestehenden `ledger.py import --expect <ledger_revision> <geprüfte-datei>` bewusst verwenden. Konflikte zuerst klären.
3. Erst nach erfolgreichem Import die dazugehörigen neuen Zuordnungen aus `link_proposal` prüfen und manuell in die Verknüpfungstabelle übernehmen. Der Import und der Link-Eintrag sind nicht atomar: Falls nur der Import erfolgt ist, vorhandene Aufgabe zuerst abgleichen und Metadaten vervollständigen, **nicht erneut importieren**. Auch danach ist kein Implementierungsschritt freigegeben.

### Aktivieren und optional extern veröffentlichen

Nur bei Bedarf [den Skill](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/examples/ticket-intake/.opencode/skills/ticket-intake/SKILL.md) aus diesem Beispiel in den aktiven Projekt-Skillordner übernehmen. Eine Standardrichtlinie, die nur Kern-Skills erlaubt, muss für genau diesen Skill **bewusst** geprüft und bei Bedarf eng ergänzt werden; keine pauschale Berechtigungsaufweitung. Die README demonstriert nichts über eine reale Modellentscheidung.

Für eine externe Ausgabe OpenCode, GitHub-CLI, GitLab-CLI oder einen geprüften Connector ausschließlich manuell und nach einer separaten Freigabe für **dieses** Ziel und **diesen** Inhalt nutzen. Repository/Projekt, Sichtbarkeit und verwendete Identität prüfen; offene **und** geschlossene Einträge über Titel, lokale ID und stabilen Bezug suchen. Serverantwort bei zeitlich unklarem Ausgang nachprüfen, keine automatische Wiederholung. Erst nach der beobachteten Bestätigung die Ticket-URL in die Verknüpfungstabelle übernehmen. Keine Tokens, Cookies, internen Daten oder produktiven Protokollauszüge einfügen. Schließen im externen System aktualisiert den lokalen Status nicht.

Eine externe CLI/API/MCP-Operation, eine tatsächliche Modellnutzung des Skills und Publikations-Berechtigungen wurden **nicht getestet**. Die passende [Abnahmeliste](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/maintainer/design-05-ticketing.md) trennt diese Punkte vom lokalen Lauf.
