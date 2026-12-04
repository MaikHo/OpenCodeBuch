# Skills bedarfsgerecht laden

`step-workflow` bündelt den Ablauf eines freigegebenen Kleinschritts. `review-evidence` strukturiert Befunde und trennt beobachtete Tatsachen von offenen Prüfungen. Die Beschreibung dient der Auswahl; die Datei `SKILL.md` wird erst geladen, wenn der Skill benötigt und zugelassen wird.

Die ID kommt aus dem Pfad `.opencode/skills/<id>/SKILL.md`, nicht aus einem Anzeigenamen. Eine zentrale Schutzregel gehört in `AGENTS.md` und, soweit technisch ausdrückbar, in die tatsächlichen [Berechtigungen](PermissionTools.md), nicht ausschließlich in optionalen Skill-Text. Details: [Skills in OpenCode v2.4.4](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/skills.mdx).

## Optionale Fach-Skills

Die [Fach-Skills](../examples/specialist-skills/README.md) vertiefen Architekturbelege, .NET-Review, Verifikation und Dokumentationsabgleich. Sie bleiben außerhalb des Standard-Skill-Verzeichnisses und werden pro Projekt bewusst installiert und einzeln lesend erlaubt. Der Workflow braucht sie nicht für kleine, themenfremde Änderungen.
