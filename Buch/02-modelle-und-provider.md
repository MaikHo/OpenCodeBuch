# 2. Modelle und Provider: lokal oder Cloud

OpenCode ist der Client, der Modelle auswählt, Kontexte zusammenstellt und Werkzeuge kontrolliert. **Ollama und LM Studio** liefern Inferenz, nicht den Workflow. Ein kompatibler Chat-Endpunkt verspricht weder identische Tool Calls noch dieselben Eingabegrenzen.

| Variante | Erst prüfen | Grenze |
|---|---|---|
| Ollama | Server starten und ein installiertes Chat-Modell in `/models` wählen. Standard-Loopback typischerweise `127.0.0.1:11434`. | Die native Erkennung fragt Ollama über `/api/tags` und Modellmetadaten über `/api/show` ab. Ein beliebiger OpenAI-kompatibler Proxy ist kein gleichwertiger Ersatz. |
| LM Studio | Lokalen API-Server starten, Chat-Modell verfügbar machen, in `/models` wählen. Standard-Loopback typischerweise `127.0.0.1:1234`. | Native Erkennung nutzt `/api/v1/models`, nicht nur den OpenAI-kompatiblen Modellkatalog. |
| Cloud | In `/connect` einen unterstützten Anbieter wählen, dann `/models`. | Vorgaben zu Datenverkehr, Telemetrie, Kosten und Aufbewahrung vorab prüfen; Zugangsdaten nie committen. |

Für abweichende URLs siehe [Provider-Beispiele](../Template/config/README.md). In nativem V2 stehen Provider-Einstellungen unter `providers.<id>.settings`; bei einem eigenen OpenAI-kompatiblen Adapter kommen `package` und deklarierte Modelle hinzu. Host und Modell-ID bewusst festlegen; der Template-Kern erzwingt keinen Anbieter.

## Wie ich lokal und Cloud abwäge

Die vorige Ausgabe beschrieb Qwen3.8:27b mit 64k als persönliche Konfiguration. Das war weder eine Template-Vorgabe noch ein Benchmark. Frage zuerst, welche Inhalte die eigene Umgebung verlassen dürfen, ob Modell und Runtime-Kontext in den verfügbaren Speicher passen und wie stabil Dateizugriffe und Tool-Argumente im konkreten Modell sind. Ein lokaler Modellserver allein macht Client, Provider-Auswahl und Erweiterungen nicht automatisch offline. Bei einem Wechsel auf einen stärkeren oder gehosteten Anbieter bleibt die Arbeitsakte gleich; eine alte Modellentscheidung ersetzt trotzdem keinen neuen Funktionstest.

Quellstand v2.4.4: [Ollama-Anbindung](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/plugin/provider/ollama.ts) · [LM-Studio-Anbindung](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/plugin/provider/lmstudio.ts).

## Kleines Modell systematisch auswählen

Mit synthetischen Daten drei Dinge getrennt testen: (1) kurze Textantwort, (2) Aufruf eines harmlosen lesenden Werkzeugs mit gültigen Argumenten, (3) `/arbeit-status` in einer frischen Session. Reine Texterzeugung ist noch kein Tool-Nachweis. Bei Fehlern zuerst Client-Version, Modell, Server und konkret scheiternden Test notieren. Kleine, lineare Aufgaben sind sinnvoller als ein übergroßer Kontext oder ein automatisch gestarteter Agentenschwarm.

[OpenCode-Provider](https://opencode.ai/docs/providers/) · [Ollama API](https://docs.ollama.com/api/introduction) · [LM Studio API](https://lmstudio.ai/docs/developer)

## Gemessen statt an der Größenangabe abgelesen

Im [reproduzierbaren CPU-Labor](../maintainer/design-12-modelle.md) meldeten **Qwen3 0.6B und 1.7B** über Ollama dieselbe grundsätzliche Tool-Fähigkeit. Trotzdem bestanden unter demselben schmalen Prompt nur ein Lauf von zwei beim 0.6B-Modell und beide Läufe beim 1.7B-Modell. Dieser Test prüfte einen nativen Dateizugriff und das Zitieren des aktuellen Belegs in einer neuen Session, nicht die Qualität von Codeänderungen. In einem weiteren Versuch interpretierte 1.7B eine kompakte 20-Task-Projektion korrekt, ohne die Auswahl als Freigabe zu lesen.

Ein kurzes Gelingen lässt sich nicht auf einen längeren Command übertragen: Die native Step-Vorschau mit ausführlicherem Prompt erreichte im ersten Versuch das Zeitlimit. Bevor ein Modell eine Schreibrolle erhält, deshalb separat Vorschau, Scope, Ablehnung, Einzelfreigabe, korrekten Diff, STOP und Neustart überprüfen. Beginne mit einem kleinen reproduzierbaren Datensatz und notiere tatsächliche Inferenzlaufzeit, Modell-ID/Quantisierung, Runtime-Kontext, beobachtete Tool Calls und manuelle Eingriffe. Ob ein Provider Tool Calling **meldet**, ein bestimmtes Tool **ausgeführt wird** und die Antwort die Evidenz **richtig nutzt**, sind drei unterschiedliche Messpunkte.
