# 1. Das Grundprinzip

**Ziel → Beleg → Vorschlag → Freigabe → ein Step → Prüfung → STOP.** Ein guter Agent kann erklären, welche Änderung vorgesehen ist, welche Pfade betroffen sind und woran man ein korrektes Ergebnis erkennt. Ob diese Änderung jetzt passieren soll, entscheidet der Mensch.

## Was die Freigabe umfasst

Eine Freigabe gilt für den ausdrücklich genannten Step **in der aktuellen Session**, nicht für den Plan als Ganzes. Ein Command, ein Step-Status oder die Aussage eines früheren Modells sind keine Freigabe. Tool-Abfragen sind eine zusätzliche technische Hürde; sie ersetzen nicht die fachliche Freigabe. Ändert sich der Scope, ist eine neue Entscheidung nötig.

## Wann ein kurzer Ablauf reicht

Ein winziger, gut überprüfbarer Fix braucht keinen umfangreichen Plan. Ein Ziel, ein erlaubter Änderungsbereich und ein realer Nachweis reichen. Für mehrere Schritte oder eine übergebene Aufgabe bleibt [die Arbeitsakte](18-persistenter-arbeitszustand.md) nötig. Architekturentscheidungen und Belege dürfen nicht nur im Chat existieren.
