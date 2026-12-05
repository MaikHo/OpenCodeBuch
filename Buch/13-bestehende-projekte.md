# 13. Bestehende Projekte analysieren

Plane gegen das Repository, **wie es ist**. Nenne zuerst belegte Einstiegspunkte, Module, Buildsystem und Abhängigkeiten. Suche nach genau einem Ablauf der betroffenen Funktion: etwa UI-Handler → Anwendungsschicht → Persistenz. Erhebe Konventionen aus wenigen repräsentativen Dateien, nicht aus einer Wunscharchitektur.

## Ein brauchbarer Analysebefund

| Frage | Beispiel |
|---|---|
| Wo liegt die Wahrheit? | Build-Datei und tatsächlich eingebundener Projektpfad. |
| Wie eng ist die Annahme? | „Windows-Ziel“, nicht „Build funktioniert auf Linux“. |
| Wo endet der Scope? | Keine Migration von UI, Laufzeitversion oder Buildsystem als Nebenwirkung. |
| Was kann ich tatsächlich prüfen? | Reproduzierbaren Test für die betroffene Schicht nennen; fehlendes Betriebssystem gesondert markieren. |

Für unbekannte Gründe `unknown` schreiben und die Beobachtung belegen. Ändert sich eine Architekturentscheidung, separat die Optionen, den Nachteil der getroffenen Wahl und eine überprüfbare Ausstiegsmöglichkeit notieren.

## Zwei Leserouten statt Vollscan

`/repo-inventory` nimmt ein unbekanntes Repo auf: Einstiegspunkte, tatsächliche Build-/Dependency-Dateien, Verantwortungsgrenzen, überprüfbare Tests und belegte offene Fragen. Architekturdiagramme gelten als Annahmen, bis die betroffene Stelle abgeglichen ist. Im kleinen Repo kann ein kompakter Überblick genügen; im größeren Repo bewusst eine Domäne wählen und nur die zugehörigen Querverweise lesen.

`/bug-dataflow` startet dagegen beim konkreten Symptom. Verfolge für eine Eingabe den ersten beobachteten Übergang bis zu einer Ausgabe oder Seiteneffektgrenze. Beispiel: Ein CSV-Import verliert einen Datensatz zwischen Parser und Filter. Erst feststellen, ob der Parser ihn emittiert, dann Scope der Filterbedingung prüfen. Den ersten belegten Bruch benennen; ein fehlendes Laufzeitsignal bleibt Hypothese. Eine vorgeschlagene Reproduktion ist kein ausgeführter Test.

## Beobachtung, Schlussfolgerung und Plattform trennen

`/project-context` liefert zu einem eingegrenzten Thema einen **lesenden** Entwurf für langlebiges Projektwissen. Markiere je Aussage `observed` (im Code oder Build belegt), `decided` (dokumentierte Entscheidung), `unknown` (fehlende Begründung) oder `conflict` (Quellen widersprechen sich). Beispiel: Ein ADR nennt einen Cache, der beobachtete Pfad liest direkt aus dem Speicher. Beide Stellen und die Revision notieren; weder die alte Absicht noch der aktuell benutzte Pfad lassen sich aus einem Diagramm allein herleiten. Den Kontextentwurf übernimmt der Mensch bei Bedarf, kein Command schreibt ihn automatisch.

Bei einem unter Linux gelesenen Windows-Projekt belegt ein Framework-Eintrag wie `net8.0-windows` ein Ziel und nicht automatisch die Laufbarkeit dort. Formuliere den konkreten Stand: „Einstieg und Aufrufpfad statisch belegt; Build und UI-Lauf für das Windows-Ziel hier nicht ausgeführt.“ Ob ein Cross-Build möglich ist, hängt von Framework, SDK und Build-Konfiguration ab. Quelltext lesen, gegebenenfalls bauen und tatsächliches Laufzeitverhalten auf der Zielplattform belegen sind drei unabhängige Aussagen.
