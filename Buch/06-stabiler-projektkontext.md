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
