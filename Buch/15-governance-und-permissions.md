# 15. Governance und Permissions

Freigaben haben zwei Ebenen: **Der Mensch genehmigt den Scope**; **die Laufzeit entscheidet pro Werkzeug und Ressource**. Ein Tool-Prompt zum Schreiben in eine Datei bestätigt keinen Architekturwechsel. „Zeige Status“ ist keine Freigabe für Commit, Push oder einen weiteren Step.

## Native V2-Regeln

Die [V2-Permissions](https://opencode.ai/docs/permissions/) sind ein geordnetes Array von `{action, resource, effect}`-Regeln. Letzter Treffer gewinnt; genaue Ausnahmen hinter breite Regeln setzen. V1-Beispiele mit `permission`, `bash` und `task` nicht als V2-Referenz abschreiben. In V2 sind die passenden Namen `permissions`, `shell` und `subagent`. Für einen Eingriff in mehrere Ressourcen kann eine Ablehnung den ganzen Eingriff verhindern. Glob- und Grep-Ressourcen sind Suchmuster, keine sicheren Pfad-Schranken.

Beispiel für ein isoliertes Review-Profil (Ausschnitt, **kein** vollständiger Sicherheitsstandard):

```json
{
  "permissions": [
    { "action": "edit", "resource": "*", "effect": "deny" },
    { "action": "shell", "resource": "*", "effect": "deny" },
    { "action": "subagent", "resource": "*", "effect": "deny" }
  ]
}
```

OpenCode-Rechte sind keine Betriebssystem-Sandbox. Shell-Muster sind kein Ersatz für Isolation: Prozesse, Tests, Abhängigkeiten, Plugins, Server und fremde Regeln erweitern die Vertrauensgrenze. Für sensible Arbeit separate Arbeitskopie, minimale OS-Rechte, keine produktiven Zugangsdaten und kontrollierten Netzwerkzugang verwenden. Maschinenweit verbindliche Grenzen gehören zusätzlich in [verwaltete Richtlinien](https://opencode.ai/docs/policies/) beziehungsweise das Betriebssystem.

## Abnahme vor dem Einsatz

In einem Wegwerfprojekt prüfen: Lesen im Plan-Profil funktioniert; ein Schreibversuch in eine Dummy-Datei ändert nichts; der Step-Workflow startet nicht ohne fachliche Freigabe; ein freigegebener Schreibversuch wird gemäß der effektiven Tool-Policy behandelt; nach einem Step wird gestoppt. Cloud- und Headless-Läufe mit anderer Laufzeit nicht aus einem interaktiven Smoke Test ableiten.
