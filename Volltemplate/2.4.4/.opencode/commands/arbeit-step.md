---
description: "Schritt lesend prüfen, ohne Änderungen oder Freigabe"
agent: projekt-plan
subagent: false
---
Schritt-ID (nur Auswahl): $ARGUMENTS

Befolge AGENTS.md. Verwende das native Werkzeug read für .project/work.md und finde die Zeile zur Schritt-ID. Lade den Projektkontext nur nach, wenn er zur Einordnung nötig ist. Ohne gelesenes Ergebnis für diese ID: BLOCKIERT, fehlenden Beleg nennen, keine Platzhalter als Vorschau ausgeben.

Gib knapp aus: **ID | erlaubte Pfade | Nicht-Ziele | vorgesehene Prüfung | Freigabe: offen**. Referenziere die Zeile mit dem vereinbarten Umfang; der Pfad zur Arbeitsakte selbst ist kein erlaubter Änderungsbereich. Keine Änderung, keine Shell und kein Rollenwechsel. Nur der Mensch kann anschließend denselben geprüften Schritt in dieser Sitzung ausdrücklich mit /arbeit-ausfuehren <ID> freigeben. Du startest diesen Befehl nicht.
