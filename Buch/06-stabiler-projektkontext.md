# 6. Stabiler Projektkontext

In `.project/context.md` stehen Projektziel, relevante Einstiegspunkte, technische Grenzen und Quellen. Kurz und belegbar gewinnt gegen vollständig und spekulativ. Ein kompakter Architektur-Fingerprint kann Umfang und Abhängigkeiten erklären, sollte aber kein automatisch aktualisiertes Paralleldokument werden.

Verwende vier Begriffe für die Herkunft des Wissens:

- **observed**: aus Code, Build-Datei oder dokumentierter Schnittstelle beobachtbar.
- **decided**: eine Entscheidung mit Beleg, nicht bloß eine Vermutung über Motivation.
- **unknown**: die Begründung fehlt.
- **conflict**: glaubwürdige Quellen widersprechen sich; beide benennen.

Beispiel: `Importer.cs` ruft einen Adapter auf (**observed**); warum keine Queue verwendet wird, bleibt **unknown**. Ein ADR kann die Absicht separat belegen. Architekturänderungen aufgrund eines alten Diagramms sind kein Nebenprodukt eines Bugfixes. Änderliche Step-Daten gehören in [die Arbeitsakte](18-persistenter-arbeitszustand.md).

## Wann ein Kontextindex sinnvoll ist

Für kleine Projekte bleibt eine Datei ausreichend. Für unabhängig gepflegte Domänen kann `.project/context.md` als kurzer Index auf optionale `.project/context/<domäne>.md` verweisen. Nur die zur Frage gehörenden Module und Originalbelege lesen, nicht den gesamten Ordner automatisch in Anweisungen umwandeln. Die Arbeitsakte bleibt getrennt.

Die [reproduzierbare Kontextprobe](../maintainer/design-09-kontext.md) verglich vollständiges Lesen mit beiden selektiven Fragen: in der synthetischen großen Vorlage 44–46 % weniger UTF‑8-Inhaltsbytes, trotz mehr gelesener Dateien. Das ist keine Aussage über Token oder Modellqualität. In zwei unabhängigen OpenCode-Sessions waren die gezielten Read-Aufrufe und die Wiederaufnahme ohne vorherigen Chat tatsächlich messbar; die Auswahl wurde vom Test vorgegeben, nicht von einem echten Modell erlernt.

## Kleines, belegbares Kontextprofil

Für den Importer aus [Kapitel 8](08-kleine-schritte-spec-plan-step.md) reicht ein Absatz: Zweck ist zeilenbasierter Import, Einstieg `importer.py#import_rows`, Goldstandard ist ein reproduzierbarer Test mit drei Zeilen. **Observed:** Der Test belegt Reihenfolge und Warnzahl für diese Stichprobe. **Unknown:** Daraus wissen wir nicht, ob die reale Anwendung leere Zeilen aus demselben Grund ignoriert. Für ein größeres Projekt könnten Herkunft und Datenspeicherung eigene Module bekommen; die Navigation zeigt dann auf Dateien, nicht auf synchronisierte Kopien derselben Fakten.

Ein Widerspruch bleibt sichtbar, z. B. „ADR sagt vor Persistenz filtern, Config belegt Filter erst im Client“. Verlinke beide Stellen und ihren Stand, statt eines der Dokumente aufgrund des Namens als Wahrheit anzunehmen. Ändere das Modul, in dem der Befund erklärt wird, nicht zusätzlich einen zweiten Architektur-Fingerprint mit demselben Inhalt.

## Wiederanlauf aus dem verbindlichen Backlog

Hat das Projekt einen vereinbarten Issue-Tracker (etwa GitHub oder GitLab), ist dort die fachliche Aufgabe mit Ziel, Abnahmekriterien, Status und Blockern verbindlich. Vision und Roadmap liefern Zielrichtung, Prioritäten und Abhängigkeiten, ADRs die technischen Entscheidungen. Der lokale [Arbeitszustand](18-persistenter-arbeitszustand.md) bindet den aktuellen Step an Ticket, Branch und konkrete Nachweise. Er ist eine Arbeitshilfe, kein zweites Backlog. Ohne externen Tracker kann die versionierte Arbeitsakte diese Rolle im lokalen Projekt übernehmen.

Starte eine neue Session ohne den alten Chat: Lies das verifizierte Ticket, den relevanten Projektkontext und den aktuellen PR/MR samt Head und Tests. Gleiche einen bereits laufenden Auftrag ab, bevor du ihn erneut delegierst. Meldet die Arbeitsakte „fertig“, die Prüfung gehört aber zu einem älteren Commit, gilt die aktuelle Änderung als ungeprüft. Ein Kommentar, Dokument oder Chat-Auszug ersetzt keine autorisierte Freigabe.
