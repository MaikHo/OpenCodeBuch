# 5. AGENTS.md – die Spielregeln

In `AGENTS.md` stehen stabile Arbeitsregeln: Wo der Zustand liegt, welche Belege erforderlich sind, wann eine Freigabe nötig ist und wann angehalten werden muss. Die Datei ist eine kurze Orientierung, kein Wissensdump und keine Sandbox. [OpenCode Instructions](https://opencode.ai/docs/instructions/) beschreibt, wann Instruktionsdateien in den Kontext gelangen.

| Inhalt | Ort |
|---|---|
| „Beim Wechsel des Scopes vorher anhalten.“ | `AGENTS.md` |
| „Die Anwendung hat einen PostgreSQL-Adapter; der Port gehört zum Anwendungskern.“ | `.project/context.md`, mit Beleg |
| „T-002 betrifft den Importer, Test X wurde ausgeführt.“ | `.project/work.md` |
| „Der Plan-Agent darf nicht schreiben.“ | OpenCode-Permissions, zusätzlich dokumentiert |

Beim Zusammenführen mit einem existierenden Projekt keine lokalen Coding-Konventionen leise verwerfen. Ein widersprüchlicher Regeltext ist ein Anlass zur Klärung, nicht zum Aussuchen der bequemeren Aussage.
