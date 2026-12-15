# Provider wählen, Workflow behalten

**Keine der `*.example.json`-Dateien wird automatisch geladen.** Falls nötig, nur den `providers`-Abschnitt in die persönliche oder bewusst gepflegte Projektkonfiguration übernehmen. **Nicht** `opencode.json` in der Projektwurzel mit einem Fragment ersetzen: sonst gehen Rollen- und Permission-Einstellungen verloren. Keine API-Schlüssel in Git.

| Provider | Erster Check | OpenCode |
|---|---|---|
| Ollama | Server starten, gewünschtes Modell installieren; `curl --fail http://127.0.0.1:11434/api/tags` | Zuerst native Erkennung versuchen, unter `/models` Modell wählen; [Fragment](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/config/opencode.ollama.example.json) nur für explizite Endpoint-Konfiguration verwenden. |
| LM Studio | Server starten und Modell bereitstellen; `curl --fail http://127.0.0.1:1234/api/v1/models` | Native Erkennung nutzt den LM-Studio-Endpunkt; ein erfolgreiches `/v1/models` allein belegt dessen Verfügbarkeit nicht. [Fragment](https://github.com/MaikHo/OpenCodeBuch/blob/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template/config/opencode.lmstudio.example.json). |
| Cloud | Anbieter, Modell, Datenübertragung und Kosten vorher bewusst wählen | `/connect`, dann `/models`; Zugangsdaten über die offiziellen Authentifizierungswege, nicht in der Projektdatei. |

Bei einer anderen Hostadresse zuerst Zugriff und Datenschutz prüfen. Loopback ist absichtlich Standard. Lokale Modellinferenz allein bedeutet nicht, dass OpenCode, andere Provider, Erweiterungen oder Infrastruktur keinen Netzwerkverkehr erzeugen.

Für einen generischen OpenAI-kompatiblen Dienst: V2-`providers.<id>.package` mit `@opencode/ai/providers/openai-compatible`, dazu `settings.baseURL` und eine passende `models`-Map. Das ist eine eigene Provider-Konfiguration statt ein Alias für native Discovery. Prüfe danach einfachen Text, einen erlaubten harmlosen Tool Call und getrennt den Schreibweg mit Human Gate. Gleiche Endpunkte garantieren keine gleichen Fähigkeiten.

Quellen: [OpenCode Providers](https://opencode.ai/docs/providers/), [Ollama-Discovery im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/plugin/provider/ollama.ts), [LM-Studio-Discovery im Ziel-Tag](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/plugin/provider/lmstudio.ts).
