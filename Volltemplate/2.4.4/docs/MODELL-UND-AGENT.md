# Modell, Laufzeit und Rolle trennen

| Schicht | Verantwortlich für |
|---|---|
| Modell/Provider | Inferenz, Kontextlimit, Antwortformat und Unterstützung von Werkzeugaufrufen |
| OpenCode | Anbieteradapter, Sitzungen, Auswahl von Agenten und Skills, Werkzeugvermittlung und native Kontextkompression |
| Agent | Rolle mit Anweisungen und Werkzeugberechtigungen |
| Slash-Befehl oder Skill | Wiederverwendbarer Einstieg bzw. bedarfsgeladenes Wissen |
| Projekt | Spezifikation, Code, Tests, wirksame Teamregeln und versionierter Zustand |

Ein Modellwechsel ist kein Rollenwechsel. OpenAI-Kompatibilität besagt nicht, dass Werkzeugaufrufe und Abbruch identisch funktionieren. Für ein neues Modell zuerst Text, dann einen harmlosen Lesezugriff, Ausgabestruktur und einen exakt eingegrenzten Diff testen. Fehlende Werkzeugunterstützung nicht mit erweiterten Rechten kompensieren. Siehe [Provider-Konfiguration](../config/README.md) und [OpenCode-Werkzeuge](https://opencode.ai/docs/tools/).
