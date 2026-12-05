# #11: Review-Command und Delegation unter OpenCode v2.4.4

**Status:** Reproduzierbare Laufzeituntersuchung. Kein Live-Modell, keine manuelle Eingabe im TUI und keine Änderung der Policy. Abnahmepunkt zur Benutzerdokumentation separat umsetzen. Der Ausgangsstand des Review-Commands ist [in PR #1](https://github.com/MaikHo/OpenCodeBuch/blob/2a23187f45bdc9ed538a6800a787d8586f87a6cb/Template/.opencode/commands/arbeit-review.md) belegbar.

## Frage und Befund

Der globale Default-Deny trifft auf das **modellseitige** Tool `subagent`. Der absichtlich vom Benutzer ausgelöste **benannte Command** wird dagegen nach der Namensauflösung direkt vom Host ausgeführt. Die Auswahl der Review-Rolle ist damit keine Permission-Aufweichung. Es handelt sich nicht um das bloße Einfügen einer Prompt-Anweisung und auch nicht um einen Wechsel der Hauptrolle.

In Version 2.4.4 ruft der [TUI-Eingabepfad](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/tui/src/component/prompt/index.tsx#L1376-L1390) für eine erkannte Slash-Command-Zeile `session.command` mit einem Namen und den Argumenten auf. Der [Endpoint](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/plugin/skill/opencode/api/session/command.md) ruft den [registrierten Markdown-Command](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/config/plugin/command.ts#L54-L100) auf. Bei `subagent: true` erzeugt diese Command-Implementierung eine eigene Child-Session und startet den Hintergrundjob ohne den modellseitigen Tool-Call. Das [Ergebnis](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/session/subagent-completion.ts#L72-L96) gelangt als Hintergrundmeldung zur Hauptsession.

Das ist kein universeller Sicherheitsnachweis: Host-Commands sind eine eigene Vertrauensgrenze und nur nach Quellprüfung zu übernehmen. Session-spezifische Permissions können [vom Parent übernommen](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/session.ts#L320-L342) werden; die Untersuchung verwendet das ausgelieferte Template ohne manuelle Rechte-Overrides oder Plugins. Keine globalen `Always Allow`-Ausnahmen als Abhilfe einführen.

## Ausgeführt, nicht nur inspiziert

`python3 tools/review_fixture.py --opencode /pfad/zu/opencode`

Linux x86_64, temporäres Git-Repo, frisches HOME/XDG ohne Benutzerprofil, OpenCode v2.4.4. Offizielles [Linux-Artefakt](https://github.com/anomalyco/opencode/releases/tag/v2.4.4) gegen das über die GitHub Release API gemeldete SHA-256-Digest `c70a43cb2fbbf9724aaba2c7fa47124f5af434f382083fab01508e08ed51c93c` geprüft. Der Server und eine deterministische OpenAI-kompatible SSE-Fixture nutzen Loopback. Das Testprogramm setzt ein flüchtiges Serverpasswort und nutzt die Basic-Auth der lokalen API. Keine fremden Dateien, keine API-Keys, keine produktiven Grenzen oder kostenpflichtigen Dienste.

| Prüffall | Beobachtung |
|---|---|
| `POST /api/session/{id}/command`, Name `arbeit-review` | Der echte Server erzeugt genau eine Child-Session mit `agent=projekt-review`. `projekt-plan` bleibt Parent-Agent. |
| Artefakte | Zwei gezielt referenzierte Dateien (`evidence/change.diff`, `evidence/verification.txt`) wurden vom nativen `read`-Tool gelesen. Beide Marker kamen in echten Tool-Ergebnisnachrichten am Loopback-Provider an. |
| Ergebnisrückgabe | Child-Text erreicht Parent als native Nachricht `<background-result kind="subagent">`; der Parent verarbeitet die Nachricht und erzeugt eine Antwort. |
| Unerlaubtes Schreiben | Deterministischer Provider gibt einen `edit`-Vorschlag für eine Wegwerfdatei aus. OpenCode antwortet `No tool named "edit" is currently available.` Die Datei bleibt unverändert. |
| Weitere modellseitige Delegation | Deterministischer Provider gibt einen `subagent`-Vorschlag aus. OpenCode antwortet `No tool named "subagent" is currently available.` Das Review-Child hat kein weiteres Child. |
| Shell | Nicht im Modell-Toolangebot der Review-Rolle. Kein Shell-Befehl initiiert oder ausgeführt. |

Der Test prüft Backend-Verhalten und Artefakttransport unter konkret geladenen Rollen. Er bewertet weder die Review-Qualität eines echten Modells noch, wie die TUI den Hintergrundjob optisch darstellt. Testartefakte sind synthetische Marker, kein Beleg für erfolgreiche fachliche oder statische Analyse.

## Evidenzbereitstellung im realen Workflow

1. Der Mensch erzeugt den tatsächlich gemeinten Diff und den Testbeleg außerhalb des Reviewer-Tools. **Staged, unstaged und untracked** unterscheiden; `git diff` allein deckt nicht alles ab. Scope, Commit, ausgeführtes Kommando, Exitcode und Grenzen notieren.
2. Kleine, bereinigte Ausschnitte ausdrücklich anhängen oder als konkrete Workspace-Dateien bereitstellen. Für flüchtige Review-Dateien eine bereits ausgeschlossene Ablage wählen oder lokal über `.git/info/exclude` ausschließen. Vor dem Auftrag vertrauliche Diff- und Logdaten entfernen, besonders mit Cloud-Modellen. Dateien nicht automatisch committen.
3. `/arbeit-review T-001; geprüfte Evidenz: evidence/change.diff und evidence/verification.txt` aufrufen. Der Reviewer darf lesen, aber nicht die Shell ausführen, Tests behaupten, fehlende Artefakte als „grün“ auslegen oder Befunde automatisch reparieren. Bei nicht erreichbarer Evidenz Rückfrage oder explizit unvollständiges Review.
4. Ergebnis in der Hauptsession prüfen. Die Hintergrundmeldung ist keine Freigabe und startet keinen weiteren Umsetzungsschritt.

## Entscheidung

`/arbeit-review` und globale Verweigerung des modellseitigen `subagent`-Tools zusammen beibehalten. Keine pauschale Delegations- oder Shell-Freigabe. Status, konkrete Evidenzbereitstellung und Reichweite der Tests in Template und beiden Buchfassungen nachführen. Nach Änderungen an Rollen, Commands oder effektiver Permissions-Konfiguration die Fixture erneut ausführen und für die optionale Modellabnahme echte Review-Aufgaben ergänzen.
