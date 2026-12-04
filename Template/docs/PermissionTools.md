# Permissions, Rollen und Grenzen

OpenCode 2 verwendet eine geordnete Liste `permissions` mit `action`, `resource` und `effect`. Der letzte passende Treffer zählt; Rollenregeln werden nach den gemeinsamen Regeln ausgewertet. Das ältere V1-Mapping `permission` → `bash`/`task` ist nicht das native V2-Format.

| Grenze | Umsetzung und verbleibende Verantwortung |
|---|---|
| Planung und Review | Lesende Rollen erlauben keine Shell oder Projektänderung. Bereits geladene globale Einstellungen und Plugins außerhalb des Templates separat prüfen. |
| Step | Bewusst aufgerufene Rolle; Edit und Shell nach effektiver Permission. Eine Freigabe für einen Tool Call ist keine fachliche Step-Freigabe. |
| Subagent | Hat seine eigenen Rechte; die Startregel des Elternagenten entscheidet nicht über seine Toolrechte. Kein automatischer Start im Standardablauf. |
| Git, Netzwerk, Paketinstallation | Keine automatische Integration. Patternregeln und Prompts sind keine OS-Sandbox und können nicht zuverlässig die Wirkung jedes gestarteten Programms vorhersagen. Nicht vertrauenswürdige Projekte isoliert und ohne Geheimnisse prüfen. |
| Erweiterungen | Vertraue nur absichtlich aktivierten, geprüften Erweiterungen. Command-Templates mit Shell-Interpolation laufen laut Dokumentation vor dem Agentenprompt; das Template enthält keine solchen Blöcke. |

Für eine Abnahme einen harmlosen Read, eine Schreibanfrage auf eine Wegwerfdatei und einen erwarteten Denial jeweils separat prüfen, inklusive eigener globaler Konfiguration. Verwende keine pauschalen dauerhaften Freigaben nur damit ein kleines Modell weiterkommt. Native [Policies](https://opencode.ai/docs/policies/) sind eine zusätzliche administrative Policy-Ebene, keine Betriebssystem-Isolation.

Primärquellen: [Permissions im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/permissions.mdx), [Commands im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/commands.mdx#shell).
