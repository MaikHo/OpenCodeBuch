# 1. Das Grundprinzip

**Ziel → Beleg → lesende Vorschau → Freigabe → ein Step → menschlicher Prüfnachweis → STOP.** Ein guter Agent kann erklären, welche Änderung vorgesehen ist, welche Pfade betroffen sind und woran man ein korrektes Ergebnis erkennt. Ob diese Änderung jetzt passieren soll, entscheidet der Mensch.

**Das Fundament ist der fachlich verstandene Auftrag:** Ziel, repräsentative Eingaben, Grenzen und ein beobachtbares Akzeptanzkriterium vor der Umsetzung klären. Der Agent darf bestehende Belege zusammentragen und den Plan vorschlagen. Fehlt eine Regel, deren Wahl das Ergebnis verändert, fragt er konkret nach, statt sie zu erfinden. Der Mensch muss weder Parser noch Modell auswählen, aber für verbindliche Fachregeln und die Bewertung des Ergebnisses muss Fachwissen verfügbar sein. Ein grüner Build ersetzt diese Prüfung nicht.

## Was die Freigabe umfasst

Eine Freigabe gilt für den ausdrücklich genannten Step **in der aktuellen Session**, nicht für den Plan als Ganzes. In dieser Vorlage ist `/arbeit-step T-003` eine lesende Vorschau. Erst nach ihrem Abgleich startet der Mensch mit `/arbeit-ausfuehren T-003` die fachliche Freigabe. Ein gespeicherter Step-Status, die direkte Auswahl der Umsetzungsrolle oder die Aussage eines früheren Modells reichen nicht. Tool-Abfragen bleiben Einzelentscheidungen: Einen überraschenden Dateipfad ablehnen, auch wenn der Step freigegeben ist.

T-003 zu genehmigen bedeutet nicht, danach T-004 anzufangen. Am Ende prüft der Mensch und hält den beobachteten Stand fest. Nach Abbruch, Konflikt oder Scope-Änderung zuerst Diff und Akte abgleichen; kein stilles Zurücksetzen und kein Wiederanlauf alter Freigaben. Diese Vorlage setzt den Ablauf über Anweisungen und Tool-Rechte um, nicht als fälschungssichere Autorisierungsinstanz.

## Wann ein kurzer Ablauf reicht

Ein winziger, gut überprüfbarer Fix braucht keinen umfangreichen Plan. Ein Ziel, erlaubte Pfade, eine Prüfung und ein einziger Step in [der Arbeitsakte](18-persistenter-arbeitszustand.md) reichen. Auch der kurze Weg braucht Vorschau und Freigabe; er ist keine Hintertür um die Arbeitsakte. Architekturentscheidungen und Belege dürfen nicht nur im Chat existieren.
