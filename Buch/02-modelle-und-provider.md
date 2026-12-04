# 2. Modelle und Provider: lokal oder Cloud

OpenCode ist der Client, der Modelle auswählt, Kontexte zusammenstellt und Werkzeuge kontrolliert. **Ollama und LM Studio** liefern Inferenz, nicht den Workflow. Ein kompatibler Chat-Endpunkt verspricht weder identische Tool Calls noch dieselben Eingabegrenzen.

| Variante | Erst prüfen | Grenze |
|---|---|---|
| Ollama | Server starten und ein installiertes Chat-Modell in `/models` wählen. Standard-Loopback typischerweise `127.0.0.1:11434`. | Die native Erkennung fragt Ollama-Metadaten ab. Ein beliebiger OpenAI-kompatibler Proxy ist kein gleichwertiger Ersatz. |
| LM Studio | Lokalen API-Server starten, Chat-Modell verfügbar machen, in `/models` wählen. Standard-Loopback typischerweise `127.0.0.1:1234`. | Native Erkennung nutzt den LM-Studio-Endpunkt, nicht nur den OpenAI-kompatiblen Modellkatalog. |
| Cloud | In `/connect` einen unterstützten Anbieter wählen, dann `/models`. | Vorgaben zu Datenverkehr, Telemetrie, Kosten und Aufbewahrung vorab prüfen; Zugangsdaten nie committen. |

Für abweichende URLs siehe [Provider-Beispiele](../Template/config/README.md). In nativem V2 stehen Provider-Einstellungen unter `providers.<id>.settings`; bei einem eigenen OpenAI-kompatiblen Adapter kommen `package` und deklarierte Modelle hinzu. Host und Modell-ID bewusst festlegen; der Template-Kern erzwingt keinen Anbieter.

## Kleines Modell systematisch auswählen

Mit synthetischen Daten drei Dinge getrennt testen: (1) kurze Textantwort, (2) Aufruf eines harmlosen lesenden Werkzeugs mit gültigen Argumenten, (3) `/arbeit-status` in einer frischen Session. Reine Texterzeugung ist noch kein Tool-Nachweis. Bei Fehlern zuerst Client-Version, Modell, Server und konkret scheiternden Test notieren. Kleine, lineare Aufgaben sind sinnvoller als ein übergroßer Kontext oder ein automatisch gestarteter Agentenschwarm.

[OpenCode-Provider](https://opencode.ai/docs/providers/) · [Ollama API](https://docs.ollama.com/api/introduction) · [LM Studio API](https://lmstudio.ai/docs/developer)
