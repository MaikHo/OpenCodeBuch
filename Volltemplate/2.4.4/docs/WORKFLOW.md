# Workflow: nachvollziehbar statt autonom

```text
Auftrag → Befund → angenommene Spezifikation und Plan → genau ein freigegebener Schritt
       → tatsächliche Verifikation → Ergebnis im Arbeitsstand → STOP
```

## Freigaben und Stopp

```mermaid
flowchart TD
    A["Lesen und genau einen Schritt anzeigen"] --> B{"Mensch stimmt diesem Schritt zu?"}
    B -->|Nein| X["Lesend bleiben und Vorschlag klären"]
    B -->|Ja| C["Mensch startet die Umsetzungsrolle bewusst"]
    C --> D{"Werkzeuganfrage passt und ist einzeln erlaubt?"}
    D -->|Nein| X
    D -->|Ja| E["Genau diesen Schritt bearbeiten"]
    E --> F{"Vereinbarte Prüfung belegt?"}
    F -->|Nein oder fehlgeschlagen| G["Offen lassen oder Blocker festhalten"]
    F -->|Ja| H["Ergebnis und Nachweis durch den Menschen festhalten"]
    G --> I["STOP: kein automatischer Folgeschritt"]
    H --> I
```

Die Abschnitte Planen, Ausführen und Abschließen sind die Textalternative. Das Diagramm beschreibt den vorhandenen Ablauf und keine technische Beschränkung, die der Command selbst durchsetzt.

## Planen

Eine kleine Korrektur braucht keine separate Spezifikationsdatei. Ziel, Nicht-Ziel, erlaubte Pfade, Akzeptanz und Prüfung gehören in `.project/work.md`. Bei einem größeren Vorhaben erst die Spezifikation annehmen, dann den Plan mit Risiken und überprüfbaren Schritten separat entscheiden. `/arbeit-plan` liefert einen Vorschlag; der Mensch übernimmt die angenommenen Inhalte in die Arbeitsakte. Nimm jeweils nur einen Schritt in Arbeit.

## Ausführen

`/arbeit-step <ID>` verwendet die lesende Rolle und zeigt Auftrag, Pfade, Nicht-Ziele und Prüfplan. Vergleiche die Vorschau selbst mit Git. Nur wenn ID, Änderungsumfang und Prüfkriterium stimmen, den getrennten Befehl `/arbeit-ausfuehren <ID>` in dieser Sitzung bewusst eingeben. Er wechselt zur Umsetzungsrolle. Werkzeuganfragen danach einzeln und nur für sichtbare, passende Pfade freigeben. Der Befehl erzeugt keine technische Pfadbeschränkung für den einzelnen Schritt. Bei Abweichung ablehnen und mit `/arbeit-status` zur lesenden Rolle zurück.

## Abschließen

Die Umsetzungsrolle hat keine Shell und kann die Arbeitsakte nicht bearbeiten. Der Mensch führt das vereinbarte Kommando aus oder liefert belastbaren Nachweis und dokumentiert Prüfmethode, Ergebnis und ggf. Exitcode in der Akte. Nicht ausgeführt heißt `not_run`, nicht „vermutlich grün“. `/arbeit-review` vergleicht Anforderungen, Änderungen und Nachweise. Die lesende Rolle darf keine Reparatur ausführen. Der Mensch entscheidet über Commit, Push und Integration. Bei Konflikten oder Testfehlern Blocker dokumentieren und **STOP**.

## Wo liegt die Wahrheit?

Git zeigt den tatsächlichen Code-Stand. `.project/context.md` hält nur stabile Regeln und Quellen fest. Im Kernworkflow ist `.project/work.md` die führende Arbeitsakte. Wer die [integrierte SQLite-Aufgabenverwaltung](../examples/task-admin/README.md) nutzt, führt Aufgabenstatus, Nachweise und Abnahme dort; eine erzeugte work.md ist nur eine Ableitung für die Kernbefehle. Ein Chat, eine Aufgabenliste oder eine Zusammenfassung durch Kontextkompression kann Kontext liefern, ist aber keine Freigabe oder dauerhafte Zustandsquelle.
