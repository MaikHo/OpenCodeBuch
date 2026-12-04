# Optionale Nachweisrolle / Optional evidence writer

`projekt-statuspflege` ist **kein Teil des aktiven Kern-Templates** und bleibt standardmäßig inaktiv. Die Kernrollen lassen den Menschen Nachweise in `.project/work.md` eintragen. Das Beispiel demonstriert eine eigene, technisch engere Rolle für Teams, die den einzelnen Eintrag einem Agenten überlassen und ihn trotzdem ausdrücklich prüfen möchten. Sie darf nur exakt `.project/work.md` lesen und dafür eine native Edit-Freigabe anfragen. Produktcode, Shell, externe Dateien und weitere Agenten sind im geprüften Profil nicht zugänglich.

Use only when `.project/work.md` is the authoritative work record. With the optional JSON [task ledger](../task-ledger/README.md), do not install this role: maintain evidence through the human-operated ledger instead, not another file. No change to the default agent or the core workflow is needed.

## Bewusst aktivieren / Explicit opt-in

1. Prüfe [die Agentendatei](projekt-statuspflege.md). Kopiere **nur diese Datei** in `.opencode/agents/` des Zielprojekts. Benenne sie nicht um und ergänze die Rolle nicht als `default_agent`. Prüfe, dass keine gleichnamige globale Agentendatei oder abweichende Session-Policy wirkt.
2. Wähle die Rolle manuell. Benenne die bestehende Step-ID, die konkrete Beobachtung und den tatsächlich geprüften Stand. Beispiel: „Entwirf den Nachweis für T-002: `python3 check.py`, Exitcode 0, erwartete Ausgabe X, geprüft am Diff Y.“ Das ist ein Beispieltext und kein behauptetes Prüfergebnis.
3. Prüfe den vorgeschlagenen **Nachweiseintrag** und bestätige erst dann in derselben Session genau diesen Text. Prüfe den nativen Edit-Request und erlaube die Änderung höchstens einmal. Kein `--auto`, keine dauerhafte Genehmigung. Falscher Scope, fehlende Evidence oder widersprüchlicher Stand: ablehnen und stoppen.
4. Kontrolliere den Diff. Die Rolle übernimmt **keine Statusentscheidung**, startet keinen weiteren Step und darf keinen Produktcode ändern. Du bestätigst Status oder Abschluss separat. Deinstallation: die optionale Agentendatei entfernen.

## Tatsächlich geprüft / Actual test

Vom vollständigen Repository, mit lokal installiertem **OpenCode v2.4.4** und Python 3 (Standardbibliothek):

```bash
python3 Template/examples/state-writer/test_state_writer.py --opencode /pfad/zu/opencode
```

Der Test startet ein natives OpenCode-Exemplar in einem temporären Projekt und antwortet mit einem deterministischen Modell-Mock auf Loopback. Er hat die erlaubte Datei gelesen, vor genau einem erlaubten Edit eine native Rückfrage beobachtet, den nächsten einmaligen Edit abgelehnt und den Produktdatei-Edit, Shell-Aufruf sowie externen Dateizugriff abgewiesen. Die Testdatei blieb bis zur einmaligen Antwort unverändert; die Produktdatei änderte sich nicht. Delegations-/Shell-/Execute-Tools wurden in diesen Requests nicht angeboten. Kein Providerkonto, kein reales Modell und keine produktiven Dateien beteiligt.

**Grenze:** Der Test beweist die native Dateigrenze und den Tool-Approval-Pfad für dieses isolierte Profil. Er beweist weder, dass ein echtes Modell den Dialogprompt korrekt befolgt, noch dass OpenCode Schreibrechte auf eine einzelne Markdown-Zeile beschränkt. Ein Edit oder Write für die erlaubte Datei könnte bei Zustimmung auch den falschen Inhalt ändern. Deshalb Eintrag prüfen, nur einmal erlauben und nachher den Diff prüfen. Eine Projekt-Policy ist keine Betriebssystem-Sandbox. Siehe [OpenCode-Permissions](https://opencode.ai/docs/permissions/) und [Audit #3](../../../maintainer/audit-03-agenten.md).
