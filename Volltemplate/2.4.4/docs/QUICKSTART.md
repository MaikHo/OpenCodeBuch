# Schnelleinstieg

## 1. Version prüfen

`opencode --version` muss für diese Anleitung OpenCode 2 anzeigen; Zielstand ist **v2.4.4**. Die offizielle [Installation](https://opencode.ai/docs/) beschreibt die verfügbaren Plattformen. Wer bewusst npm nutzt, kann `npm install -g @opencode/cli@2.4.4` verwenden. Das V1-Paket heißt anders. V1 und V2 verwenden gemeinsame Konfigurationsorte; vor der Migration den bisherigen Zustand sichern.

## 2. In einem Testrepository übernehmen

Zuerst in einem eigenen, kleinen Git-Testprojekt ohne Zugangsdaten ausprobieren. Entpacke das Volltemplate-ZIP und öffne den Ordner mit `opencode.json` als Projektwurzel. `AGENTS.md`, `.opencode/` und `.project/` liegen schon dort; versteckte Ordner beim späteren Übernehmen nicht auslassen. In einem vorhandenen Projekt nicht blind kopieren: Regeln, gleichnamige Agenten, bestehende Berechtigungen und `.gitignore` bewusst zusammenführen. `config/`, `examples/`, `docs/` und `scripts/` sind optional.

Das Volltemplate enthält die SQLite-Komponenten bereits. Wenn du sie nutzen willst, muss das Python-Kommando `python3 --version` im selben Startkontext wie OpenCode funktionieren. Für den reinen Markdown-Ablauf ist keine SQLite-Aufnahme nötig. Prüfe vom Zielprojekt aus:

```sh
opencode debug config
opencode debug agents
```

Die Ausgabe kann lokale Einstellungen enthalten; nicht ungeprüft öffentlich teilen. Kontrolliere Standardrolle, geladene Agenten und zusätzliche globale Integrationen. Bei unbekannten Plugins oder Berechtigungen zuerst die Herkunft klären. Starte dann `opencode` im Projektordner und wähle unter `/models` ein [passendes Modell](../config/README.md).

## 3. Erste Aufgabe im Markdown-Kern

Für Aufgaben mit SQLite stattdessen der [SQLite-Anleitung](../examples/task-admin/README.md) folgen. Nicht denselben Auftrag in zwei Akten beginnen.

Lege im Wegwerfprojekt eine nachvollziehbare Ausgangsrevision an. Nur in einer Wegwerfkopie, beispielsweise in der entpackten Projektwurzel:

```sh
git init
printf '# Testprojet\n' > README.md
git add README.md AGENTS.md opencode.json .opencode .project
git -c user.name='OpenCode-Test' -c user.email='test@example.invalid' commit -m 'Synthetische Ausgangsrevision'
```

Der Befehl für `README.md` ist nur für das neu angelegte Testprojekt gedacht. Vor dem Versuch dürfen keine Zugangsdaten oder unbeabsichtigten Dateien im Commit stehen.

- `/arbeit-plan Ersetze in README.md Testprojet durch Testprojekt; keine weiteren Dateien ändern.`
- Änderungsumfang, Akzeptanzkriterium und Verifikation prüfen. Den akzeptierten Plan mit Schritt-ID T-001 selbst in `.project/work.md` übernehmen. Die geplante Prüfung ist der exakte Vergleich der Überschrift: `# Testprojekt`.
- `/arbeit-step T-001` eingeben, den angezeigten Änderungsumfang lesen. Nennt die Antwort etwa die Arbeitsakte statt der README als Ziel oder behauptet sie schon eine Freigabe, nicht fortfahren. Für einen belegten Scope ggf. den [optionalen Step-Reader](../examples/step-preview/README.md) verwenden. Falls die Vorschau stimmt, selbst `/arbeit-ausfuehren T-001` eingeben und passende Schreibfreigaben einzeln erteilen. Alles Unerwartete ablehnen; nie auf „immer erlauben“ vertrauen.
- `git diff -- README.md .project/work.md` selbst ansehen. Die Umsetzungsrolle schreibt nicht in die Arbeitsakte und startet keine Shell. Führe die geplante Prüfung selbst aus, übertrage tatsächliche Prüfnachweise in die Akte und wechsle nach STOP mit `/arbeit-status` zurück zur lesenden Rolle.
- Eine neue Sitzung ohne den alten Chat starten und mit `/arbeit-status` feststellen, ob der Stand nachvollziehbar ist. Kein nächster Schritt ohne neue Freigabe.

Für kleine lokale Modelle: nur einen Schritt und wenige Dateien, Vergleich der Dateiänderungen, kurze Eingaben. Wenn Werkzeugaufrufe unzuverlässig sind, Vorschlag textuell erstellen lassen und selbst anwenden; keine Berechtigungen lockern, um fehlende Modellfähigkeiten zu verdecken.

**Eingabegrenze:** Slash-Parameter nur selbst formulieren. Protokolle, Tickettexte, JSON und Diffs nicht in die Slash-Zeile kopieren, sondern nach dem Aufruf als normale Nachricht oder als bereinigtes Artefakt übergeben. [Warum das außerhalb der Agentenberechtigungen liegt](PermissionTools.md#slash-eingabe-ist-kein-kanal-für-fremdtexte).
