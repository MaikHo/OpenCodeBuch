# 19. Verifikation und Step-Abschluss

„Code geschrieben“ ist kein Abschlusskriterium. **Prüfkriterium** ist die vorab vereinbarte Beobachtung; **Evidenz** ist das tatsächlich beobachtete Ergebnis mit Bezug zum geprüften Stand. Ein grüner Build kann zeigen, dass der Compiler den Code annimmt. Er zeigt nicht, dass die Anforderung erfüllt ist, heute alle Plattformen funktionieren oder ein konkretes Tool korrekt geschützt ist.

## Welchen Stand habe ich geprüft?

Der Diff ist Teil des Nachweises, nicht nur Beilage zum Test. Erfasse:

1. **Scope:** Step-ID, Ziel, akzeptierte Nicht-Ziele, erlaubte Pfade und das betroffene Akzeptanzkriterium.
2. **Basis und Probe:** Ausgangscommit, geprüfter Commit oder konkret zugeordneter Arbeitsdiff, Umgebung, exakter Befehl oder manuelle Methode. Beispiel für die Herkunft: `git rev-parse HEAD` liefert die Basis des **aktuellen** Worktrees, nicht automatisch den Commit, auf dem eine ältere Prüfung lief. Prüfe `git status --short` und unterscheide Arbeitskopie, Index und neu hinzugekommene Dateien. `git diff --no-ext-diff -- <pfad>` zeigt unstaged Änderungen; `git diff --cached --no-ext-diff -- <pfad>` zeigt staged Änderungen. Untracked Dateien separat betrachten. Die Vorschau und Review-Rolle führen keine Shell aus; der Mensch erzeugt die benötigte Evidenz.
3. **Ergebnis:** Exitcode und entscheidende Ausgabe, bei einem manuellen Check konkrete Beobachtung und prüfende Instanz. Ein kurz gehaltener Beleg soll auffindbar sein. Ein nachträglicher Text ohne Bezug zum Diff ersetzt keinen aufgezeichneten Lauf.
4. **Grenzen:** Übersprungene Fälle, fehlende Plattformen, blockierte Abhängigkeiten und verbleibende Risiken. Wenn sich der geprüfte Diff ändert, alte Evidenz nicht ungeprüft dem neuen Stand zurechnen.

**Zulässig für einen Review:** Ein vom Menschen bereitgestellter, bereinigter Diff und ein überprüfbarer Testausschnitt nennen, was sie belegen und wozu sie nichts sagen. Auszüge müssen relevante hunks und genügend Kontext enthalten; nicht aus Gründen der Kürze gerade die fehlgeschlagenen Fälle entfernen. Ein Reviewer, der keinen Zugriff auf die ausgeführte Prüfung hat, kennzeichnet den Befund als *bereitgestellt*, nicht als selbst ausgeführt. Secrets und private Daten vor Übergabe entfernen; mit Cloud-Providern nicht unbesehen sensible Inhalte übertragen. Siehe [Rollen und bereitgestellte Evidenz](10-agenten.md).

## Vier mögliche Ergebnisse

Die folgenden Angaben sind **synthetische Beispiele**, keine Behauptungen über ausgeführte Tests dieses Repositories.

| Fall | Beleg | Status beziehungsweise Entscheidung |
|---|---|---|
| Vorgesehener Build und maßgeblicher Verhaltenstest laufen durch | `T-002`, Ausgangscommit und geprüften Diff benannt; `dotnet build` Exit 0; `dotnet test tests/Importer.Tests/Importer.Tests.csproj` Exit 0, 14 Tests bestanden; dokumentierter Linux-/SDK-Stand | `verified` nur für erfüllte Kriterien. Kein Windows-UI- oder Datenbanktest daraus ableiten. |
| Maßgeblicher Test schlägt fehl | Derselbe Test liefert Exit 1; erwartete Warnung fehlt, Fehlerausgabe beigefügt. | `failed`. Entgegen der Erwartung fehlgeschlagenen Test nicht als Erfolg verbuchen. |
| Prüfung fehlt | Test wurde ausgelassen oder nötiges manuelles Review der generierten Konfiguration steht aus. Die Tool- oder Plattformgrenze ist benannt. | `not_run`, wenn nicht ausgeführt; `blocked`, wenn eine konkrete Voraussetzung die Ausführung verhindert. Keine Evidenz für einen Pass. |
| Mensch prüft einen Ausschnitt | Reviewer prüft eine konkret benannte Konfigurationsdatei gegen referenzierte Sollwerte und notiert Ergebnis, Name oder verantwortliche Rolle und Revision. | Manueller Beleg nur für diese Beobachtung; kein Ersatz für ungeprüfte Runtime-Kriterien. |

Ein Regressionstest darf vor dem Fix absichtlich rot sein. Das ist mit dem erwarteten konkreten Fehler ein Nachweis der **Reproduktion vor dem Fix**, nicht der erfolgreichen Änderung. Nach dem Fix denselben Regressionstest erneut ausführen. Bestehen einige Kriterien und andere fehlen, notiere die Teilbefunde einzeln; einen verbleibenden Blocker nicht durch globales `verified` verstecken. Nur der Mensch entscheidet eine bewusst eingeschränkte Abnahme und notiert deren Grenzen ausdrücklich.

## Prüfen, übergeben, stoppen

Der Umsetzungsagent liefert Diff-Hinweise und einen Evidenzentwurf; die Standardrolle darf die Arbeitsakte nicht direkt editieren. Der Mensch vergleicht den tatsächlichen Diff mit Scope und Prüfkriterien, übernimmt die bestätigte Evidenz in `.project/work.md` und entscheidet über Commit, Push oder weitere Arbeit. Die [optionale Nachweisrolle](../Template/examples/state-writer/README.md) kann bei genau dieser Markdown-Akte einen einzelnen Eintrag mit separater nativer Edit-Freigabe anfragen, aber weder den Abschluss entscheiden noch eine Ledger-Akte mitpflegen. Damit bleiben ursprünglicher Plan und Abschlussbeleg unterscheidbar, ohne denselben Status gleichzeitig in Plan, Checkpoint, Resume und Changelog zu kopieren. Ein späterer Changelog-Eintrag kann auf die abgeschlossene Änderung verweisen; er ist kein Ersatz für einen Testnachweis.

Wenn stattdessen die [optionale SQLite-Aufgabenverwaltung](../Template/examples/task-admin/README.md) maßgeblich ist, verwende für den vorhandenen Beleg `projekt-nachweispflege`. Die Rolle liest den Task einschließlich Revision und speichert die Meldung in genau diesem Stand oder scheitert am Revisionskonflikt. Sie führt keine Tests aus und übernimmt keine Ausgaben aus anderen Sitzungen. Melde tatsächliches Ergebnis und Fundstelle, prüfe beides gegen den Diff und nimm den Task getrennt über `human accept` ab. SQLite-Nachweis und Markdown-Akte nicht parallel pflegen.

**STOP** nach diesem Step. Eine neue Session kontrolliert die maßgebliche Akte und den Git-Stand; ein fertig markierter Step oder eine positive Review-Meldung startet nichts. [Kapitel 15](15-governance-und-permissions.md) unterscheidet den menschlichen Abschluss von nativen Toolrechten. Das [Abnahmeprotokoll](../maintainer/runtime-10-evidence.md) ist ein reales Beispiel für diese Nachweisdisziplin: Es belegt konkrete API- und Toolwirkungen der Fixture, nicht Modellqualität oder eine OS-Sandbox.
