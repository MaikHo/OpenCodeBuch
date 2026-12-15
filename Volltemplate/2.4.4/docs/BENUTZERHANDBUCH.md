# Benutzerhandbuch

## Bestehendes Projekt kennenlernen

Mit `projekt-plan` beginnen. Projektdateien und tatsächliche Tests lesen; Architektur aus Belegen beschreiben. Trenne `observed` (belegt), `decided` (dokumentiert), `unknown` (Grund unbekannt) und `conflict` (Quellen widersprechen sich). Das Template ergänzt Projektregeln, es schreibt keine Architektur vor.

## Eine Änderung durchführen

Angenommen, eine .NET-Funktion weist Leerzeichen nicht ab. Keine globale Modernisierung starten: Die Spezifikation fordert einen reproduzierbaren Test, ein minimales Verhalten und keine Änderung der öffentlichen API. Der Plan kann aus (1) Regressionstest und (2) Fix bestehen. Zeige den Schritt mit `/arbeit-step <ID>` lesend an und gib genau diesen erst dann mit `/arbeit-ausfuehren <ID>` frei. Bestätige konkrete Dateioperationen einzeln nach sichtbar erlaubtem Änderungsumfang. Bei einem absichtlich roten Regressionstest ist der erwartete Fehler ein Beleg für den Testaufbau, nicht ein grüner Build.

Die aktuelle Umsetzungsrolle hat keine Shell und schreibt nicht in die Arbeitsakte. Prüfe den Diff und den Test außerhalb der Rolle; übernimm den tatsächlichen Prüfnachweis anschließend selbst. Wenn eine Prüfung nicht ausgeführt werden kann, notiere präzise warum. Mit `/arbeit-status` kehrst du zur lesenden Rolle zurück. Zeige den Diff; Commit und Push gehören dem Menschen. Für einen unbekannten Projektbereich zuerst `/arbeit-plan`, für Wiederaufnahme `/arbeit-status`, für eine lesende Sicht auf Anforderungen und Befunde `/arbeit-review`.

Bei SQLite-Aufträgen erfasst die [Nachweispflege](../examples/task-admin/README.md) den von dir gelieferten Beleg in SQLite. Sie führt den Test nicht aus und nimmt die Arbeit nicht ab. Die daraus erzeugte Markdown-Vorschau führst du nicht parallel fort.

## Lesende Prüfung vorbereiten

1. Erzeuge für den **konkreten Schritt** einen kleinen, bereinigten Diff und einen Testbeleg. Notiere Ausgangscommit, erlaubten Änderungsumfang, tatsächlich ausgeführten Befehl, Ergebnis und nicht ausgeführte Prüfungen. Entscheide bewusst, ob du Änderungen im Git-Index, Änderungen im Arbeitsverzeichnis oder neue Dateien beurteilen lässt: Ein einzelnes `git diff` deckt nicht alles ab. Entferne Zugangsdaten und unnötige personenbezogene Daten, insbesondere vor Übergabe an einen Cloud-Provider.
2. Hänge die beiden Ausschnitte ausdrücklich an oder lege sie in einer bewusst für die Prüfrolle zugänglichen Datei im Arbeitsbereich ab. Für flüchtige Dateien eine lokale Ausschlussregel wählen und vor dem Commit kontrollieren, dass die Artefakte nicht versehentlich eingecheckt werden. Im synthetischen Testprojekt können sie etwa `evidence/change.diff` und `evidence/verification.txt` heißen.
3. Rufe mit selbst formulierten Angaben beispielsweise `/arbeit-review T-001; prüfe evidence/change.diff und evidence/verification.txt` auf. Füge keine fremden Inhalte, Diffs, Logs oder Tickettexte in die Slash-Zeile ein. Der native Befehl startet im Hintergrund genau die Prüfrolle; die Hauptrolle bleibt unverändert. `projekt-review` darf die bereitgestellten Nachweise lesen, aber nicht per Shell ermitteln, keine Dateien ändern und keine weiteren Agenten über ein Werkzeug starten. Siehe die [Grenze für Slash-Eingaben](PermissionTools.md#slash-eingabe-ist-kein-kanal-für-fremdtexte).
4. Überprüfe die zurückgegebenen Befunde. Fehlen Nachweise, ist nur eine eingeschränkte Prüfung möglich; es gibt kein bestätigtes Bestehen. Eine Hintergrundmeldung ist keine Freigabe und startet keine Umsetzung.

Die [Laufzeitprüfung](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/maintainer/audit-11-review.md) belegt diesen Ablauf im Backend für OpenCode v2.4.4 im isolierten Projekt. Sie ersetzt nicht die Prüfung deiner effektiven Konfiguration, deiner Toolrechte oder der Qualität des gewählten Modells.

## Klein anfangen und gezielt erweitern

Für ein kleines Modell: nur die berührten Dateien laden, einen Testlauf begrenzen, optionale Protokolle mit deterministischen Filtern kürzen, keine zusätzlichen MCP-Tools aktivieren. Wenn das Modell das falsche Tool wählt oder den freigegebenen Änderungsumfang überschreitet, stoppen und entweder stärker eingrenzen oder das Modell wechseln. Erst bei wiederholtem Nutzen einen zusätzlichen Skill oder Adapter anlegen; dafür eine neue Testpflicht und Vertrauensgrenze definieren.

Weiter: [Schnelleinstieg](QUICKSTART.md) · [Workflow](WORKFLOW.md) · [Berechtigungen](PermissionTools.md) · [Datei-Referenz](DATEI-REFERENZ.md).
