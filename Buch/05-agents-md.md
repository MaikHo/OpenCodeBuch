# 5. AGENTS.md – die Spielregeln

In `AGENTS.md` stehen stabile Arbeitsregeln: Wo der Zustand liegt, welche Belege erforderlich sind, wann eine Freigabe nötig ist und wann angehalten werden muss. Die Datei ist eine kurze Orientierung, kein Wissensdump und keine Sandbox. [OpenCode Instructions](https://opencode.ai/docs/instructions/) beschreibt, wann Instruktionsdateien in den Kontext gelangen.

| Inhalt | Ort |
|---|---|
| „Beim Wechsel des Scopes vorher anhalten.“ | `AGENTS.md` |
| „Die Anwendung hat einen PostgreSQL-Adapter; der Port gehört zum Anwendungskern.“ | `.project/context.md`, mit Beleg |
| „T-002 betrifft den Importer, Test X wurde ausgeführt.“ | `.project/work.md` |
| „Der Plan-Agent darf nicht schreiben.“ | OpenCode-Permissions, zusätzlich dokumentiert |

Beim Zusammenführen mit einem existierenden Projekt keine lokalen Coding-Konventionen leise verwerfen. Ein widersprüchlicher Regeltext ist ein Anlass zur Klärung, nicht zum Aussuchen der bequemeren Aussage.

## Lokale Regeln ohne doppeltes Handbuch

Beispiel: Die Wurzel-Regeln nennen die Step-Grenze. Eine `packages/importer/AGENTS.md` ergänzt eine Eigenheit des Importers, etwa dass sein Parser-Test mit der Standardbibliothek läuft. Nutze das Repo-weit gültige Dokument nicht für Angaben, die nur ein Paket betreffen. Laut [Instructions im V2-Release-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/instructions.mdx) erkundet OpenCode lokale Instruktionen auch beim Lesen unterhalb des Workspace. Der Startordner und die erkundeten Pfade sind deshalb Teil eines reproduzierbaren Versuchs.

Ein kurzer Gegencheck: Gib den beiden harmlosen Dateien verschiedene Stichworte. Bitte in einem Wegwerfprojekt zuerst nur um die Wurzelregel; danach gezielt um eine Datei unter `packages/importer/`. Erfasse, welche Quelle die Antwort anführt. Das ist ein vorgeschlagener Instruktionstest, kein Beweis, dass Regeln eingehalten oder mächtigere Tool-Rechte technisch gesperrt wurden.
