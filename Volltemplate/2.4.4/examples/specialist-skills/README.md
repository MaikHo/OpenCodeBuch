# Optionale Fach-Skills

Diese Skills werden vom Standardprojekt nicht automatisch gefunden. Sie restaurieren überprüfbares Fachwissen aus der früheren Vorlage, ohne für jede Technologie eine neue Schreibrolle einzuführen.

| Skill | Sinnvoll wenn | Synthetischer Prüffall |
|---|---|---|
| [architecture-evidence](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/examples/specialist-skills/skills/architecture-evidence/SKILL.md) | Entwurfsentscheidung und Ist-Zustand getrennt werden sollen | Ein ADR nennt einen Cache, Code nutzt direkten Zugriff. Beide Quellen zeigen, keine Absicht erfinden. |
| [dotnet-change-review](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/examples/specialist-skills/skills/dotnet-change-review/SKILL.md) | Ein C#/.NET-Diff konkrete API-, Async-, UI- oder Testfragen enthält | Ein Diff ändert eine öffentliche Signatur; Tests erfassen nur die alte Überladung. Vertragsfolge und fehlenden Nachweis trennen. |
| [verify-change](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/examples/specialist-skills/skills/verify-change/SKILL.md) | Diff und tatsächlicher Prüfbeleg auf denselben Stand bezogen sein müssen | Exitcode 0 auf altem Commit oder null gefundene relevante Tests nicht als bestanden markieren. |
| [documentation-sync](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/examples/specialist-skills/skills/documentation-sync/SKILL.md) | README-Entwurf oder Nachziehen von Doku nach akzeptiertem Diff | Die CLI-Option wurde umbenannt; eine von zwei Sprachfassungen nennt die alte Bezeichnung. Beide Belege zeigen, keine Laufzeitprüfung behaupten. |
| [cpp-change-review](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/examples/specialist-skills/skills/cpp-change-review/SKILL.md) | C++-Laufzeitgrenzen, Ownership oder API/ABI im Diff | Ein View referenziert ein lokales Objekt; separat auf öffentliche Signatur und belegten Build schauen. |
| [tool-design](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/examples/specialist-skills/skills/tool-design/SKILL.md) | Wiederkehrende Inventur oder Prüfung braucht einen klaren I/O-Vertrag | Fehlende .csproj als Fehler behandeln, ohne Pakete oder Code zu ändern. |

## Gezielt übernehmen

1. Nur den gewünschten Skill-Ordner aus `skills/` nach `.opencode/skills/` des Zielprojekts kopieren.
2. In der effektiven `permissions`-Liste der **lesenden** Rolle die exakte ID nach allgemeinen Deny-Regeln erlauben, z. B. `{ "action": "skill", "resource": "architecture-evidence", "effect": "allow" }`. Keinen Wildcard-Grant hinzufügen und keine Edit-, Shell- oder Delegationsfreigaben ändern.
3. Neue Session starten, z. B. `@architecture-evidence` ausdrücklich aufrufen, und die fachliche Ausgabe gegen den Prüffall bewerten. Die Metadaten unterbinden automatische Werbung im Skill-Katalog des Modellprompts; sie machen die explizite Auswahl nicht unmöglich. Die geladenen Dateien und Regeln im konkreten OpenCode-Stand prüfen.

Die Skills sind lesende Arbeitsweisen. Eine Auswahl ist keine Step-Freigabe, und der Skill startet weder Commands noch Tests. Primärquelle: [OpenCode v2.4.4, Skills](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/skills.mdx).
