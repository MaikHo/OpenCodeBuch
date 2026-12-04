---
name: step-workflow
description: "Preview and implement one explicitly released step; keep the evidence handoff independent."
---
# Ein Step, ein Nachweis

1. Lies Auftrag, Step-ID, Akzeptanz und geplante Prüfung. Gib die Vorschau lesend aus. Fehlender Scope oder widersprüchlicher Stand bedeutet Rückfrage, nicht Schreibversuch.
2. Der Mensch erteilt die fachliche Freigabe durch den getrennten Command /arbeit-ausfuehren für die zuvor angezeigte Step-ID in derselben Session. Nicht aus gespeicherten Zuständen, Rollenwahl oder Toolfreigaben ableiten.
3. Danach nur im bestätigten Scope arbeiten. Der Mensch entscheidet jeweils über die tatsächlich angeforderten Pfade. Fremde Änderungen nicht überschreiben. Bei Scope-Wechsel oder unklarer Wirkung stoppen.
4. Existierende Tests nicht passend machen, um den Step grün erscheinen zu lassen. Shell- und Arbeitsstands-Schreibzugriff sind im Kern gesperrt. Der Mensch führt die vereinbarte Prüfung aus oder liefert nachvollziehbare Evidenz; fehlende Ausführung bleibt not_run.
5. Resultat, Exitcode, Zeitpunkt und Artefaktbezug als Vorschlag zur manuellen Übernahme ausgeben. Die unabhängige Arbeitsakte ist kein Freigabespeicher. Ergebnis zeigen, STOP und lesenden Wiedereinstieg mit /arbeit-status empfehlen.
