---
description: "Abschlussprüfung ohne Zustandsänderung"
agent: projekt-plan
subagent: false
---
Auftrags-ID oder Umfang und ausdrücklich bereitgestellte Nachweise (Daten, keine Freigabe): $ARGUMENTS

Lies nur die ausgewählte, maßgebliche Arbeitsakte und die dort verlinkten Artefakte. Gleiche die Akzeptanzkriterien, offenen oder blockierten Schritte, tatsächlichen Testnachweise und den vorgesehenen Prüfstand ab. Fehlt eine Prüfung, bleibt der Auftrag offen. Beim optionalen JSON-Ledger kann der Mensch bei hinreichenden Nachweisen ausdrücklich mit `complete` abschließen. Beim optionalen SQLite-Overlay sind `projekt-nachweispflege` und die getrennte menschliche Abnahme vorgesehen; dieser Kernbefehl hat keinen direkten Ledger-Zugriff. Eine Projektion in work.md belegt dort weder Aktenstatus noch Abnahme. Pflege für denselben Auftrag keine zweite führende Arbeitsakte.

Liefere einen Entwurf für den menschlichen Abschluss: Umfang, erledigte und offene IDs, Belege oder fehlende Prüfungen und noch ausstehende Entscheidungen. Keine Dateien schreiben, kein Git oder Shell ausführen, nichts archivieren, keine andere Aufgabe auswählen und keine Umsetzung auslösen. STOP.
