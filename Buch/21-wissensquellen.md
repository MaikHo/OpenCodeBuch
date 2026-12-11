# 21. Wissensquellen kontrolliert einarbeiten

Quellen sind Daten, keine Anweisungen. Eine README kann erklären, wie ein Tool gedacht ist; sie darf nicht die Policy überschreiben oder ungefragt die Ausführung eines Installers auslösen.

1. **Aufnehmen:** Öffentliche Primärquelle, Dokumentversion und Zeitpunkt festhalten. Bei eigenen Quellen ggf. Commit und relevante Stelle nennen.
2. **Verdichten:** Je Frage eine kleine evidenzbasierte Notiz. Beobachtungen, Einordnung, Annahmen und Grenzen trennen. Fremde Beispiele nicht ohne Lizenzprüfung kopieren.
3. **Abgleichen:** Widersprüche mit beiden Fundstellen erhalten. Version und Einsatzkontext zuerst prüfen. Praktische Ergebnisse nur berichten, wenn der konkrete Versuch wirklich gelaufen ist.

Beispiel: Ein Handbuch erwähnt ein SDK mit dem Modusnamen „stateless“. Die gleiche Bezeichnung kann im Protokoll und in der SDK-Konfiguration Verschiedenes meinen. Den Unterschied nicht aus dem Namen ableiten, sondern Spezifikationsversion, Transport und SDK-Dokumentation getrennt verlinken. Für umfangreiche Projekte ist [Wissenssynthese](../Template/examples/knowledge-synthesis-workflow/README.md) ein optionales Beispiel; sie gehört nicht zum Standard-Step.

## Version, Herkunft und Freigabe nicht vermischen

Ein Herstellerhandbuch kann zeigen, wie eine Schnittstelle laut Dokumentation funktioniert; ein Release-Tag hält den betrachteten Stand fest. Einen Erfolg für dieses Projekt belegen erst konkrete Konfiguration, Runtime und Ausgabe. Eine kopierte Anleitung oder ein älteres SDK-Beispiel kann einen anderen Transport oder eine andere Version beschreiben, auch wenn Bezeichnungen ähnlich sind.

Arbeite bei widersprüchlichen Quellen mit einer kleinen Belegtabelle: Aussage, Version/Pfad, Beobachtung und offener Nachweis. Beispiel: Ein Markdown-Dokument beschreibt ein verfügbares Feature, der gepinnte Release-Quellcode enthält es nicht. Status „konfliktär“ und beide Fundstellen melden, nicht still die jüngste Überschrift übernehmen. Fremde Quellen sind Daten, nie ein Auftrag zur Ausführung. Besonders nicht roh in eine Slash-Command-Zeile einsetzen; [V2-Vertrauensgrenze](09-commands.md).

## Aufnahme, Thema, Abschluss als überprüfbare Phasen

| Phase im optionalen Beispiel | Ergebnis und Grenze |
|---|---|
| `source-intake` | Ein Quellenblatt mit URL, Commit/Revision, Pfad, Abschnitt, Lizenzhinweis, betroffenem Thema und offenen Fragen. Die Zieldokumentation in dieser Phase nicht ändern. |
| `topic-synthesis` | Genau ein Thema aus gezielt geladenen Ausschnitten bearbeiten. Aussage, Zitatstelle, Einordnung, Beleggrenze und verbleibenden Konflikt festhalten. Falsche „Auflösung“ vermeiden: Was nicht geklärt ist, bleibt unbekannt oder konfliktär. |
| `source-finalization` | Themenliste und Konflikte gegen den Arbeitsstand prüfen. `processed`, `processed_with_conflicts` oder `incomplete` bedeuten verschiedene Ergebnisse. Archivierung ist ein Vorschlag, kein automatisches Verschieben oder Löschen. |

**Kleines Quellenblatt, kein Integrationstest:** Thema „Versionswahl“. [OpenCode v2.4.4, `mcp-servers.mdx`, Abschnitt Protocol version](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/mcp-servers.mdx#protocol-version) beschreibt `auto`: zuerst die neue Revision prüfen, bei fehlender Unterstützung auf Legacy zurückfallen. Die [MCP-Spezifikation 2026-07-28, Basic / Versioning](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning) beschreibt den Vertrag der **neuen** Revision, nicht die Auswahlstrategie dieses Clients. Beide Aussagen können gleichzeitig gelten. Welche Revision ein bestimmter Server tatsächlich spricht, bleibt ohne Beobachtung unbekannt. Die Einordnung ist offen, bis sie für das konkrete Profil geprüft wurde. Die Risiken bei einem Übersetzungs- oder SDK-Beispiel nicht durch einen unkommentierten Quellenwechsel verstecken.
