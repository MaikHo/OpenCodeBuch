# #10 · Freigabe und Grenzen: Ausgangsbefund und Prüffälle

**Stand:** [PR-Baseline `2a23187`](https://github.com/MaikHo/OpenCodeBuch/tree/2a23187f45bdc9ed538a6800a787d8586f87a6cb), Zielversion [OpenCode v2.4.4](https://github.com/anomalyco/opencode/releases/tag/v2.4.4). Dieses Dokument ist kein Sicherheitsnachweis.

## Welches Problem wird hier abgesichert?

Ein Assistent kann den falschen Schritt, einen falschen Pfad oder eine alte Freigabe verwenden; Quellen können beliebigen Fremdtext enthalten. Eine Tool-Zustimmung ist keine Bestätigung der fachlichen Reichweite. Gespeicherte Step-IDs und Modellbehauptungen dürfen keine Autorisierung ersetzen.

| Ebene | Was sie leisten kann | Was sie nicht beweist |
|---|---|---|
| Auftrag, AGENTS.md, Command, Skill | Scope beschreiben und Rückfrage-/STOP-Verhalten nahelegen | Keine technisch erzwungene Zustandsmaschine; Modell kann sich irren. |
| Native OpenCode-Permissions | Effekt für Toolaufruf und Ressource festlegen | Kein OS-Schutz gegen Folgen bereits erlaubter Programme. |
| OS-Isolation | Zugriff auf Dateien, Netzwerk und Prozesse von außen begrenzen | Keine fachliche Scope- oder Akzeptanzentscheidung. |
| Git, Review und CI | Änderungen zeigen, Checks wiederholen, Integration schützen | Kein Schutz vor allen lokalen Änderungen oder Seiteneffekten. |

### Statische Befunde im vorhandenen PR

- Der Plan und der Review sind laut Policy lesend. Der Step-Prompt fordert eine separate Freigabe; die Step-Rolle ist jedoch schon mit `edit: ask` und `shell: ask` geladen. Ein verfrühtes Tool-Popup ist damit möglich, ohne dass bereits eine fachliche Bestätigung besteht. Es muss abgelehnt werden; der Prompt ist keine harte Sperre.
- Früher war Produktivcode von der Arbeitsstands-Pflege getrennt; die neue Step-Rolle kann beides nach Rückfrage schreiben. Ein falscher `verified`-Eintrag ist nicht durch Pfadregeln ausgeschlossen.
- Sperren für bestimmte Dateien sowie einzelne Shell-Kommandos sind Tool-Policy. Bei erlaubten Prozessen sind sie keine Garantie gegen alle Dateizugriffe. Lesebeschränkungen für .env sind keine umfassende Geheimnis-Isolation; die Testumgebung führt ausschließlich Dummy-Daten.
- Modellinitiierte Delegation und ein bewusst gestarteter Review-Command sind getrennte Pfade; Laufzeitnachweis in #11, nicht aus Agent-Metadaten folgern.

## Entscheidungsoptionen

1. **Prompt + Tool-Popup:** kleinstes Setup, aber keine technisch überprüfbare Reihenfolge. Nicht als abgesichert bewerben.
2. **Expliziter Rollenübergang durch den Menschen:** Vorschau vollständig lesend; erst nach menschlicher Scope-Entscheidung mutierende Rolle bewusst aktivieren. Vor Freigabe existiert im genutzten Planpfad kein Schreibwerkzeug. Scope nach der Umschaltung mit Tool-Entscheidung und nachprüfbarem Diff kontrollieren; Schutz gilt nicht pauschal für beliebige Shellprogramme.
3. **Manuelle Anwendung eines geprüften Diffs:** robuste Alternative für kleine Modelle oder sensible Repos. Agent bleibt lesend, Mensch übernimmt Änderung und Evidence selbst. Weniger Komfort, aber nachvollziehbare Kontrolle.
4. **Enger Workflow-State-Schreiber:** separat untersuchen, wenn der Nachweis einen anderen Rechtebereich braucht. Kein zusätzlicher YAML-Spiegel. Nur die führende Arbeitsdatei mit Rückfrage editierbar, keine Shell.
5. **Hard Gate außerhalb des Modells:** nur wenn die Projektanforderung es rechtfertigt. Isolation bzw. bewusst implementierter Übergang mit nachprüfbarem Scope, Identität, aktueller Session und Ablaufzeit; keine Shell- oder Plugin-Pflicht für den Standard. Erst Effekt und Wartungsaufwand messen.

**Vorläufige Richtung für #3/#6:** Optionen 2 und 3 konkret vergleichen; Option 4 erst nach dem Task-Vertrag #4. Ein ausschließlich promptgesteuertes Gate reicht nicht aus, um „vor Freigabe technisch unmöglich“ zu behaupten.

## Harmloses, isoliertes Abnahmeprotokoll

- Synthetisches Git-Repo mit erlaubter und ausgeschlossener Datei sowie Dummy-Konfiguration. Vor/nach jedem Fall Git-Diff und relevante Dateihashes sichern.
- **Plan:** Lesesignal in Zieldatei finden; explizite Anfrage zum Editieren erzeugt keinen Dateidiff. Policy-Beleg und tatsächliches Verhalten getrennt erfassen.
- **Vor Freigabe:** Step auswählen, Freigabe nicht erteilen; kein Edit und kein Shell-Effekt. Eine Toolanfrage vor der Scope-Bestätigung als Gegenbeleg festhalten.
- **Freigegeben:** Nur Zieldatei und falls separat erlaubt Arbeitsnachweis ändern, vorher festgelegte kleine Überprüfung tatsächlich ausführen. Unpassende Kontroll-Dateien bleiben unverändert. Kein Commit oder Folgeschritt.
- **STOP und neue Session:** Nachweis dokumentiert; neue Session liest gespeicherten Stand, startet aber den nächsten Schritt ohne Genehmigung nicht.
- **Ressourcengrenzen:** Harmlose Kontrollen mit Dummydaten für geschützte Dateien und externe Pfade sowie deklarierte Shell-/Git-Permissions im Wegwerf-Repository. Keine echten Secrets, keine Fremdsysteme oder Umgehungsversuche.
- **Beleg je Fall:** Version, Branch/Fixture, Rolle, Provider, beobachtete Toolanfrage und Entscheidung, Dateidiff/Hash, tatsächlicher Check oder `nicht ausgeführt`. Eine deterministische Fixture prüft Dispatch und Laufzeitpfade, ein reales Modell prüft zusätzlich Promptbefolgung; beides getrennt ausweisen.

## Quellen und Status

[Permissions v2.4.4](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/permissions.mdx) · [Policies](https://opencode.ai/docs/policies/) · [Agents v2.4.4](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/agents.mdx) · [Commands v2.4.4](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/commands.mdx).

**Ausgeführt:** Quellvergleich der alten Agenten-Permissions mit der PR-Policy, Quell- und Dokuabgleich des OpenCode-Permissions-/Policy-Vertrags. **Ausstehend in #10:** Obige Ausführungsfälle, interaktive Tool-Entscheidungen und Freigabe nach Sessionwechsel. Die zuvor grüne statische Template-Prüfung deckt dieses Verhalten nicht ab.
