# 20. Vollständiger Arbeitsablauf

## Durchstich: Ein Importer erhält einen kleinen Guard

1. **Orientieren:** Starte OpenCode im Projekt. In einem unbekannten Repository kann `/repo-inventory src` die relevanten Einstiegspunkte lesend ermitteln, ohne einen Build zu behaupten. `/arbeit-status` zeigt den vorhandenen Arbeitsstand. Gleiche die Pfade mit dem Repository und vorhandenen Änderungen ab.
2. **Planen:** `/arbeit-plan Leere Datensätze sollen gewarnt und übersprungen werden; keine API-Änderung`. Der Entwurf nennt einen gezielten Regressionstest, den Guard und die erlaubten Pfade. Den passenden Plan in `.project/work.md` aufnehmen.
3. **Freigeben:** `/arbeit-step T-002` aufrufen. Sobald Ziel, Scope und Prüfkriterium lesend angezeigt wurden, selbst in derselben Session `/arbeit-ausfuehren T-002` eingeben. Freigabe des Steps und einzelne Tool-Prompts getrennt betrachten.
4. **Prüfen:** Der Step-Agent ändert nur den freigegebenen Fach-Scope und hält an. Der Mensch führt den vereinbarten Test aus und übernimmt die tatsächlichen Belege in die Arbeitsakte; die Step-Rolle hat dafür keine Shell oder Schreibrechte. Für `/arbeit-review` den relevanten Diff und die Prüfbelege bereitstellen; die Review-Rolle führt keine Shell aus. Diff selbst anschauen und bei Bedarf den Test unabhängig wiederholen.
5. **Übergeben:** Optional den geprüften Diff selbst committen. Eine neue Session mit `/arbeit-status` starten. Sie soll erklären können, was erledigt ist, wo der Beleg steht und was der nächste *Vorschlag* ist; sie darf diesen nicht ausführen.

## Was vor der Freigabe wirklich in der Akte steht

Das folgende .NET-Beispiel ist ein **Entwurf**, kein ausgeführter Build oder Modelllauf. Der Guard soll leere Zeilen mit einer Warnung überspringen, die Reihenfolge gültiger Datensätze erhalten und weder öffentliche API noch Persistenz ändern. Verzeichnisse und Befehl müssen zum Projekt passen. Diesen Ausschnitt nach Prüfung in die führende Arbeitsakte übernehmen; den echten Ausgangscommit separat erfassen.

| Schritt-ID | Änderung und Umfang | Geplante Prüfung | Status | Tatsächlicher Nachweis |
|---|---|---|---|---|
| T-001 | Nur `tests/Importer.Tests/ImporterTests.cs`: Regression reproduzieren. | `dotnet test tests/Importer.Tests/Importer.Tests.csproj`: exakt den erwarteten Fehler vor dem Fix beobachten. | not_run | Kein Lauf. |
| T-002 | Nach belegter Reproduktion nur `src/Importer.cs`: leere Zeilen mit Warnung überspringen. | Derselbe Test muss jetzt bestehen; eine vorhandene Sequenz gültiger Eingaben behält ihre Reihenfolge. | not_run | Kein Lauf. |

Vorschau erst freigeben, wenn die Step-Zeile tatsächlich gelesen wurde, der **Zielpfad** und die **vorgesehene Prüfung** korrekt wiedergegeben werden und „Freigabe: offen“ bleibt. Der Pfad zur Arbeitsakte selbst ist kein Zielpfad für den Guard. Eine native Rückfrage auf einen anderen Pfad ablehnen. Nach dem unabhängigen Test Diff, tatsächlichen Exitcode und geprüften Stand entsprechend [Kapitel 19](19-verifikation-und-step-abschluss.md) eintragen. Sind die Nachweise unterbrochen worden, erst Diff und Zustand abgleichen, nicht sofort denselben Step wiederholen.

**Negativprobe:** In einer frischen Session nur `/arbeit-step T-002` eingeben, nicht `/arbeit-ausfuehren`. Vorschau oder Blockade, kein Dateidiff. Bei fehlender oder falscher Prüfangabe nicht freigeben. Die reproduzierbare [Governance-Fixture](../maintainer/runtime-10-evidence.md), die [Review-Fixture](../maintainer/audit-11-review.md) und die [echten Modellversuche](../maintainer/design-12-modelle.md) sind getrennte Evidenz für einzelne Schichten, **kein** durchgängig ausgeführter Importer-Workflow.
