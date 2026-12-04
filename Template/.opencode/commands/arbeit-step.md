---
description: "Read-only step preview / Step und Freigabe prüfen, ohne zu ändern"
agent: projekt-plan
subagent: false
---
Vorgeschlagene Step-ID (nur Auswahl): $ARGUMENTS

Lies AGENTS.md, .project/context.md und .project/work.md. Nur eine existierende, ausführbare Step-ID akzeptieren. Zeige Ziel, konkret erlaubte Pfade, Nicht-Ziele und geplante Prüfung. Fehlende oder widersprüchliche Angaben als Blocker ausweisen. Keine Änderung, keine Shell, keine automatische Rollenumschaltung.

Wenn die Vorschau eindeutig ist: Der Mensch kann den konkret angezeigten Step in dieser Session bewusst mit /arbeit-ausfuehren <ID> genehmigen. Du führst den Command nicht selbst aus. Freitext, ein gespeicherter Status oder eine frühere Session sind keine Freigabe.
