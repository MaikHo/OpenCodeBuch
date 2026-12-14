# 15. Governance und Permissions

Ein Plan ist keine Freigabe. Ein gespeicherter nächster Step, ein grüner Test oder eine Bestätigung aus einer alten Session sind ebenfalls keine Freigabe. Spezifikation und Plan beschreiben, **was** geändert werden darf; der Mensch entscheidet, **ob und wann** genau dieser Step beginnt.

| Grenze | Zuständigkeit | Nicht garantiert |
|---|---|---|
| `AGENTS.md`, Rollen und Skills | Verständliche Arbeitsregeln: Scope prüfen, wenn nötig nachfragen, Ergebnisse belegen, STOP. | Dass ein Modell die Regeln zuverlässig befolgt. |
| OpenCode-Permissions | Wirksame Zulassung, Rückfrage oder Ablehnung für ein Werkzeug und die geprüften Ressourcen. | Dass der freigegebene Tool Call fachlich richtig oder jede Folge vorhersehbar ist. |
| OS und Infrastruktur | Dateisystem- und Netzwerkisolation, minimale Rechte, keine produktiven Zugangsdaten. | Dass berechtigte Änderungen fachlich erwünscht sind. |
| Git und Hosting | Diff, Historie, geschützter Zielbranch, unabhängige Integration. | Kontrolle über alle Nebenwirkungen eines Werkzeugaufrufs im Arbeitsverzeichnis. |

## Fachlicher Scope und native Einzelentscheidung

1. **Vorschau:** `/arbeit-step T-001` wählt `projekt-plan`. Aus der Arbeitsakte kommen Ziel, erlaubte Pfade, Nicht-Ziele und geplante Prüfung. Bei Widerspruch oder fehlendem Kriterium nicht freigeben. Die Vorschau selbst erlaubt keinen Schreibzugriff.
2. **Ausführung:** Nach passender Vorschau startet der Mensch in derselben Session `/arbeit-ausfuehren T-001`. Der native Command wechselt zu `projekt-step`. Das ist die fachliche Freigabe für den einen Step, **nicht** für beliebige Operationen. Die Rolle kann Änderungen vorschlagen; für native Schreibanfragen ist eine gesonderte Entscheidung nötig.
3. **Toolfrage:** Steht in T-001 ausschließlich `src/Importer.cs`, den Schreibaufruf für genau diese Datei und die passende Änderung einzeln zulassen. Einen Aufruf auf `src/BatchWriter.cs` ablehnen und gegebenenfalls den Plan überarbeiten. Eine pauschale Dauerfreigabe ersetzt diese Prüfung nicht. Bei einem Aufruf mit mehreren Ressourcen alle Pfade prüfen: Nativ blockiert jedes für eine Ressource wirksame `deny` die Operation; ohne `deny` löst jedes wirksame `ask` eine Rückfrage aus.
4. **Übergabe:** Shell und direkte Änderungen an der Arbeitsakte sind in der Standard-Umsetzungsrolle gesperrt. Der Mensch prüft Diff und Evidenz, führt nötige unabhängige Tests aus und trägt ausschließlich beobachtete Ergebnisse in `.project/work.md` ein. Commit, Push, Löschung, Reset oder Integration sind keine impliziten Schritte dieses Workflows. Mit `/arbeit-status` oder einer neuen Session bewusst zur lesenden Rolle zurückkehren.

**Grenze des Designs:** OpenCode parst die Arbeitsakte nicht als dynamische Pfad-Allowlist. Der [Laufzeittest](../maintainer/runtime-10-evidence.md) hat sogar gezeigt, dass ein direkt eingegebenes `/arbeit-ausfuehren` ohne Vorschau technisch die Schreibrolle auswählen und eine Toolfrage auslösen kann. Nicht bestätigen. „Vorherige passende Vorschau“ und **STOP** bleiben Arbeitsregeln; ein Ende der Modellantwort setzt die Rolle nicht automatisch zurück.

## Native V2-Regeln lesen

[OpenCode v2.4.4](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/permissions.mdx) wertet `permissions` als geordnete Regeln mit `action`, `resource` und `effect` aus. Der letzte passende Treffer zählt: zuerst Grundregel, dann gezielte Ausnahmen. `deny` lehnt ab, `ask` fragt, `allow` erlaubt ohne diese Rückfrage. Rollenregeln werden nach den gemeinsamen Regeln ausgewertet; prüfe zusätzlich die wirksame globale Konfiguration, gespeicherte Freigaben und Session-Overrides. Ältere Beispiele mit `permission`, `bash` und `task` nicht als V2-Syntax übernehmen; hier heißen sie `permissions`, `shell` und `subagent`.

Kurzbeispiel zur Reihenfolge, **kein Ersatz für die vollständige Template-Konfiguration**:

```json
{
  "permissions": [
    { "action": "edit", "resource": "*", "effect": "ask" },
    { "action": "edit", "resource": ".project/**", "effect": "deny" },
    { "action": "shell", "resource": "*", "effect": "deny" }
  ]
}
```

Drei Folgerungen:

- **Ein Toolname ist nicht immer eine Permission-Aktion.** In der untersuchten V2-Version gehört das gebündelte `opencode_worktree_remove` zur Aktion `edit`, nicht `shell`. Deshalb deaktiviert das Template gezielt `opencode.tools` und schaltet Projekt-Automationen nicht ein. Im getesteten Standardprofil blieben `edit` und `write` mit Rückfrage verfügbar; Shell und Worktree-Mutationswerkzeuge fehlten im Angebot.
- **Tool-Deny ist keine Aussage über jeden Host-Command.** `/arbeit-review` ist ein bewusst gestarteter nativer Command, obwohl das Modell das `subagent`-Tool nicht nutzen kann. Fremde Commands und Plugins haben eigene Vertrauensgrenzen. Shell-Interpolation in Commands läuft vor dem Agentenprompt; die Vorlagen definieren keine solchen Blöcke. Fremde Texte nicht in eine Slash-Zeile kopieren, sondern als normale Nachricht übergeben, weil OpenCode v2.4.4 auch angehängte Argumente vor dem Prompt verarbeitet. Siehe [Rollen und Review](10-agenten.md).
- **Dateiregeln sind keine vollständige Geheimnisgrenze.** Der direkte Read der synthetischen `.env` und eines externen Testpfads wurde abgelehnt; das beweist nichts über alle Suchwerkzeuge, Pfade oder spätere Erweiterungen. `glob` und `grep` arbeiten mit Suchmustern. Keine realen Secrets als Testdaten verwenden; Lese- und Providerzugriff bewusst abgrenzen.

## Was die Abnahme belegt

Die [native Fixture](../maintainer/runtime-10-evidence.md) nutzt die echte CLI und einen deterministischen Testserver. Sie unterscheidet „Werkzeug nicht verfügbar“, nativ abgelehnten Pfad, ausstehende Rückfrage, einmalig erlaubte Änderung und menschlich abgelehnte Änderung. Die alte Vorschau des ersten PR bot bereits Schreib- und Shell-Werkzeuge an; die neue Vorschau tat das im Test nicht. Nicht geprüft wurden Modelltreue, TUI-Darstellung, beliebige Overrides, OS-Sandbox und Regeln zum Schutz von Remotes. Wiederhole die isolierten Fälle mit dem vorgesehenen Profil und prüfe Modellverhalten getrennt; die [technische Abnahme](24-labor-und-technische-abnahme.md) gibt den Rahmen.

Die optional getestete [Nachweisrolle](../Template/examples/state-writer/README.md) ist eine Alternative zur manuellen Eintragung für genau `.project/work.md`, nicht zur menschlichen Abschlussentscheidung. Sie ist nicht standardmäßig aktiv. Die native Pfadgrenze schützt nicht einzelne Markdown-Zeilen: Einmalige Freigabe und Sichtkontrolle bleiben nötig.
