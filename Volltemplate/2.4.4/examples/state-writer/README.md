# Optionale Nachweisrolle

`projekt-statuspflege` ist **kein Teil des aktiven Kern-Templates** und bleibt standardmäßig inaktiv. Die Kernrollen lassen den Menschen Nachweise in `.project/work.md` eintragen. Das Beispiel demonstriert eine eigene, technisch engere Rolle für Teams, die den einzelnen Eintrag einem Agenten überlassen und ihn trotzdem ausdrücklich prüfen möchten. Sie darf nur exakt `.project/work.md` lesen und dafür eine native Edit-Freigabe anfragen. Produktcode, Shell, externe Dateien und weitere Agenten sind im geprüften Profil nicht zugänglich.

Nur verwenden, wenn `.project/work.md` wirklich die führende Akte ist. Diese Beispielrolle nicht für [SQLite](../task-admin/README.md) oder das [JSON-Aufgabenbuch](../task-ledger/README.md) aktivieren. Sie ist nicht `projekt-nachweispflege` und pflegt keine SQLite-Nachweise. Standardagent und Kernablauf bleiben unverändert.

## Bewusst aktivieren

1. Prüfe [die Agentendatei](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/examples/state-writer/projekt-statuspflege.md). Kopiere **nur diese Datei** in `.opencode/agents/` des Zielprojekts. Benenne sie nicht um und ergänze die Rolle nicht als `default_agent`. Prüfe, dass keine gleichnamige globale Agentendatei oder abweichende Session-Policy wirkt.
2. Wähle die Rolle manuell. Benenne die bestehende Step-ID, die konkrete Beobachtung und den tatsächlich geprüften Stand. Beispiel: „Entwirf den Nachweis für T-002: `python3 check.py`, Exitcode 0, erwartete Ausgabe X, geprüft am Diff Y.“ Das ist ein Beispieltext und kein behauptetes Prüfergebnis.
3. Prüfe den vorgeschlagenen **Nachweiseintrag** und bestätige erst dann in derselben Session genau diesen Text. Prüfe den nativen Schreibantrag und erlaube die Änderung höchstens einmal. Kein `--auto`, keine dauerhafte Genehmigung. Falscher Umfang, fehlender Nachweis oder widersprüchlicher Stand: ablehnen und stoppen.
4. Kontrolliere den Diff. Die Rolle übernimmt **keine Statusentscheidung**, startet keinen weiteren Step und darf keinen Produktcode ändern. Du bestätigst Status oder Abschluss separat. Deinstallation: die optionale Agentendatei entfernen.

## Tatsächlich geprüft

Der frühere Test lief im **vollständigen Quell-Checkout** mit OpenCode 2.4.4. Im Volltemplate fehlt das Modul `governance_fixture`; der Versuch endet vor dem eigentlichen Lauf. Details zum Quell-Checkout und den [Nachweisgrenzen](../../PRUEFUNG.md).

Der Test startet ein natives OpenCode-Exemplar in einem temporären Projekt und antwortet mit einem deterministischen Modell-Dummy auf der Loopback-Schnittstelle. Er hat die erlaubte Datei gelesen, vor genau einem erlaubten Edit eine native Rückfrage beobachtet, den nächsten einmaligen Edit abgelehnt und den Produktdatei-Edit, Shell-Aufruf sowie externen Dateizugriff abgewiesen. Die Testdatei blieb bis zur einmaligen Antwort unverändert; die Produktdatei änderte sich nicht. Delegations-/Shell-/Execute-Tools wurden in diesen Requests nicht angeboten. Kein Providerkonto, kein reales Modell und keine produktiven Dateien beteiligt.

**Grenze:** Der Test belegt die native Dateigrenze und den Freigabeverfahren für Werkzeuge für dieses isolierte Profil. Er beweist weder, dass ein echtes Modell den Dialogprompt korrekt befolgt, noch dass OpenCode Schreibrechte auf eine einzelne Markdown-Zeile beschränkt. Ein Aufruf von `edit` oder `write` für die erlaubte Datei könnte bei Zustimmung auch den falschen Inhalt ändern. Deshalb Eintrag prüfen, nur einmal erlauben und nachher den Diff prüfen. Eine Projekt-Policy ist keine Betriebssystem-Sandbox. Siehe [OpenCode-Permissions](https://opencode.ai/docs/permissions/) und [Audit #3](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/maintainer/audit-03-agenten.md).
