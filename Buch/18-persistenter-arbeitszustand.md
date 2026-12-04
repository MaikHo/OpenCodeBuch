# 18. Persistenter Arbeitszustand

Der Chat darf verschwinden. Zwei kurze Dateien bleiben führend:

| Datei | Inhalt |
|---|---|
| `.project/context.md` | Langlebige, belegte Projektdaten, technische Grenzen, wichtige Pfade. |
| `.project/work.md` | Aktuelle Spec und Nicht-Ziele, Steps mit IDs und Status, erlaubter Scope, Prüfkriterien, tatsächliche Evidenz, Blocker und nächster Vorschlag. |

Zustände haben keine Autorisierungswirkung. Ein nächster Step ist ein Vorschlag. Zum Wiederanlauf das Arbeitsverzeichnis und relevante Diffs kontrollieren, dann festhalten, was bereits nachweisbar erledigt und was noch offen ist. Eine abgebrochene Session kann Änderungen hinterlassen, auch wenn sie keinen Stand dokumentiert hat. Nicht still überschreiben oder fälschlich abschließen.

## Mehr Zustand erst bei konkretem Bedarf

Eine Datei reicht für einen aktiven Arbeitsstrang. Mehrere unabhängige Teams brauchen ggf. getrennte Tickets oder Git-Historie, nicht eine Kette von Zustandskopien. Laufzeit-Checkpoints für einen produzierenden Orchestrator sind ein anderes Problem: Sie speichern ausführbaren Zustand und brauchen ggf. transaktionale Übergänge und Idempotenz. Die Markdown-Akte dieses Templates ist eine menschlich prüfbare Übergabe, keine Exactly-once-Garantie.
