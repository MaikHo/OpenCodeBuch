# Permissions, Rollen und Grenzen

OpenCode 2 verwendet eine geordnete Liste `permissions` mit `action`, `resource` und `effect`. Der letzte passende Treffer zählt; Rollenregeln werden nach den gemeinsamen Regeln ausgewertet. Das ältere V1-Mapping `permission` → `bash`/`task` ist nicht das native V2-Format.

| Grenze | Umsetzung und verbleibende Verantwortung |
|---|---|
| Planung und Review | Lesende Rollen erlauben keine Shell oder Projektänderung. Bereits geladene globale Einstellungen und Plugins außerhalb des Templates separat prüfen. |
| Step | `/arbeit-step` bleibt lesend; erst der ausdrückliche menschliche Command `/arbeit-ausfuehren` wechselt zu Edit mit Rückfrage. Shell, Projektregeln und Arbeitsakte sind in dieser Rolle gesperrt. Eine Tool-Freigabe ist keine fachliche Step-Freigabe. |
| Subagent | Die Rolle bringt eigene Regeln mit; zusätzlich können Session-Regeln des Parents geerbt werden. Modellseitiger Start bleibt im Standardtemplate gesperrt. |
| Git, Netzwerk, Paketinstallation | Keine automatische Integration. Patternregeln und Prompts sind keine OS-Sandbox und können nicht zuverlässig die Wirkung jedes gestarteten Programms vorhersagen. Nicht vertrauenswürdige Projekte isoliert und ohne Geheimnisse prüfen. |
| Erweiterungen | Vertraue nur absichtlich aktivierten, geprüften Erweiterungen. Command-Templates mit Shell-Interpolation laufen laut Dokumentation vor dem Agentenprompt; das Template enthält keine solchen Blöcke. |

Für eine Abnahme einen harmlosen Read, eine Schreibanfrage auf eine Wegwerfdatei und einen erwarteten Denial jeweils separat prüfen, inklusive eigener globaler Konfiguration. Verwende keine pauschalen dauerhaften Freigaben nur damit ein kleines Modell weiterkommt. Native [Policies](https://opencode.ai/docs/policies/) sind eine zusätzliche administrative Policy-Ebene, keine Betriebssystem-Isolation.

## Was der Rollenwechsel schützt (und was nicht)

Die lesende Vorschau hat kein Edit- oder Shell-Tool. OpenCode kontrolliert aber nicht, ob die Person vor `/arbeit-ausfuehren` tatsächlich die passende Vorschau gelesen hat. Der Command kann die aktive Rolle umschalten; die gespeicherte Step-ID definiert keine Laufzeit-Allowlist. Bestätige eine Toolanfrage nur einmal und nur für eindeutig sichtbare, passende Pfade. Andernfalls ablehnen und den Patch lesend vorschlagen lassen. Die Vorlage deaktiviert Projekt-Automationen und das eingebaute Plugin `opencode.tools` (u. a. Worktree-Operationen). Shell-Sperren allein würden diese Werkzeuggruppe nicht entfernen. Öffne Git-Worktrees bei Bedarf bewusst selbst. Ein „STOP“ im Chat schaltet die Rolle nicht zurück: ausdrücklich `/arbeit-status` aufrufen oder eine neue Session ohne überschreibende Rollenvorgaben starten.

## Warum der explizite Review-Command trotzdem funktioniert

`/arbeit-review` ist ein **Benutzeraufruf eines nativen Commands**, kein vom Modell gewählter `subagent`-Tool-Call. OpenCode v2.4.4 startet die konfigurierte Rolle bei `subagent: true` über einen separaten Command-Pfad; die Hauptrolle bleibt bestehen. Das Modell der Review-Rolle erhält im Standardtemplate kein Schreib-, Shell- oder Delegationswerkzeug. Es liest ausdrücklich bereitgestellte Artefakte und meldet das Ergebnis zurück. Es gibt keinen Grund, `subagent` oder Shell pauschal zu erlauben.

Im [isolierten Laufzeittest](../../maintainer/audit-11-review.md) wurden der native Backend-Aufruf, echte Tool-Leseantworten und die native Rückmeldung geprüft. Ausgabeversuche für `edit` und `subagent` wurden als nicht verfügbare Tools zurückgewiesen. Das gilt für die getestete Konfiguration **ohne** Session-Overrides oder zusätzliche Plugins. Geerbte Session-Regeln, globale Einstellungen, Fremd-Commands und Plugins ändern die effektive Vertrauensgrenze und sind vor Einsatz erneut zu prüfen. Host-Commands sind selbst ausführbare Konfiguration; einen fremden Command nicht allein aufgrund der Modell-Policy als ungefährlich behandeln.

Primärquellen: [Permissions im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/permissions.mdx), [Commands im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/commands.mdx#shell).

## Slash-Eingabe ist kein Kanal für Fremdtexte

Bei v2.4.4 expandiert der Command-Parser zuerst Vorlagen und Benutzereingabe und untersucht anschließend den zusammengesetzten Text auf Shell-Blöcke. Das geschieht vor dem Agenten und außerhalb seiner Tool-Permissions. Keine fremden Texte, rohe Issues, Logs, Diffs oder JSON-Blöcke an Slash-Befehle anhängen, auch wenn deren Markdown keinen Shell-Block enthält. Nutze selbst geschriebene kurze Parameter wie eine Step-ID; externe oder unbekannte Inhalte als normaler Chattext **nach** dem Aufruf oder als bewusst bereitgestellte Datei einbringen. Die Projektpolicy ist keine Sandbox für den vorgelagerten Parser. Siehe [getaggter Command-Quellcode](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/config/plugin/command.ts#L168-L224) und die [offizielle Warnung](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/commands.mdx#shell).

## Wenn die Vorschau fachlich nicht stimmt

Der Mensch kann optional den [deterministischen Step-Reader](../examples/step-preview/README.md) verwenden: Er zeigt die Originalzeile mit Scope und genauem geplanten Prüfbeleg, bindet sie an den gelesenen SHA-256-Stand und erteilt keine Freigabe. Bei Abweichung gibt es keine fachliche Freigabe; erst den aktuellen Stand erneut prüfen. Der Reader ist kein vorgeschalteter Autorisierungsdienst und verändert weder aktive Rolle noch Tool-Permissions.
