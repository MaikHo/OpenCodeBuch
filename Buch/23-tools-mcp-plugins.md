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
