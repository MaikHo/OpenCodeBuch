---
name: step-workflow
description: "Genau einen ausdrücklich freigegebenen Schritt vorbereiten und umsetzen; Nachweis getrennt übergeben"
---
# Ein Schritt, ein Nachweis

1. Lies Auftrag, Schritt-ID, Akzeptanzkriterien und geplante Prüfung. Gib die Vorschau lesend aus. Bei fehlendem Umfang oder widersprüchlichem Stand nachfragen, nicht schreiben.
2. Der Mensch erteilt die fachliche Freigabe durch den getrennten Befehl `/arbeit-ausfuehren` für die zuvor angezeigte Schritt-ID in derselben Sitzung. Leite sie nicht aus gespeichertem Zustand, Rollenwahl oder Werkzeugfreigaben ab.
3. Arbeite danach nur im bestätigten Umfang. Der Mensch entscheidet jeweils über die tatsächlich angeforderten Pfade. Überschreibe keine fremden Änderungen. Halte bei abweichendem Umfang oder unklarer Wirkung an.
4. Passe bestehende Tests nicht an, um den Schritt erfolgreich erscheinen zu lassen. Shell und Schreibzugriff auf den Arbeitsstand sind im Kern gesperrt. Der Mensch führt die vereinbarte Prüfung aus oder liefert nachvollziehbare Belege. Eine fehlende Ausführung bleibt `not_run`.
5. Gib Ergebnis, Exitcode, Zeitpunkt und Artefaktbezug als Vorschlag zur manuellen Übernahme aus. Die unabhängige Arbeitsakte ist kein Freigabespeicher. Zeige das Ergebnis, halte an (STOP) und empfehle den lesenden Wiedereinstieg mit `/arbeit-status`.
