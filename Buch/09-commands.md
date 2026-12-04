# 9. Commands – die Bedienoberfläche

Ein Custom Command ist ein benannter Prompt aus `.opencode/commands/`, kein Shell-Alias und keine Freigabe. Markdown liefert den Prompt, YAML-Metadaten wählen gegebenenfalls den Agenten. `$ARGUMENTS` setzt den eingegebenen Text ein; er bleibt Eingabe, keine zusätzliche Autorisierung.

| Command | Zweck | Was er nicht tut |
|---|---|---|
| `/repo-inventory [Scope]` | Unbekanntes Repository lesend und anhand von Dateien erfassen. | Keinen Build ausführen oder Arbeitsstand ändern. |
| `/readme-draft [Zielgruppe]` | Technischen README-Vorschlag aus Belegen formulieren. | Keine Dateien ändern oder ungeprüfte Befehle erfinden. |
| `/arbeit-plan` | Ziel, Akzeptanzkriterien und Steps vorschlagen. | Nicht implementieren. |
| `/arbeit-status` | Die Arbeitsakte lesen, Belege und Blocker berichten. | Nicht automatisch fortsetzen. |
| `/arbeit-step T-001` | Step, Scope und Prüfkriterium lesend anzeigen. | Nicht freigeben oder umsetzen. |
| `/arbeit-ausfuehren T-001` | Den zuvor geprüften Step bewusst freigeben und die Rolle wechseln. | Keine Tool-Freigaben vorwegnehmen oder Arbeitsakte/Shell erlauben. |
| `/arbeit-review` | Einen lesenden Review-Subagenten mit Diff und Prüfbelegen beauftragen. | Nicht reparieren, committen oder mergen. |

Benannte Abläufe reduzieren Bedienfehler. Zu viele Commands mit fast derselben Bedeutung verschieben dagegen Komplexität in die Bedienoberfläche. Keine Shell-Substitution für erforderliche Vorbedingungen der Kern-Commands: zuerst lesen, erwartetes Verhalten darlegen, bei Bedarf gezielt ein geprüftes Werkzeug aufrufen. [Native Command-Felder](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/commands.mdx) zeigen unter anderem `agent` und `subagent` (`subtask` ist der alte Alias).

Für eigenständige Lesearbeit gibt es zusätzlich `/analyze` (abgegrenzte Befunde), `/bug-dataflow` (Symptom entlang eines belegten Pfads), `/project-context` (belegter Kontextentwurf), `/git-checkpoint` (bereitgestellte Git-Evidenz) und `/arbeit-abschluss` (Akzeptanz und tatsächlichen Nachweis prüfen). Diese Befehle brauchen keinen neuen Staatstyp und führen weder Shell noch Abschlussmutationen aus. Für das freiwillige Ledger schließt der Mensch über dessen ausdrücklich schreibenden CLI-Schritt ab; der lesende Command dupliziert keinen Status.

**Vertrauensgrenze:** V2.4.4 verarbeitet die expandierte Slash-Eingabe vor dem Agenten. Dazu gehört die Auswertung von Shell-Blöcken, auch wenn ein Command-Schreibschutz später Tool-Aufrufe abweist. In Slash-Zeilen nur selbst geschriebene kurze Angaben einsetzen; fremde Diff-, Log-, Issue- oder JSON-Texte als gewöhnliche Nachricht oder gezielt bereitgestellte Datei behandeln. [Versionsbezogener Quellcode](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/config/plugin/command.ts#L168-L224).

## Ein alter Ablauf, drei getrennte Entscheidungen

| Bisher auf Main | Heutiger Ersatz | Was sich bewusst geändert hat |
|---|---|---|
| `/work-status`, `/work-continue` | `/arbeit-status` in einer frischen Session | Fortsetzen bedeutet zuerst Zustand lesen, nicht den nächsten Step auslösen. |
| `/next-step T-003` | Erst `/arbeit-step T-003`, dann nach passender Vorschau `/arbeit-ausfuehren T-003` | Vorschau und Ausführung sind verschiedene Rollen. Der zweite Aufruf ersetzt weder den menschlichen Blick auf den Scope noch die einzelne native Toolentscheidung. |
| `/complete-step`, `/work-finish` | Mensch pflegt die Arbeitsakte; `/arbeit-abschluss` prüft Akzeptanz und Nachweis lesend | Kein Agent synchronisiert mehrere Kopien; fehlender Nachweis bleibt offen. |
| `/context-compact` | Persistente Übergabe und native Chat-Kompaktierung getrennt verwenden | Chat-Kompression darf keine Akte, Entscheidung oder Freigabe ersetzen. |

Eine leere, falsche oder abweichende ID ist keine Erlaubnis. Das ist eine Arbeitsregel, keine serverseitige Prüfung der früheren Vorschau; siehe [Kapitel 15](15-governance-und-permissions.md). Für den optionalen Ledger-Modus [`/arbeit-ledger`](../Template/examples/task-ledger/README.md) ohne Argumente starten und die kompakte Projektion als normale Folgechatnachricht übergeben. Vollständige Herkunft und Prüfnachweis je Command stehen in der [Alt-Neu-Matrix](../maintainer/audit-06-commands.md).
