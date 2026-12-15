# Berechtigungen, Rollen und Grenzen

OpenCode 2 verwendet eine geordnete Liste `permissions` mit `action`, `resource` und `effect`. Der letzte passende Treffer zählt; Rollenregeln werden nach den gemeinsamen Regeln ausgewertet. Das ältere V1-Mapping `permission` → `bash`/`task` ist nicht das native V2-Format.

| Grenze | Umsetzung und verbleibende Verantwortung |
|---|---|
| Planung und Prüfung | Lesende Rollen erlauben keine Shell oder Projektänderung. Bereits geladene globale Einstellungen und Plugins außerhalb des Templates separat prüfen. |
| Änderungsschritt | `/arbeit-step` bleibt lesend; erst der ausdrücklich vom Menschen eingegebene Befehl `/arbeit-ausfuehren` wechselt zur Umsetzungsrolle mit Rückfrage vor Dateibearbeitung. Shell, Projektregeln und Arbeitsakte sind in dieser Rolle gesperrt. Die Freigabe eines Werkzeugs ist keine fachliche Freigabe des Schritts. |
| Unteragent | Die Rolle bringt eigene Regeln mit; zusätzlich können Sitzungsregeln der aufrufenden Rolle geerbt werden. Modellseitiger Start bleibt im Standardtemplate gesperrt. |
| Git, Netzwerk, Paketinstallation | Keine automatische Integration. Musterregeln und Anweisungen sind keine Betriebssystem-Sandbox und können nicht zuverlässig die Wirkung jedes gestarteten Programms vorhersagen. Nicht vertrauenswürdige Projekte isoliert und ohne Geheimnisse prüfen. |
| Erweiterungen | Das SQLite-Projekt-Plugin liegt bereits im Discovery-Pfad und führt lokalen Code aus. Das ist getrennt von den deaktivierten eingebauten Werkzeugen `opencode.tools`. Andere Erweiterungen und wirksame Rechte prüfen. Befehlsvorlagen können Eingaben vor dem Agenten auswerten; die ausgelieferten Kernbefehle enthalten keine Shell-Blöcke. |

Für eine Abnahme einen harmlosen Lesezugriff, eine Schreibanfrage auf eine Wegwerfdatei und eine erwartete Ablehnung jeweils separat prüfen, inklusive eigener globaler Konfiguration. Verwende keine pauschalen dauerhaften Freigaben nur damit ein kleines Modell weiterkommt. Native [Policies](https://opencode.ai/docs/policies/) sind eine zusätzliche Ebene für administrative Richtlinien, keine Betriebssystem-Isolation.

## Was der Rollenwechsel schützt (und was nicht)

Die lesende Vorschau hat kein Bearbeitungs- oder Shell-Werkzeug. OpenCode kontrolliert aber nicht, ob die Person vor `/arbeit-ausfuehren` tatsächlich die passende Vorschau gelesen hat. Der Befehl kann die aktive Rolle umschalten; die gespeicherte Schritt-ID schränkt zur Laufzeit nicht selbst die erlaubten Pfade ein. Bestätige eine Werkzeuganfrage nur einmal und nur für eindeutig sichtbare, passende Pfade. Andernfalls ablehnen und den Patch lesend vorschlagen lassen. Die Vorlage deaktiviert Projekt-Automationen und das eingebaute Plugin `opencode.tools` (u. a. Worktree-Operationen). Shell-Sperren allein würden diese Werkzeuggruppe nicht entfernen. Öffne Git-Worktrees bei Bedarf bewusst selbst. Ein „STOP“ im Chat schaltet die Rolle nicht zurück: ausdrücklich `/arbeit-status` aufrufen oder eine neue Sitzung ohne überschreibende Rollenvorgaben starten.

## Warum der ausdrückliche Prüfbefehl trotzdem funktioniert

`/arbeit-review` ist ein **Benutzeraufruf eines nativen Befehls**, kein vom Modell ausgelöster Aufruf des Werkzeugs `subagent`. OpenCode v2.4.4 startet die konfigurierte Rolle bei `subagent: true` über einen separaten Befehlspfad; die Hauptrolle bleibt bestehen. Das Modell der Prüfrolle erhält im Standardtemplate kein Schreib-, Shell- oder Delegationswerkzeug. Es liest ausdrücklich bereitgestellte Artefakte und meldet das Ergebnis zurück. Es gibt keinen Grund, `subagent` oder Shell pauschal zu erlauben.

Im [isolierten Laufzeittest](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/maintainer/audit-11-review.md) wurden der native Backend-Aufruf, tatsächliche Ergebnisse der Lesewerkzeuge und die native Rückmeldung geprüft. Ausgabeversuche für `edit` und `subagent` wurden als nicht verfügbare Werkzeuge zurückgewiesen. Das gilt für die getestete Konfiguration **ohne** abweichende Sitzungsvorgaben oder zusätzliche Plugins. Geerbte Sitzungsregeln, globale Einstellungen, fremde Befehle und Plugins ändern die effektive Vertrauensgrenze und sind vor Einsatz erneut zu prüfen. Befehle auf dem Host sind selbst ausführbare Konfiguration. Die Modellberechtigungen reichen nicht aus, um einen fremden Befehl als ungefährlich einzustufen.

Primärquellen: [Berechtigungen im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/permissions.mdx), [Befehle im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/commands.mdx#shell).

## Slash-Eingabe ist kein Kanal für Fremdtexte

Bei v2.4.4 expandiert der Befehlsparser zuerst Vorlagen und Benutzereingabe und untersucht anschließend den zusammengesetzten Text auf Shell-Blöcke. Das geschieht vor dem Agenten und außerhalb seiner Werkzeugberechtigungen. Keine Fremdtexte, unbearbeiteten Tickettexte, Protokolle, Diffs oder JSON-Blöcke an Slash-Befehle anhängen, auch wenn deren Markdown keinen Shell-Block enthält. Nutze selbst geschriebene kurze Parameter wie eine Schritt-ID; externe oder unbekannte Inhalte als normaler Chattext **nach** dem Aufruf oder als bewusst bereitgestellte Datei einbringen. Für eine Hintergrundprüfung die Datei vorab bereitstellen und in der Slash-Zeile nur ihren selbst gewählten Pfad nennen. Die Projektkonfiguration ist keine Sandbox für den vorgelagerten Parser. Siehe [Befehlsquellcode im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/config/plugin/command.ts#L168-L224) und die [offizielle Warnung](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/commands.mdx#shell).

## Wenn die Vorschau fachlich nicht stimmt

Der Mensch kann optional den [deterministischen Lesehelfer](../examples/step-preview/README.md) verwenden: Er zeigt die Originalzeile mit Änderungsumfang und geplanter Prüfung, bindet sie an den gelesenen SHA-256-Stand und erteilt keine Freigabe. Bei Abweichung gibt es keine fachliche Freigabe; erst den aktuellen Stand erneut prüfen. Der Lesehelfer ist kein vorgeschalteter Autorisierungsdienst und verändert weder aktive Rolle noch Werkzeugberechtigungen.
