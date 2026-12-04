# Optionales Ticket Intake / Optional ticket intake

Dieses Beispiel trennt **Entwurf**, **lokalen Arbeitsstatus** und **externe Referenz**. Es ist nicht Teil der Standardvorlage und führt bei der Installation, im Skill und im Prüfhelfer keine Veröffentlichung aus. Der Helfer verarbeitet vorbereitete Entwürfe deterministisch; er zerlegt keine natürliche Sprache selbst.

This optional example reviews prepared drafts locally and emits a dry-run proposal. It neither creates issues nor writes files. The [local task ledger](../task-ledger/README.md) is authoritative for implementation state; issue links are metadata, not remote state or approval.

## Schnellprobe (Python 3, Standardbibliothek)

Aus dem vollständigen Repository:

```bash
intake=Template/examples/ticket-intake
python3 "$intake/preview.py" \
  --ledger "$intake/fixtures/ledger.json" \
  --links "$intake/fixtures/links.json" \
  --candidates "$intake/fixtures/candidates.json"
python3 "$intake/test_preview.py" -v
```

Der [synthetische Auftrag](fixtures/anforderung.md) wurde in [drei vorbereitete Entwürfe](fixtures/candidates.json) geschnitten. Kopfzeilenprüfung ist bereits als `T-001` bekannt. Vorschlag: Diagnose als `T-002` nach `T-001`; Regressionstest als `T-003` nach der Diagnose. Die jeweiligen Prüfungen sind vorgesehen, aber **nicht ausgeführt**. Der Preview verändert keine Datei und ruft keinen Dienst auf.

| Dokument | Führende Information |
|---|---|
| `ledger.json` | Task-ID, Ziel, akzeptierte Kriterien, Abhängigkeiten, Auswahl, Arbeitsstatus und Nachweis. In einem realen großen Projekt ausschließlich das [v1-Task-Ledger](../task-ledger/README.md) hierfür nutzen. |
| `links.json` | Je Task-ID nur lesbarer Scope für Dublettenprüfung, stabile Quellenreferenzen und optional bestätigte externe Issue-URL. Kein Status, keine Freigabe und keine Secrets. |
| `candidates.json` | Zu prüfende Entwürfe, insbesondere Nicht-Ziele und geplante Prüfmethode. Die Eingabe ist kein Arbeitsauftrag. |

Quellenreferenz in der Form `DOCUMENT#section` mit stabilem Teilbezug wählen, etwa `REQ-CSV-004#diagnostics`. Bei neuer Revision einer Quelle bleibt die Teil-ID möglichst gleich; zur nachvollziehbaren Belegstelle im Entwurf die konkrete Revision und den Pfad zusätzlich notieren. Freitextsuchergebnisse oder ein Titel allein sind kein Beleg. Scope-Werte sind lesbare Begriffe, **keine** Durchsetzung eines Pfad- oder Berechtigungsfilters.

### Dublettenprüfung und Grenzen

- Prüft bekannte stabile Quellenbezüge sowie normalisierte Titel-Scope-Paare (Unicode NFKC, Casefolding, zusammengefasste Leerzeichen, ungeordnete Scope-Liste). Keine semantische oder externe GitHub-/GitLab-Suche. Ähnliche Ziele mit anderen Quellen/Fassungen separat vom Menschen überprüfen.
- Gleicher bekannter Quellbezug bei geändertem Titel/Scope, widersprechende Kandidaten, fehlende Scope-Metadaten bei gleichem Titel, doppelte Eingaben oder nicht auflösbare Abhängigkeiten halten den ganzen Preview an: Exit 2, kein Teilimport, keine Dateiveränderung. Bei einem bekannten Treffer mit geänderten Abnahmekriterien, Ziel, Abhängigkeiten oder Priorität ebenfalls zuerst klären, nie still ersetzen. Ein Treffer korrigiert keine Scope- oder Quellenmetadaten.
- Ein syntaktisch zulässiges `https`-Issue-URL-Format beweist weder Existenz noch Zielberechtigung. Der Helfer ruft keine URLs ab. Maximal 512 KiB pro Eingabedatei und 100 Entwürfe pro Batch. Kein Schutz gegen parallele menschliche Änderungen oder verteilte Idempotenz; die Revisionswerte kennzeichnen gelesene Stände.

### Bewusster Übergang zur lokalen Pflege

1. Probe und menschliche Kontrolle zuerst. `ledger_import_proposal` ist das Feldlayout des lokalen v1-Ledgers; im Vorschlag steht jede neue Task auf `proposed`. `review_notes` enthält den Nachweisplan, nicht das tatsächliche Ergebnis. Für eine fachliche Übernahme auch Nicht-Ziele und die Quellbelege anhand des geprüften Entwurfs nachvollziehbar halten.
2. **Nach** ausdrücklicher Genehmigung den geprüften Abschnitt separat als JSON-Array speichern. Links- und Kandidatenrevision erneut vergleichen. Nur wenn unverändert, den bestehenden `ledger.py import --expect <ledger_revision> <geprüfte-datei>` bewusst verwenden. Konflikte zuerst klären.
3. Erst nach erfolgreichem Import die dazugehörigen neuen Zuordnungen aus `link_proposal` prüfen und manuell in die Verbindungstabelle übernehmen. Der Import und der Link-Eintrag sind nicht atomar: Falls nur der Import erfolgt ist, vorhandene Task zuerst abgleichen und Metadaten vervollständigen, **nicht erneut importieren**. Auch danach ist kein Implementierungsschritt freigegeben.

### Aktivieren und optional extern veröffentlichen

Nur bei Bedarf [den Skill](.opencode/skills/ticket-intake/SKILL.md) aus diesem Beispiel in den aktiven Projekt-Skillordner übernehmen. Eine Standard-Policy, die nur Kern-Skills erlaubt, muss für genau diesen Skill **bewusst** geprüft und bei Bedarf eng ergänzt werden; keine pauschale Berechtigungsaufweitung. Die README demonstriert nichts über eine reale Modellentscheidung.

Für eine externe Ausgabe OpenCode, GitHub-CLI, GitLab-CLI oder einen geprüften Connector ausschließlich manuell und nach einer separaten Freigabe für **dieses** Ziel und **diesen** Inhalt nutzen. Repository/Projekt, Sichtbarkeit und verwendete Identität prüfen; offene **und** geschlossene Einträge über Titel, lokale ID und stabilen Bezug suchen. Serverantwort bei zeitlich unklarem Ausgang nachprüfen, keine automatische Wiederholung. Erst nach der beobachteten Bestätigung die Issue-URL in die Link-Tabelle übernehmen. Kein Copy-Paste von Tokens, Cookies, internen Daten oder produktiven Logauszügen. Schließen im externen System aktualisiert den lokalen Status nicht.

Eine externe CLI/API/MCP-Operation, eine tatsächliche Modellnutzung des Skills und Publikations-Berechtigungen wurden **nicht getestet**. Die passende [Abnahmeliste](../../../maintainer/design-05-ticketing.md) trennt diese Punkte vom lokalen Lauf.
