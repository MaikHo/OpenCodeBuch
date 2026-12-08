# 11. Skills – Wissen bei Bedarf laden

Skills sind wiederverwendbare Aufgabenanleitungen, die bei Bedarf geladen werden. Eine kurze Beschreibung hilft der Auswahl; die ausführliche Anweisung lebt in `.opencode/skills/<id>/SKILL.md`. Sie erweitert Wissen, nicht Rechte. OpenCode sucht auch in zusätzlichen globalen und kompatiblen Verzeichnissen. Prüfe deshalb, was in deiner Umgebung tatsächlich gefunden wird.

- `step-workflow`: Scope, Freigabe, Umsetzung, Prüfbeleg und Halt am Ende eines Steps.
- `review-evidence`: Anforderungen, Diff und tatsächlich vorhandene Prüfbelege vergleichen. Fehlendes ausdrücklich markieren.

**Entscheidungshilfe:** Regeln, die immer gelten, gehören in `AGENTS.md`; einen manuell aufgerufenen Prompt als Command hinterlegen; einen wiederverwendbaren Ablauf mit Verweisen als Skill; eine technisch notwendige Sperre in die Tool-Policy. Bei einem kleinen Modell den Skill nennen statt auf zufällige Auswahl zu hoffen. Im Zweifel die wenigen benötigten Inhalte direkt lesen lassen. Eine sinnvolle Abnahme zeigt, *welcher* Skill gewählt wurde und ob seine Kriterien sichtbar angewandt wurden. [Skill-Discovery](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/skills.mdx)

## Kleiner Kern, gezieltes Fachprofil

Ein generischer Prüf-Skill kennt keine .NET- oder C++-Domäne. Entfernt man darum einen Fachagenten, bleibt die Frage, wo dessen Fachwissen überhaupt wieder verfügbar wird. Die [optionalen Profile](../Template/examples/specialist-skills/README.md) erhalten unter anderem Ownership/ABI, Async und öffentliche .NET-Verträge, Architekturbelege, überprüfbare Tests und Doku-Abgleich. Sie liegen nicht in der Default-Discovery und benötigen beim Übernehmen bewusst vergebene Rechte auf die konkrete Skill-ID.

Beispiel: Beim Review eines .NET-Diffs nur das dafür relevante Fachprofil laden. Bei einer Projektdoku erst feststellen, ob ein Entwurf, ein Abgleich nach akzeptiertem Diff oder ein Lektorat gefragt ist. Fehlende Fachprüfung als offen benennen, statt die fehlende Rolle durch erfundene Prüfergebnisse zu kaschieren.

**Abnahme:** In einer leeren Testkonfiguration zunächst sicherstellen, dass der optionale Skill nicht standardmäßig gefunden wird. Danach bewusst installieren, native Tool-Ladung und tatsächlich gelesenen Inhalt belegen. Ein Modelltest muss zusätzlich zeigen, dass der Agent die erwartete Rubrik korrekt anwendet. Die Repository-Fixtures prüfen Laden und unveränderte Dateien, nicht die Qualität eines Modellurteils.

## Was einen prüfbaren Skill ausmacht

Ein Skill legt **Eingabe**, **Reihenfolge**, **verbotene Annahmen** und **Ausgabe** fest. Beispiel `verify-change`: Eingabe sind Diff, geprüfter Commit und Testausgabe. Erst den Bezug zwischen Code und Nachweis prüfen, dann die getesteten Akzeptanzkriterien benennen; kein grünes Resultat aus einem Test auf einer älteren Revision ableiten. Ausgabe ist pro Kriterium „belegt“, „fehlgeschlagen“ oder „nicht geprüft“ mit einer Quelle. Das ist wiederverwendbares Prüfwissen, keine neue Rolle.

Die [V2.4.4-Discovery](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/skills.mdx) trennt Registrierung, Sichtbarkeit im Modellkatalog und explizites Laden. Ein installierter Skill mit deaktiviertem Autoinvoke lässt sich weiterhin per ID anfordern, wenn die wirksame Policy dies erlaubt. Unterstützende Dateien werden nicht automatisch vollständig geladen. Verwende für ein kleines Modell lieber einen präzisen Skill plus die nötige Referenz als das gesamte Profile-Verzeichnis. Die [Skill-Matrix](../maintainer/audit-07-skills.md) ordnet frühere Aufgaben den heutigen Ablagen zu.

## Praxisfall: Ein Dokumenten-Skill, mehrere Werkzeuge

„Fasse diese Präsentation mit Folienverweisen zusammen“ ist ein Auftrag, keine Menüwahl. Der Skill beschreibt das passende Vorgehen: [PPTX-Text strukturell pro Folie lesen](https://learn.microsoft.com/en-us/office/open-xml/presentation/how-to-get-all-the-text-in-a-slide-in-a-presentation); Layout nur bei Bedarf zusätzlich rendern. Für eine PDF [Text und Positionen pro Seite auslesen](https://github.com/UglyToad/PdfPig/wiki/Document-Layout-Analysis) und bei Bildseiten oder eingebettetem Scan OCR ergänzen. [LibreOffice headless](https://help.libreoffice.org/latest/de/text/shared/guide/start_parameters.html) ist ein Beispiel-Backend für Office-Vorschauen, nicht das Universalwerkzeug zum Zerlegen aller Dateitypen.

Der Agent lädt den Skill bei Bedarf und nutzt nur konfigurierte Tools, z. B. `pdf.seiten_lesen(dateiId)`, `praesentation.folien_lesen(dateiId)` oder `office.vorschau_erzeugen(dateiId)`. Der Benutzer wählt weder Tool noch CLI. Ein Tool prüft Dateizugriff und Eingaben unabhängig vom Skill, liefert Quellenanker oder eine überprüfbare Vorschau und verändert das Original nicht. Notizen und Folieninhalt unterscheidbar halten; eine gerenderte Folie allein belegt keine vollständig ausgelesenen Inhalte. Ein Skill erteilt keine Berechtigung und eine Vorschau ist keine Freigabe zur Veröffentlichung. Beispielarchitektur, nicht Bestandteil des Templates und nicht ausgeführt.
