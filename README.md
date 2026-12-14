# OpenCodeBuch

![OpenCodeBuch: Lesen. Anwenden. Prüfen. Ein technisches Handbuch führt zum kontrollierten Einstieg im Terminal.](.github/assets/opencodebuch.svg)

**Gib dem Agenten einen klaren Auftrag. Du entscheidest, welche Änderungen ins Projekt kommen.** Das OpenCodeBuch erklärt den technischen Hintergrund. Das mitgelieferte Template macht daraus einen Arbeitsablauf für neue und bestehende Git-Projekte, ohne einen Tech-Stack oder Modellanbieter vorzuschreiben.

[**Buch auf Deutsch lesen**](Buch/INHALT.md) · [**Englische Buchfassung**](Book_EN/CONTENTS.md) · [**Template ausprobieren**](Template/docs/QUICKSTART.md)

## Warum dieses Buch?

Ein Importer soll leere Datensätze überspringen, ohne seine API zu ändern. Das klingt nach einer kleinen Aufgabe. Trotzdem willst du wissen, **welche Dateien** der Agent anfassen darf, **welcher Test** die Änderung belegt und **wo** die nächste Session den Arbeitsstand findet. Genau diesen Fall führt das [Praxis-Kapitel](Buch/20-vollstaendiger-arbeitsablauf.md) von der ersten Analyse bis zum Review durch. Das Template liefert dafür Rollen, Commands und eine versionierbare Arbeitsakte.

![Kontrollierter Schritt: planen, bewusst freigeben, umsetzen, prüfen und danach stoppen.](.github/assets/arbeitsschritt.svg)

## Schnelleinstieg

1. **Vorbereiten.** Du brauchst Git, ein geeignetes Modell und [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4) als Testbasis. Prüfe deine Version mit `opencode --version`. Welche Build-Werkzeuge du brauchst, hängt vom Projekt ab. Optionale Beispielscripts haben eigene Voraussetzungen.
2. **Modell wählen.** Ollama oder LM Studio lokal starten und unter `/models` auswählen. Cloud bei Bedarf bewusst mit `/connect` anbinden. [Provider-Anleitung und V2-Profile](Template/config/README.md). Zugangsdaten gehören nicht ins Repo.
3. **Template im Wegwerfprojekt erproben.** Dem [Quickstart](Template/docs/QUICKSTART.md) folgen. In einem bestehenden Projekt die Regeln gezielt zusammenführen, statt Dateien ungeprüft zu überschreiben.
4. **Erst lesen, dann entscheiden.** `/arbeit-status` zeigt den Stand. `/arbeit-plan` entwirft einen Plan, gibt aber nichts frei. `/arbeit-step T-001` zeigt den schon gespeicherten Schritt, seinen Scope und seine Prüfkriterien. Nur wenn das passt, selbst in derselben Session `/arbeit-ausfuehren T-001` eingeben und zulässige Schreibanfragen einzeln bestätigen. Die ID ist ein Beispiel.
5. **Änderungen und Testergebnisse prüfen.** Lies den Diff und prüfe, welche Tests tatsächlich gelaufen sind. Nach diesem Schritt hält der Agent an. Beim Neustart liest er den Arbeitsstand aus Git und den Projektdateien. Ob du committest oder mergst, entscheidest du.

## Was möchtest du tun?

| Wenn du … | Fang hier an |
| --- | --- |
| **den Workflow verstehen** willst | [Deutsches Buch](Buch/INHALT.md) · [Englische Buchfassung](Book_EN/CONTENTS.md) · [Praxisbeispiel: einen Datenimport absichern](Buch/20-vollstaendiger-arbeitsablauf.md) |
| **die Vorlage ausprobieren** willst | [Template und Dateien](Template/README.md) · [Quickstart](Template/docs/QUICKSTART.md) · [Provider-Profile](Template/config/README.md) |
| **Agenten und ihre Rechte** einordnen willst | [Rollenübersicht](Template/docs/AGENTEN-PLAN.md) · [Agenten](Template/.opencode/agents/) · [Commands](Template/.opencode/commands/) · [Skills](Template/.opencode/skills/) · [Permissions](Template/docs/PermissionTools.md) · [V2-Projektpolicy](Template/opencode.json) |
| **nach einer Unterbrechung weiterarbeiten** willst | [Datei-Referenz](Template/docs/DATEI-REFERENZ.md) · [Spec → Plan → Step](Template/docs/WORKFLOW.md) · [Wiederaufnahme](Template/docs/CONTEXT-RESET.md) |
| **ein kleines Modell einschätzen** willst | [Abnahmelabor](Buch/24-labor-und-technische-abnahme.md) · [Beispiele](Template/examples/README.md) · [Manuell nutzbare Skripte](Template/scripts/README.md) |
| **prüfen, vergleichen oder migrieren** willst | [Prüfskript](tools/check.py) · [Prüfprotokoll](MODERNISIERUNG.md) · [Architekturbericht V1 → V2](ARCHITEKTURBERICHT-V1-V2.md) · [Migration](Template/docs/MODERNISIERUNG.md) |

Optionale Beispiele und Integrationen gehören nicht zum Pflicht-Setup. Ein kompatibler Chat-Endpunkt ist noch kein Beleg dafür, dass ein Modell Werkzeuge korrekt aufruft oder den Freigabeablauf einhält. Das Labor prüft genau diese Kombination aus Modell, Provider und Workflow.

Die [englische Ausgabe](Book_EN/CONTENTS.md) erklärt dasselbe deutschsprachige Template und behält die tatsächlichen Command- und Dateinamen bei. Auch [Praxisbeispiel](Book_EN/20-complete-workflow.md) und [Abnahmelabor](Book_EN/24-lab-and-technical-acceptance.md) gibt es auf Englisch.

[MIT-Lizenz](LICENSE)
