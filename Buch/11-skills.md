# 11. Skills – Wissen bei Bedarf laden

Skills sind wiederverwendbare Aufgabenanleitungen, die bei Bedarf geladen werden. Eine kurze Beschreibung hilft der Auswahl; die ausführliche Anweisung lebt in `.opencode/skills/<id>/SKILL.md`. Sie erweitert Wissen, nicht Rechte. OpenCode sucht auch in zusätzlichen globalen und kompatiblen Verzeichnissen. Prüfe deshalb, was in deiner Umgebung tatsächlich gefunden wird.

- `step-workflow`: Scope, Freigabe, Umsetzung, Prüfbeleg und Halt am Ende eines Steps.
- `review-evidence`: Anforderungen, Diff und tatsächlich vorhandene Prüfbelege vergleichen. Fehlendes ausdrücklich markieren.

**Entscheidungshilfe:** Regeln, die immer gelten, gehören in `AGENTS.md`; einen manuell aufgerufenen Prompt als Command hinterlegen; einen wiederverwendbaren Ablauf mit Verweisen als Skill; eine technisch notwendige Sperre in die Tool-Policy. Bei einem kleinen Modell den Skill nennen statt auf zufällige Auswahl zu hoffen. Im Zweifel die wenigen benötigten Inhalte direkt lesen lassen. Eine sinnvolle Abnahme zeigt, *welcher* Skill gewählt wurde und ob seine Kriterien sichtbar angewandt wurden. [Skill-Discovery](https://opencode.ai/docs/skills/)

## Kleiner Kern, gezieltes Fachprofil

Ein generischer Prüf-Skill kennt keine .NET- oder C++-Domäne. Entfernt man darum einen Fachagenten, bleibt die Frage, wo dessen Fachwissen überhaupt wieder verfügbar wird. Die [optionalen Profile](../Template/examples/specialist-skills/README.md) erhalten unter anderem Ownership/ABI, Async und öffentliche .NET-Verträge, Architekturbelege, überprüfbare Tests und Doku-Abgleich. Sie liegen nicht in der Default-Discovery und benötigen beim Übernehmen bewusst vergebene Rechte auf die konkrete Skill-ID.

Beispiel: Beim Review eines .NET-Diffs nur das dafür relevante Fachprofil laden. Bei einer Projektdoku erst feststellen, ob ein Entwurf, ein Abgleich nach akzeptiertem Diff oder ein Lektorat gefragt ist. Fehlende Fachprüfung als offen benennen, statt die fehlende Rolle durch erfundene Prüfergebnisse zu kaschieren.

**Abnahme:** In einer leeren Testkonfiguration zunächst sicherstellen, dass der optionale Skill nicht standardmäßig gefunden wird. Danach bewusst installieren, native Tool-Ladung und tatsächlich gelesenen Inhalt belegen. Ein Modelltest muss zusätzlich zeigen, dass der Agent die erwartete Rubrik korrekt anwendet. Die Repository-Fixtures prüfen Laden und unveränderte Dateien, nicht die Qualität eines Modellurteils.
