# Migration zum OpenCode-v2-Template

## Beibehalten

Kleinschritte, Spezifikation → Plan → Schritt, explizite menschliche Freigabe, ein überprüfbarer Stopp, dauerhafter Arbeitszustand, lokale und Cloud-Modelle, Git als Nachweis. Die Sprache des Projekts bestimmt Build und Tests, nicht die Namen der Agenten.

## Überführen statt doppelt pflegen

| Alt | Neu |
|---|---|
| .NET-/C++-Agentenfamilien | Kleine Rollen nach Befugnis; tatsächliche Technologieregeln im Projektkontext |
| `/create-spec-to-plan`, `/work-start` | `/arbeit-plan`, akzeptierten Plan bewusst in die Arbeitsakte übernehmen |
| `/work-status`, `/work-continue` | `/arbeit-status`; anschließend unabhängige Freigabe |
| `/next-step`, `/complete-step`, `/review-step` | `/arbeit-step <ID>` als lesende Vorschau, danach `/arbeit-ausfuehren <ID>` und ggf. `/arbeit-review`; reale Verifikation durch Menschen, STOP |
| `/context-compact` | Native `/compact` und versionierte Arbeitsdateien |
| `activeContext.md`, `current.yaml`, `RESUME.md`, Checkpoints | Stabiler Kontext und eine führende Arbeitsakte; Git-Verlauf statt Kopien |
| V1-Provider-Komplettkonfigurationen | Native V2-Berechtigungsregeln plus getrennte optionale Provider-Fragmente |

## Sicher umstellen

1. Alten Zustand per Git-Commit oder anderweitig nachweisbar sichern; laufende Aufgaben nicht verwerfen.
2. Den führenden Stand je Auftrag wählen: Markdown-Akte für den Kern, [SQLite-Akte](../examples/task-admin/README.md) bei bewusst erfassten SQLite-Aufträgen. Bestehende Belege sichern; alte Freigaben nicht automatisch übernehmen. Stabile Fakten nach `.project/context.md` übertragen; unbekannte Gründe nicht ergänzen.
3. Alte Namen von Slash-Befehlen und Agenten aus aktiven Ordnern entfernen. Bewusst beibehaltene Erweiterungen erst nach Revisions- und Rechteprüfung wieder hinzufügen.
4. Effektive Konfiguration und einen neuen lesenden Einstieg prüfen, bevor eine Schreibrolle benutzt wird.

Vorherige Dateien sind im [Ausgangscommit](https://github.com/MaikHo/OpenCodeBuch/tree/4350e6f370383551d1faf61fc902e8fcce98a698) abrufbar. Die [offizielle V1-Migration](https://opencode.ai/docs/migrate-v1/) erklärt Kompatibilitätsgrenzen, insbesondere alte Plugin-Implementierungen.
