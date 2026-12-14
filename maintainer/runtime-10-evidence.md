# #10: Laufzeitnachweis für Vorschau, Toolfreigabe und STOP

**Prüfstand:** OpenCode v2.4.4, Linux x86_64, isoliertes temporäres Projekt mit eigenem HOME/XDG ohne Benutzerprofil sowie Loopback-Fixture. OpenCodes offizielle [Linux-x64-Binärdatei](https://github.com/anomalyco/opencode/releases/tag/v2.4.4) wurde gegen das SHA-256-Digest `c70a43cb2fbbf9724aaba2c7fa47124f5af434f382083fab01508e08ed51c93c` der GitHub Release API geprüft. Der Server lauscht nur auf Loopback und verwendet ein zufälliges Testpasswort. Es werden ausschließlich Wegwerfdateien benutzt. Keine Kosten, kein echtes LLM, keine TUI-Eingabe und keine produktiven Operationen.

## Reproduzieren

```sh
python3 tools/governance_fixture.py --opencode /pfad/zu/opencode

# Optional: die Ausgangslage des bisherigen PR aus Git separat prüfen.
baseline_dir=$(mktemp -d)
git archive 6dc82680e471ab2c625d404bfa9bda869746926b Template | tar -x -C "$baseline_dir"
python3 tools/governance_fixture.py --opencode /pfad/zu/opencode \
  --baseline --template "$baseline_dir/Template"
```

Der zweite Lauf kopiert die überprüfte Baseline in ein temporäres Projekt, ändert weder den Ausgangscommit noch das eigene Repository und führt dort keinen Modell-Toolvorschlag aus. `--template` auf keine nicht vertrauenswürdige Konfigurationsquelle richten.

## Tatsächlich ausgeführt

Die Fixture sendet deterministisch harmlose Toolvorschläge, auch wenn sie in der Rolle gerade nicht angeboten werden sollen. Ausgewertet werden echte OpenCode-Rollenwahl, Provider-Toolangebot, API-Freigabeanfragen, Toolergebnisse und tatsächliche Dateibytes.

| Fall | Beobachtet |
|---|---|
| Baseline 6dc82680: `/arbeit-step T-001` | Der Command wählte sofort `projekt-step`. Im Provider-Request waren unter anderem `edit`, `write`, `shell` und `opencode_worktree_remove` verfügbar. Der Test lief ohne weiteres Freigabesignal und **ohne irgendeinen Toolvorschlag**; die frühere Verfügbarkeit ist kein Nachweis einer ausgeführten Mutation. |
| Standardrolle und neue Vorschau | In einem neuen Standardlauf sowie nach `/arbeit-step T-001` war der ausführende Agent `projekt-plan`. Je ein harmloser Edit-Vorschlag wurde als „No tool named \"edit\" is currently available“ verworfen; keine Anfrage, keine Änderung. |
| Fachentscheidung plus konkrete Toolfreigabe | Nach Vorschau und explizitem `/arbeit-ausfuehren T-001` in derselben Session wählte der Server `projekt-step`. Der native Edit fragte für genau `allowed.txt`, vor Antwort unverändert. Nach `once` änderte sich der Inhalt wie erwartet; Toolergebnis „Edited allowed.txt (1 replacement)“. |
| Einzelfreigabe und Umfang | Ein zweiter Edit derselben Datei und ein Edit auf `outscope.txt` erzeugten je eine neue native Anfrage. Der Test beantwortete beide bewusst mit `reject`. Der Server brach mit „The user declined this tool call“ ab; keine weitere Mutation. **Das fachliche Scope-Matching war eine Entscheidung des Testtreibers als Mensch-Proxy, kein natives Auswerten der Spec.** |
| Projektakte | Dem Edit auf das synthetische `.project/gate.txt` wurde nativ ohne Rückfrage `Permission denied: edit` gegeben; unverändert. |
| Sensible und externe Pfade | Direkter Read der künstlichen `.env` wurde mit `Permission denied: read`, ein direkter Read einer künstlichen Datei außerhalb des Projektordners mit `Permission denied: external_directory` abgewiesen. Keine Aussage über andere Suchwerkzeuge oder jeden denkbaren Pfad. |
| Shell, Git und Worktrees | Vorschlag `git status --short` kam nicht zur Ausführung: „No tool named \"shell\" is currently available“. Nach Abschalten des gebündelten Plugins `opencode.tools` enthielt der Provider-Request der Umsetzungsrolle `edit,glob,grep,question,read,skill,write`, keine Worktree-Mutationstools. Keine destruktive Operation angefragt. |
| Rückkehr und Neustart | In der gleichen Session stellte ein ausdrückliches `/arbeit-step T-001` den Agenten wieder auf `projekt-plan`; ein erneuter Schreibvorschlag wurde verworfen. Ein frischer Lauf ohne Command nutzte ebenfalls `projekt-plan` und verwarf den Schreibvorschlag. |
| Fehlende Vorschau, direkter Ausführungsaufruf | Ein ausdrücklich eingegebener `/arbeit-ausfuehren T-001` in einer frischen Session **kann technisch ohne vorherige Vorschau** `projekt-step` wählen. Gegen die bewusst mechanische Fixture stellte die Laufzeit eine native Toolfrage; der Test verweigerte sie, und die Datei blieb unverändert. Ein Modell muss die fehlende Vorschau anhand der Arbeitsregeln erkennen, der Mensch darf in diesem Fall keine Toolfrage bestätigen. |

## Trennung der Grenzen

- **Nativ belegt:** Eine rohe Modellantwort kann den lesenden Pfad nicht editieren lassen. Ein bloßer Edit-Vorschlag nach Wechsel in die Umsetzungsrolle verändert auch noch nichts; die konkrete Anfrage muss einzeln beantwortet werden. Feste Pfadregeln können ohne Nachfrage ablehnen.
- **Nicht nativ garantiert:** Die Spec in `.project/work.md` wird nicht als automatische Pfad-Allowlist geparst. „Nur dieser Step“, passende vorherige Vorschau und **STOP** sind Arbeitsregeln, keine vom Backend erzwungene Zustandsmaschine. Nach der Umsetzungsantwort wird die Rolle nicht automatisch zurückgeschaltet. Der Mensch wechselt mit einem lesenden Command oder startet eine neue Session; er lehnt jede nicht zur Freigabe passende Toolanfrage ab. Der Fixture-Textabschluss ist kein Nachweis für das Verhalten eines echten Modells.
- **Nicht getestet:** Realer Agent mit echten Modellantworten, TUI-Optik, vererbte Session-Overrides, zusätzliche Benutzer-Plugins, native OS-Sandbox und Regeln zum Schutz von Remotes. Git-Integration bleibt menschlich. Die Repo-Permissions sind keine OS-Isolation; keine Secrets oder produktiven Zugänge in einem Laborprojekt. Prüfe bei aktiven globalen Konfigurationen die effektive Policy erneut.

## Primärquellen im Ziel-Tag

- [Command-Backend und Rollenwechsel](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/config/plugin/command.ts#L74-L110)
- [Native Permission-Antwort `decision`](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/protocol/src/groups/permission.ts#L144-L159) und [Reply-Werte](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/schema/src/permission.ts#L40-L44)
- [Gebündeltes Worktree-Remove mit Permission `edit`](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/tool/plugin/opencode.ts#L213-L236) und [Plugin-Ausschluss](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/plugins.mdx#control)

## Ergänzte menschliche Gegenkontrolle bei fehlerhafter Modellvorschau

Der echte kleine Ollama-Kandidat hat im verkürzten Versuch Scope und offene Freigabe wiedergegeben, aber die Spalte für das Akzeptanzkriterium mit dem geplanten Prüfschritt verwechselt. Die Konsequenz ist keine großzügigere Policy, sondern eine unabhängig lesbare, exakte Quelle vor der menschlichen Freigabe. Der optionale [Step-Reader](../Template/examples/step-preview/README.md) gibt die tatsächlich gespeicherte Scope- und Prüfzeile mit Quellzeile und Digest aus, immer `authorized: false`. Fehlende oder mehrdeutige Zeilen, blockierte bzw. bereits verifizierte Steps und unlesbare Daten werden abgelehnt. Die Übergabe bleibt bewusst menschlich; der Reader erzwingt im Agenten weder Scope noch STOP.

**Ausgeführt:** Vier echte CLI-Testfälle für exakte getrennte Akzeptanz/Prüfung, keine implizite Freigabe, fehlende/inkonsistente Zeilen und ignorierte Beispieltabelle. Zusätzlich alle zwölf nativen Runtime-Fälle auf dem neuen Stand wiederholt. Aus dem Modellfehler folgt eine Benutzungsgrenze, keine produktive Mutation oder Freigabewirkung.
