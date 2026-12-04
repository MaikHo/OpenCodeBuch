---
description: "Read-only step preview / Step und Freigabe prüfen, ohne zu ändern"
agent: projekt-plan
subagent: false
---
Step-ID (nur Auswahl): $ARGUMENTS

Befolge AGENTS.md. Verwende das native read-Tool für .project/work.md und finde die Zeile zur Step-ID. Projektkontext nur nachladen, wenn zur Einordnung nötig. Ohne gelesenes Ergebnis für diese ID: BLOCKIERT, fehlenden Beleg nennen, keine Platzhalter als Vorschau ausgeben.

Gib knapp aus: **ID | erlaubte Pfade | Nicht-Ziele | vorgesehene Prüfung | Freigabe: offen**. Referenziere die Zeile mit dem vereinbarten Scope; der Pfad zur Arbeitsakte selbst ist kein erlaubter Änderungsbereich. Keine Änderung, keine Shell und kein Rollenwechsel. Nur der Mensch kann anschließend denselben geprüften Step in dieser Session ausdrücklich mit /arbeit-ausfuehren <ID> freigeben. Du startest diesen Command nicht.
