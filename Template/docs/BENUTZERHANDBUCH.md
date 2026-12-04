# Benutzerhandbuch

## Bestehendes Projekt kennenlernen

Mit `projekt-plan` beginnen. Projektdateien und tatsächliche Tests lesen; Architektur aus Belegen beschreiben. Trenne `observed` (belegt), `decided` (dokumentiert), `unknown` (Grund unbekannt) und `conflict` (Quellen widersprechen sich). Das Template ergänzt Projektregeln, es schreibt keine Architektur vor.

## Eine Änderung durchführen

Angenommen, eine .NET-Funktion weist Leerzeichen nicht ab. Keine globale Modernisierung starten: Die Spec fordert einen reproduzierbaren Test, ein minimales Verhalten und keine Änderung der öffentlichen API. Der Plan kann aus (1) Regressionstest und (2) Fix bestehen. Zeige den Schritt mit `/arbeit-step <ID>` lesend an und gib genau diesen erst dann mit `/arbeit-ausfuehren <ID>` frei. Bestätige konkrete Dateioperationen einzeln nach sichtbarem Scope. Bei einem absichtlich roten Regressionstest ist der erwartete Fehler ein Beleg für den Testaufbau, nicht ein grüner Build.

Die aktuelle Umsetzungsrolle hat keine Shell und schreibt nicht in die Arbeitsakte. Prüfe den Diff und den Test außerhalb der Rolle; übernimm echte Evidenz anschließend selbst. Wenn eine Prüfung nicht ausgeführt werden kann, notiere präzise warum. Mit `/arbeit-status` kehrst du zur lesenden Rolle zurück. Zeige den Diff; Commit und Push gehören dem Menschen. Für einen unbekannten Projektbereich zuerst `/arbeit-plan`, für Wiederaufnahme `/arbeit-status`, für eine lesende Sicht auf Anforderungen und Befunde `/arbeit-review`.

## Lesenden Review vorbereiten

1. Erzeuge für den **konkreten Step** einen kleinen, bereinigten Diff und einen Testbeleg. Notiere Ausgangscommit, erlaubten Scope, tatsächlich ausgeführten Befehl, Ergebnis und nicht ausgeführte Prüfungen. Entscheide bewusst, ob du staged, unstaged oder neue Dateien beurteilen lässt: Ein einzelnes `git diff` deckt nicht alles ab. Entziehe Secrets und unnötige personenbezogene Daten, insbesondere vor Übergabe an einen Cloud-Provider.
2. Hänge die beiden Ausschnitte ausdrücklich an oder lege sie in einer bewusst für den Reviewer zugänglichen Workspace-Ablage ab. Für flüchtige Dateien eine lokale Ausschlussregel wählen und vor dem Commit kontrollieren, dass die Artefakte nicht versehentlich eingecheckt werden. Im synthetischen Testprojekt können sie etwa `evidence/change.diff` und `evidence/verification.txt` heißen.
3. Rufe beispielsweise `/arbeit-review T-001; prüfe evidence/change.diff und evidence/verification.txt` auf. Der native Command startet im Hintergrund genau die Review-Rolle; die Hauptrolle bleibt unverändert. `projekt-review` darf die bereitgestellte Evidenz lesen, aber nicht selbst per Shell ermitteln, Dateien ändern oder weitere Agenten als Tool starten.
4. Überprüfe die zurückgegebenen Befunde. Wenn Evidenz fehlt, ist das Review begrenzt, nicht bestanden. Eine Hintergrundmeldung ist keine Freigabe und startet keine Umsetzung.

Die [Laufzeitprüfung](../../maintainer/audit-11-review.md) belegt diesen Backend-Pfad für OpenCode v2.4.4 im isolierten Projekt. Sie ersetzt nicht die Prüfung deiner effektiven Konfiguration, deiner Toolrechte oder der Qualität des gewählten Modells.

## Klein anfangen und gezielt erweitern

Für ein kleines Modell: nur die berührten Dateien laden, einen Testlauf begrenzen, Optionallogs mit deterministischen Filtern kürzen, keine zusätzlichen MCP-Tools aktivieren. Wenn das Modell das falsche Tool wählt oder Scope ausweitet, stoppen und entweder stärker eingrenzen oder das Modell wechseln. Erst bei wiederholtem Nutzen einen zusätzlichen Skill oder Adapter anlegen; dafür eine neue Testpflicht und Vertrauensgrenze definieren.

Weiter: [Quickstart](QUICKSTART.md) · [Workflow](WORKFLOW.md) · [Permissions](PermissionTools.md) · [Datei-Referenz](DATEI-REFERENZ.md).
