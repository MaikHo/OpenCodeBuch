# Benutzerhandbuch

## Bestehendes Projekt kennenlernen

Mit `projekt-plan` beginnen. Projektdateien und tatsächliche Tests lesen; Architektur aus Belegen beschreiben. Trenne `observed` (belegt), `decided` (dokumentiert), `unknown` (Grund unbekannt) und `conflict` (Quellen widersprechen sich). Das Template ergänzt Projektregeln, es schreibt keine Architektur vor.

## Eine Änderung durchführen

Angenommen, eine .NET-Funktion weist Leerzeichen nicht ab. Keine globale Modernisierung starten: Die Spec fordert einen reproduzierbaren Test, ein minimales Verhalten und keine Änderung der öffentlichen API. Der Plan kann aus (1) Regressionstest und (2) Fix bestehen. Bestätige jeweils nur den benannten Schritt mit den erlaubten Pfaden. Bei einem absichtlich roten Regressionstest ist der erwartete Fehler ein Beleg für den Testaufbau, nicht ein grüner Build.

Wenn eine Prüfung nicht ausgeführt werden kann, notiere präzise warum. Zeige den Diff; Commit und Push gehören dem Menschen. Für einen unbekannten Projektbereich zuerst `/arbeit-plan`, für Wiederaufnahme `/arbeit-status`, für eine lesende Sicht auf Anforderungen und Befunde `/arbeit-review`.

## Klein anfangen und gezielt erweitern

Für ein kleines Modell: nur die berührten Dateien laden, einen Testlauf begrenzen, Optionallogs mit deterministischen Filtern kürzen, keine zusätzlichen MCP-Tools aktivieren. Wenn das Modell das falsche Tool wählt oder Scope ausweitet, stoppen und entweder stärker eingrenzen oder das Modell wechseln. Erst bei wiederholtem Nutzen einen zusätzlichen Skill oder Adapter anlegen; dafür eine neue Testpflicht und Vertrauensgrenze definieren.

Weiter: [Quickstart](QUICKSTART.md) · [Workflow](WORKFLOW.md) · [Permissions](PermissionTools.md) · [Datei-Referenz](DATEI-REFERENZ.md).
