---
name: step-workflow
description: "Implement one explicitly approved step and persist its verification evidence; Kleinschritte und Wiederaufnahme."
---
# Ein Step, ein Nachweis

1. Lies den gespeicherten Auftrag, finde die Step-ID und identifiziere Akzeptanz sowie geplante Prüfung. Bei fehlendem Scope oder widersprüchlichem Arbeitsstand nur Rückfrage.
2. Frage mit ID, Änderungsgrenzen und geplanter Prüfung nach genau einer ausdrücklichen menschlichen Freigabe. Nicht aus dem Arbeitsstand ableiten. Plan- oder Toolfreigabe ist keine Freigabe für weitere Steps.
3. Nach Freigabe nur den nötigen Kontext lesen. Vor dem Ändern den vorhandenen Diff beachten. Statische oder echte Prüfungen passend zum Projekt wählen. Bei Scope-Wechsel oder unklarer Auswirkung stoppen.
4. Vorhandene Tests nicht passend machen, um den Step grün erscheinen zu lassen. Resultat, Exitcode, Zeitbezug und relevante Artefakte als Nachweis festhalten, ohne Secrets oder rohe lange Logs einzutragen.
5. Den Status in `.project/work.md` nur wahrheitsgemäß ändern. Fehlende Prüfung ist `not_run`, ein echter Fehler ist `failed`. Nur bei belegter Erfüllung `verified`; sonst konkretes Hindernis nennen. Der neue Eintrag ist keine spätere Freigabe. Ergebnis, Risiken und nächster Vorschlag: **STOP**.
