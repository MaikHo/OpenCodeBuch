# 6. Stabiler Projektkontext

In `.project/context.md` stehen Projektziel, relevante Einstiegspunkte, technische Grenzen und Quellen. Kurz und belegbar gewinnt gegen vollständig und spekulativ. Ein kompakter Architektur-Fingerprint kann Umfang und Abhängigkeiten erklären, sollte aber kein automatisch aktualisiertes Paralleldokument werden.

Verwende vier Begriffe für die Herkunft des Wissens:

- **observed**: aus Code, Build-Datei oder dokumentierter Schnittstelle beobachtbar.
- **decided**: eine Entscheidung mit Beleg, nicht bloß eine Vermutung über Motivation.
- **unknown**: die Begründung fehlt.
- **conflict**: glaubwürdige Quellen widersprechen sich; beide benennen.

Beispiel: `Importer.cs` ruft einen Adapter auf (**observed**); warum keine Queue verwendet wird, bleibt **unknown**. Ein ADR kann die Absicht separat belegen. Architekturänderungen aufgrund eines alten Diagramms sind kein Nebenprodukt eines Bugfixes. Änderliche Step-Daten gehören in [die Arbeitsakte](18-persistenter-arbeitszustand.md).
