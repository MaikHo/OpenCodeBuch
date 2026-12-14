# #5 · Optionaler Ticket-Workflow mit lokaler Zustandsführung

**Status: lokaler Prototyp geprüft; externe Publikation und realer OpenCode-Skill-Lauf offen.** [Issue #5](https://github.com/MaikHo/OpenCodeBuch/issues/5) · [ursprüngliches main 4350e6f](https://github.com/MaikHo/OpenCodeBuch/tree/4350e6f370383551d1faf61fc902e8fcce98a698) · [PR #1](https://github.com/MaikHo/OpenCodeBuch/pull/1) · [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4).

## Warum ein Skill und ein begrenzter Helfer?

Das alte [structure-work](https://github.com/MaikHo/OpenCodeBuch/blob/4350e6f370383551d1faf61fc902e8fcce98a698/Template/.opencode/commands/structure-work.md) strukturiert Befunde lesend und stoppt bei aktiver Arbeit am selben Scope; [create-spec-to-plan](https://github.com/MaikHo/OpenCodeBuch/blob/4350e6f370383551d1faf61fc902e8fcce98a698/Template/.opencode/commands/create-spec-to-plan.md) trennt Entwurf, Genehmigung und persistente Planung. Die modernisierte [Planrolle/Command](../Template/.opencode/commands/arbeit-plan.md) hält diese Trennung grundsätzlich aufrecht. Was bisher fehlt, ist ein eigenes Format für mehrere Ticketentwürfe, Wiedererkennen früher erfasster Quellen und optionaler Verweis auf einen externen Tracker.

Der optionale [Skill](../Template/examples/ticket-intake/.opencode/skills/ticket-intake/SKILL.md) gibt die fachliche Methode vor. Eine [lokale, reine Vorschau](../Template/examples/ticket-intake/preview.py) prüft den Kandidatenbatch gegen die bestehende [#4-Ledger-Struktur](design-04-tasks.md). Der Helper validiert den hypothetischen Gesamtstand mit dem gleichen v1-Validator. Keine weiteren Standardrollen, Commands, Plugins oder MCP-Dienste. Keine Projektänderung oder Fremdkommunikation aus dem Helper. Die Baseline-Policy muss nicht wegen eines Beispiels erweitert werden.

## Ticketinhalt und Zustandsgrenze

Ein Ticket beschreibt einen belegten Ist-Befund bzw. ein Ziel, Nicht-Ziele und kleinen Scope, überprüfbare Akzeptanzkriterien, bekannte Abhängigkeiten, Quellen sowie geplante und tatsächliche Verifikation getrennt. Stabile Teilquellen-ID verbindet mehrere Entwürfe mit je einem Teil der Anforderung. Die aktive lokale Task bzw. das v1-Ledger führt Status, Schritte und Evidenz. Es gibt keinen Abgleich mit fremden Statusfeldern. Eine getrennte, kleine Linktabelle trägt nur Task-ID → Scope für Dublettenvergleich, Quellen-IDs und optionale externe URL. Bei Konflikten zwischen der genehmigten Vorschau und Dateien/Tracker wird abgebrochen, nicht still nachgetragen.

Konkrete Endpunkte oder Dateipfade des echten Projekts müssen bei Nutzung bewusst eingesetzt werden. Ein Matcher für Quellen-ID und Unicode-normalisierte Titel/Scopes sichert **keine** inhaltliche Gleichheit. Menschlicher Review überprüft zum Beispiel paraphrasierte Fehlerfolgen, unterschiedliche Scopes und Konflikte des Versionsstands. Die Zuordnung lässt keinen zweiten Status entstehen; ein externer Verweis hat keinen Einfluss auf lokalen Abschluss oder die Step-Freigabe.

## Geprüfte Abnahmekriterien und verbleibende Punkte

| Anforderung | Stand |
|---|---|
| Einheitliches Ticketformat, geprüfte Kriterien, Abhängigkeiten und beobachtete Evidenz | Skill und Fixture trennen `verification_plan` und `actual_verification: not_run`. Statusfeld wird ausschließlich im Ledger geführt. Artefaktbezug und tatsächliche Prüfung werden nicht aus einer Modellbehauptung erzeugt. |
| Größere Anforderung in kleine Tickets schneiden und bekannte Dubletten abfangen | Ein [vorbereitetes synthetisches Beispiel](../Template/examples/ticket-intake/fixtures/anforderung.md) mit drei Teilaufgaben. Echter lokaler Preview erkennt `T-001` und zeigt nur zwei Importkandidaten mit belegten lokalen Abhängigkeiten an. Modellgenerierte Zerlegung bleibt offen; keine Behauptung über semantische oder externe Dubletten. |
| Lokal und extern verknüpfen ohne Statuskopie | Sidecar erlaubt nur Scope, Quellen und optional Issue-URL. Test lehnt fremdes Statusfeld/zugangsdatenhaltige URL ab. Nach manuellem synthetischem Import wurden die Links manuell ergänzt und ein Wiederholungslauf erzeugte keine neue Task. |
| Optionales GitHub/GitLab | In der [Anleitung](../Template/examples/ticket-intake/README.md) klar separiert: geprüfter Leseweg, offene und geschlossene Tickets prüfen, Zielsichtbarkeit und Inhalt ausdrücklich freigeben, bestehende offizielle Authentifizierung verwenden, Ergebnis verifizieren. Hier **keine** API-/CLI-/MCP-Publikation, keine echten Credentials, keine Freigabedurchsetzung in OpenCode getestet. |
| Skill, Beispiele, Nutzungsanleitung und Trockenlauf | Vorhanden. Linux/Python 3: `python3 Template/examples/ticket-intake/test_preview.py -v` mit **8 erfolgreichen Testmethoden** über reale lokale CLI-Aufrufe; Erfolg, unveränderte Dateien, alternative normalisierte Übereinstimmung, Konflikt, Duplikat, Zyklus, unvollständige Verknüpfung und temporärer v1-Import mit Wiederholungs-Preview. |

## Grenzen und Quellen

Die Vorschau schlägt IDs auf Basis der gelesenen Revision vor. Der reale Ledger-Import verwendet den erwarteten SHA-256-Wert. Ein manuell gepflegter Link-Schritt ist nicht atomar mit dem Import, und zwei unkoordinierte Schreiber werden nicht durch diesen Designentwurf gelöst. Bei Konflikt oder unklarem Tracker-Ergebnis keine automatische Wiederholung. Gereviewter Inhalt, vorab belegte Quelle und externer Schreibauftrag bleiben getrennte Entscheidungen.

[OpenCode Skills im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/skills.mdx), [Skill-Dokumentation](https://opencode.ai/docs/skills/), [Permissions-Dokumentation](https://opencode.ai/docs/permissions/), [GitHub CLI: Issue erzeugen](https://cli.github.com/manual/gh_issue_create) und [GitLab CLI: Issue erzeugen](https://docs.gitlab.com/cli/issue/create/). Die geschriebenen Dokumente ersetzen keine Prüfung des aktuell verwendeten lokalen oder externen Clients. Für einen End-to-End-Abschluss müsste der opt-in Skill in einer isolierten OpenCode-Umgebung mit einem echten Modell geprüft werden; ein externer Schreibtest geht nur bewusst im dafür freigegebenen Sandbox-Projekt.

## Separater nativer Skill-Nachweis

`python3 tools/skills_fixture.py --opencode /pfad/zu/opencode` lädt nach bewusster Übernahme und exakter Lese-Freigabe `ticket-intake` über das reale Skill-Tool von OpenCode v2.4.4. Im Linux-Lauf kam der Body beim lokalen deterministischen Provider an; kein mutierendes Tool angeboten, keine Projektdatei verändert. Damit sind opt-in Laden und der synthetische Ticket-Trockenlauf separat verifiziert. Modell-generierte Zerlegung und externe Publikation sind ausdrücklich nicht als ausgeführt belegt.
