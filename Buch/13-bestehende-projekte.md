# 13. Bestehende Projekte analysieren

Plane gegen das Repository, **wie es ist**. Nenne zuerst belegte Einstiegspunkte, Module, Buildsystem und Abhängigkeiten. Suche nach genau einem Ablauf der betroffenen Funktion: etwa UI-Handler → Anwendungsschicht → Persistenz. Erhebe Konventionen aus wenigen repräsentativen Dateien, nicht aus einer Wunscharchitektur.

## Ein brauchbarer Analysebefund

| Frage | Beispiel |
|---|---|
| Wo liegt die Wahrheit? | Build-Datei und tatsächlich eingebundener Projektpfad. |
| Wie eng ist die Annahme? | „Windows-Ziel“, nicht „Build funktioniert auf Linux“. |
| Wo endet der Scope? | Keine Migration von UI, Laufzeitversion oder Buildsystem als Nebenwirkung. |
| Was kann ich tatsächlich prüfen? | Reproduzierbaren Test für die betroffene Schicht nennen; fehlendes Betriebssystem gesondert markieren. |

Für unbekannte Gründe `unknown` schreiben und die Beobachtung belegen. Ändert sich eine Architekturentscheidung, separat die Optionen, den Nachteil der getroffenen Wahl und eine überprüfbare Ausstiegsmöglichkeit notieren.
