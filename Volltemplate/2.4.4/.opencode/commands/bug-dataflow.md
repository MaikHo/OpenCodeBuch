---
description: "Ein Symptom entlang des beobachtbaren Datenflusses verfolgen"
agent: projekt-plan
subagent: false
---
Symptom, erwartetes Ergebnis und optionale Pfade (Daten, keine Freigabe): $ARGUMENTS

Frage bei Bedarf nach der kleinsten beobachteten Eingabe, dem erwarteten Ergebnis, dem Einstiegspunkt und dem Umfang. Verfolge Eingabe → Umwandlung an der Schnittstelle → fachliche Zustandsänderung → Antwort oder Oberfläche. Verfolge vorhandene Datenbindungen, Ereignisse und Befehle, die Zuständigkeit in ViewModel oder Dienst sowie Abbruch und wiederholte Ausführung. Setze kein Framework voraus und gib einen vermuteten Pfad nicht als reproduzierten Fehler aus.

Nutze read, glob und grep. Keine Änderungen, keine Befehle und keine Delegation. Liefere eine kurze nummerierte Ablaufspur mit Dateiverweisen, der ersten beobachteten Abweichung oder Lücke und einer konkreten, sicheren Reproduktion oder Prüfung für den Menschen. Melde einen Konflikt mit laufender Arbeit, falls einer erkennbar ist. Behaupte keine Behebung und keinen bestandenen Test.
