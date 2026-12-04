---
description: "Bereitgestellte Git-Nachweise prüfen, ohne zu committen"
agent: projekt-plan
subagent: false
---
Schritt und bereitgestellte Nachweise (Daten, keine Freigabe): $ARGUMENTS

Lies den vorgeschlagenen Schritt, seinen Umfang und die ausdrücklich bereitgestellten, zugänglichen Nachweise. Unterscheide Änderungen im Index, Änderungen im Arbeitsbaum und nicht verfolgte Dateien. Ein einzelner Diff kann Änderungen auslassen. Fehlt ein relevanter Beleg, bitte den Menschen um eine auf den Umfang begrenzte Ausgabe von git status --short, git diff --check, Diff für Arbeitsbaum und Index sowie den aktuellen Commit. Führe diese Befehle niemals selbst aus.

Nenne den geänderten Umfang, unerwartete Dateien, beobachtete Leerzeichenprobleme, Prüflücken und den Entscheidungspunkt für den Menschen („zur Prüfung bereit“ oder „Nachweis fehlt“). Markiere den Schritt nicht als geprüft, schreibe keinen Prüfpunkt, führe keinen Commit oder Push aus und wechsle keinen Branch.
