# 11. Skills – Wissen bei Bedarf laden

Skills sind wiederverwendbare Aufgabenanleitungen, die bei Bedarf geladen werden. Eine kurze Beschreibung hilft der Auswahl; die ausführliche Anweisung lebt in `.opencode/skills/<id>/SKILL.md`. Sie erweitert Wissen, nicht Rechte. OpenCode sucht auch in zusätzlichen globalen und kompatiblen Verzeichnissen. Prüfe deshalb, was in deiner Umgebung tatsächlich gefunden wird.

- `step-workflow`: Scope, Freigabe, Umsetzung, Prüfbeleg und Halt am Ende eines Steps.
- `review-evidence`: Anforderungen, Diff und tatsächlich vorhandene Prüfbelege vergleichen. Fehlendes ausdrücklich markieren.

**Entscheidungshilfe:** Regeln, die immer gelten, gehören in `AGENTS.md`; einen manuell aufgerufenen Prompt als Command hinterlegen; einen wiederverwendbaren Ablauf mit Verweisen als Skill; eine technisch notwendige Sperre in die Tool-Policy. Bei einem kleinen Modell den Skill nennen statt auf zufällige Auswahl zu hoffen. Im Zweifel die wenigen benötigten Inhalte direkt lesen lassen. Eine sinnvolle Abnahme zeigt, *welcher* Skill gewählt wurde und ob seine Kriterien sichtbar angewandt wurden. [Skill-Discovery](https://opencode.ai/docs/skills/)
