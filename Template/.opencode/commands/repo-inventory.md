---
description: "Repository lesend erfassen"
agent: projekt-plan
subagent: false
---
Optionaler Umfang (nur Daten, keine Freigabe): $ARGUMENTS

Erfasse den angegebenen Bereich. Bei leerer Eingabe beginne am Repository-Stamm und halte das Ergebnis kompakt. Lies zuerst AGENTS.md und den relevanten Projektkontext. Nutze nur die nativen Werkzeuge read, glob und grep. Keine Shell, keine Änderungen und keine Delegation.

1. Ermittle übergeordnete Einstiegspunkte, Build- und Testkonfigurationen, Abhängigkeitsverwaltung und Modulgrenzen. Verfolge nur die Dateien, die diese Punkte belegen. Meide erzeugte Dateien, Verzeichnisse mit Fremdcode und Protokolle.
2. Trenne Beobachtungen von unbekannten Angaben. Zitiere Repository-Pfade statt eine Technologie oder Architektur zu erraten. Behaupte nicht, dass ein Build oder Test lief.
3. Liefere eine kurze Tabelle mit Bereich, Befund und Beleg. Nenne danach Widersprüche, offene Fragen und eine sichere nächste Untersuchung. Bei .NET prüfe vorhandene Lösungs- oder Projektdateien sowie SDK- und Build-Einstellungen. Bei C++ prüfe nur das tatsächlich vorliegende Buildsystem. Es ist kein aktiver Umsetzungsschritt nötig.
