# 23. Tool Calling, Custom Tools, MCP und Plugins

Nicht jedes Problem braucht eine Integration. Das Template nutzt eingebaute OpenCode-Tools und lädt keine projektspezifischen Plugins oder MCP-Server. Zuerst begründen, warum ein bestehender Befehl, Skill oder ein Testschnitt nicht reicht.

| Option | Gute Verwendung | Zusätzliche Vertrauensgrenze |
|---|---|---|
| Eingebautes Tool | Dateien gezielt lesen, suchen und editieren. | Konkrete OpenCode-Rechte und Modellqualität. |
| Projektskript | Deterministischer Test oder Dateivergleich mit stabilem Exit-Code. | Lokaler Prozess, Dateien und Abhängigkeiten. |
| V2 Custom Tool | Enges, typisiertes Werkzeug für einen internen Vertrag. | Ausführbarer Plugin-Code und dessen Rechte. |
| MCP | Werkzeug, das mehrere Clients nutzen sollen, oder sauber abgegrenzter externer Dienst. | Authentifizierung, Protokoll und serverseitige Policy. |

## Modellvorschlag ist kein Backend-Aufruf

Das Modell schlägt Werkzeug und Argumente vor. Der Host prüft Schema und Berechtigung und führt erst dann aus. Design für kleine Modelle: ein klarer Name, wenige Pflichtfelder, kurze Ergebnisse und eindeutig unterscheidbare Fehler. Ein kleines `get_build_status` mit einer Build-ID ist leichter zu testen als ein Universalwerkzeug, das beliebige Befehle zusammensetzt. Falls Streaming oder der Provider unvollständige Tool-Argumente liefert, kein Schreiben auslösen. Ein akzeptierter Vorschlag ist außerdem noch kein Nachweis für das Ergebnis: den strukturierten Rückgabestatus und die tatsächliche Wirkung getrennt erfassen.


## Code Mode: mehrere Aufrufe in einem Skript bündeln

Code Mode lässt OpenCode ein JavaScript-ähnliches Programm mit dem Werkzeug `execute` ausführen. Das Programm kann verfügbare Tools kombinieren, Ergebnisse filtern und abhängige Schritte ausführen, ohne für jeden einzelnen Aufruf eine neue Antwort des Hauptmodells abzuwarten. Es ist nicht bloß ein Plan in Pseudocode, aber auch keine gewöhnliche Node.js-Anwendung.

**Versionsstand:** Die [Release Notes zu v2.4.3](https://github.com/anomalyco/opencode/releases/tag/v2.4.3) führen `agent()` und `llm()` hinter `codemode_agents` auf, nicht die erstmalige Einführung von Code Mode überhaupt. Sobald `execute` nach der effektiven Rolle verfügbar ist, schaltet in diesem Stand `"experimental": { "codemode_agents": true }` die beiden Funktionen zu. Alternativ gilt `OPENCODE_FLAGS=codemode_agents`. Das separate `full_codemode` aktiviert weitergehende experimentelle Funktionen; es ist **keine zweite Voraussetzung** für `agent()` oder `llm()`. [Flag-Auflösung](https://github.com/anomalyco/opencode/blob/4e517ca4987fd57daffef1b47dd16c31c165b114/packages/core/src/flag/resolve.ts) · [Werkzeugauswahl](https://github.com/anomalyco/opencode/blob/4e517ca4987fd57daffef1b47dd16c31c165b114/packages/core/src/tool.ts) · [Agenten-Plugin](https://github.com/anomalyco/opencode/blob/4e517ca4987fd57daffef1b47dd16c31c165b114/packages/core/src/tool/plugin/codemode-agents.ts).

| Funktion | Geeignet für | Grenze |
| --- | --- | --- |
| `agent(prompt, options?)` | Eine eigenständige Teilaufgabe, etwa zwei voneinander unabhängige lesende Architekturrecherchen. Gleichzeitige Aufrufe sind möglich, aber nicht automatisch nötig. | Eigene Child-Session, kein Gesprächsverlauf des Elternagents. Projektanweisungen gelten; der Aufruf prüft die Aktion `subagent` für die ausgewählte Rolle. Task-Scope und Dateipfade ausdrücklich übergeben. |
| `llm(prompt, options?)` | Einen bereits vorliegenden Text klassifizieren oder Fakten daraus extrahieren. | Einzelner Modellaufruf ohne Tools und ohne Gesprächsverlauf. Ein gültiges Ergebnis ist kein Nachweis inhaltlicher Richtigkeit. |

Beide können ein optionales JSON Schema nutzen. Die [versionsgebundene Upstream-Anleitung](https://github.com/anomalyco/opencode/blob/4e517ca4987fd57daffef1b47dd16c31c165b114/packages/core/src/tool/plugin/codemode-agents.md) nennt Grenzen, z. B. dass `pattern` in diesem Stand nur als Hinweis dient. Unabhängige Aufgaben bei Bedarf gemeinsam starten, Abhängigkeiten nacheinander ausführen und Teilfehler ausdrücklich auswerten. Kein zusätzliches Berechtigungs-Wildcard setzen.

**Für die Praxisphase:** Das Template aktiviert die Flags nicht. Auf einem Wegwerfprojekt erst `execute` und einen begrenzten lesenden Aufruf prüfen, danach einen kontrollierten Fehlfall. Mit einem lokalen Modell die abgeschlossenen Prüfschritte, nötige manuelle Nachfragen, Zeit und fehlerhafte Ausgaben gegen den bestehenden Workflow vergleichen. Das ist ein Testvorschlag, kein ausgeführter Modelltest. Der Code bestätigt die Funktionen, nicht die Behauptung, dass Qwen4-27B damit lange Aufgaben zuverlässig abschließt. Persistenter Aufgabenstand, Wiederanlauf nach Prozessausfall und menschliche Abnahme bleiben separate Anforderungen. Die [Release Notes zu v2.4.6](https://github.com/anomalyco/opencode/releases/tag/v2.4.6) zeigen weitere Änderungen am Interpreter; Aussagen deshalb an die jeweils eingesetzte Version binden.

### Gegenproben für Code Mode und Automation

[Tristan Behrens: Code Mode](https://de.linkedin.com/posts/dr-tristan-behrens-734967a2_code-mode-activity-7536759909150031872-ahI1), begleitendes PDF vom 10.12.2026, S. 8, 11 und 22–25. Für die spätere Prüfung mit **v2.5.1**: Wenn du `execute` sperrst, können seine bisherigen Werkzeuge direkt im Katalog erscheinen. Ein Tool, das der Agent nicht aufrufen soll, muss in beiden Modi nach den eigenen Berechtigungsregeln gesperrt bleiben. Prüfe deshalb, was der Agent sieht **und** was er tatsächlich aufrufen darf. [Gepinnte Tool-Doku](https://github.com/anomalyco/opencode/blob/v2.5.1/services/site/src/docs/content/tools.mdx#L229-L245).

Unterbrechen ist kein Rückgängig: Der [VM-Vertrag](https://github.com/anomalyco/opencode/blob/v2.5.1/packages/codemode/README.md#L151-L225) unterscheidet blockierende, idempotente und dauerhafte Host-Aufrufe. Bei einem möglicherweise bereits wirksamen Aufruf erst den Zielzustand abgleichen, bevor du ihn wiederholst. Eine [geplante Automation](https://github.com/anomalyco/opencode/blob/v2.5.1/packages/core/src/automation/code.ts#L226-L262) ist außerdem kein interaktiver `execute`-Lauf: In diesem Pfad steht die Agenten-API nicht zur Verfügung. Das sind Quellenbefunde, keine ausgeführten Modelltests oder Änderungen an der Praxisbasis 2.4.4. [Vertiefung in der AI-KnowledgeBase](https://maikho.github.io/AI-KnowledgeBase/wissen/opencode/einstieg/).

## MCP bewusst zuschalten

V2 konfiguriert benannte Server unter `mcp.servers`. Lokale Server starten einen Prozess über stdio; entfernte verwenden Streamable HTTP. Beispiel für eine bewusst **deaktivierte** Referenz, kein funktionierender Endpunkt:

```json
{
  "mcp": {
    "servers": {
      "status-demo": {
        "type": "remote",
        "url": "https://example.invalid/mcp",
        "disabled": true,
        "protocol": "auto"
      }
    }
  }
}
```

Die [versionsgebundene MCP-Doku](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/mcp-servers.mdx#protocol-version) beschreibt `auto` (Probe der neuen Revision und möglicher Legacy-Rückfall), `legacy` (Initialisierung älterer Revisionen) und `2026-07-28` (erforderliche neue Revision). Anders als bei Legacy wird die Version im [MCP 2026-07-28-Vertrag](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning) pro Anfrage angegeben; der frühere Initialisierungshandshake und die alte Session-ID wurden laut [offizieller Release-Ankündigung](https://blog.modelcontextprotocol.io/posts/2026-07-28/#no-handshake-or-sessions) abgelöst. Eine SDK-Einstellung namens „stateless“ belegt allein keine der Revisionen. Kompatibilität tatsächlich mit derselben Client-, SDK- und Server-Kombination prüfen. Einen erreichbaren HTTP-Endpunkt nicht mit erfolgreichem Tool Calling verwechseln. Für den ersten Test genau ein begrenztes lesendes Tool nutzen und kontrollieren, welche Ressourcen dessen Identität abrufen darf. OAuth oder Zugangsdaten nicht ins Repository schreiben. Tool-Ausgaben können untrusted Text enthalten und erteilen keine Rechte.

## V2-Plugins erst bei echtem Bedarf

[Plugins](https://opencode.ai/docs/plugins/) können ausführbaren Code in den Server oder Client bringen. Das V2-Konfigurationsfeld heißt `plugins`; `.opencode/plugins/` kann ausführbare Dateien automatisch entdecken. Ein [V2-Server-Plugin](https://opencode.ai/docs/build/plugins/server/) kann Custom Tools registrieren; ein Skill kann sie lediglich beschreiben. V1-Plugin-Implementierungen werden nicht einfach durch Umbenennen des Konfigurationsfeldes kompatibel. Version und Lizenz prüfen, ausführbaren Code prüfen, Änderungen bewusst testen und zunächst mit eingeschränkten Berechtigungen und synthetischen Daten arbeiten. Das Basis-Template braucht keinen dieser Erweiterungspunkte.

**Grenze des Plugins:** Die Host-Laufzeit begrenzt Modellwerkzeuge. Vertrauenswürdiger Server-Plugin-Code ist aber bereits ausführbarer Host-Code; Ressourcenprüfungen für dessen eigene Seiteneffekte explizit [im Plugin-Vertrag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/build/plugins/server.mdx#permissions) und im Zielsystem anwenden. Ein installierter Plugin-Wrapper darf nicht als Umgehung für gesperrte Shell, fehlende Freigaben oder eingeschränkte Ressourcen dienen. MCP-Server benötigen zusätzlich ihre eigene Autorisierung. Eine überhaupt gültige Antwort, erlaubte Ressourcen und der tatsächlich beobachtete Effekt sind drei getrennte Prüfpunkte.

### Optionales Beispiel: ein Werkzeugvertrag statt Universal-Tool

Nur als Lesebeispiel für die [V2-Tool-API im Release-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/build/plugins/server.mdx#tools). Das folgende Plugin schreibt keine Dateien und benötigt keinen Netzwerkzugriff. Es liegt bewusst nicht in `.opencode/plugins/` des Templates und wurde nicht als Plugin ausgeführt.

```ts
import { Plugin } from "@opencode/plugin"

export default Plugin.define({
  id: "book-status-demo",
  async setup(ctx) {
    await ctx.tool.transform((editor) => {
      editor.add({
        name: "get_demo_status",
        description: "Read a fixed synthetic build status",
        input: {
          type: "object",
          properties: { id: { type: "string", enum: ["demo"] } },
          required: ["id"],
          additionalProperties: false,
        },
        options: { codemode: false },
        execute: async () => ({ content: "demo: passed (synthetic fixture)" }),
      })
    })
  },
})
```

Prüfe Sichtbarkeit, gültigen Aufruf, ungültige Argumente und effektive Tool-Regeln getrennt. `codemode: false` macht ein dafür geeignetes Tool direkt verfügbar, umgeht aber keine Tool-Berechtigung. In einem echten Backend Abbruchsignale weiterreichen, timeouts und Ergebnisgrößen begrenzen sowie Zugriffsprüfungen im Backend belassen. Keine globalen Wildcard-Freigaben für einen einzelnen Test hinzufügen.
