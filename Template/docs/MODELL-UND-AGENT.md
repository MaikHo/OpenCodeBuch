# Modell, Runtime und Rolle trennen

| Schicht | Besitzt |
|---|---|
| Modell/Provider | Inferenz, Kontextlimit, Format- und Tool-Calling-Fähigkeit |
| OpenCode | Provideradapter, Session, Agent-/Skill-Auswahl, Tool-Vermittlung und native Compaction |
| Agent | Rolle mit Anweisungen und Toolregeln |
| Command/Skill | Wiederverwendbarer Einstieg bzw. bedarfsgeladenes Wissen |
| Projekt | Spezifikation, Code, Tests, wirksame Teamregeln und versionierter Zustand |

Ein Modellwechsel ist kein Rollenwechsel. OpenAI-Kompatibilität besagt nicht, dass Tool Calls und Abbruch identisch funktionieren. Für ein neues Modell zuerst Text, dann einen harmlosen Read, Ausgabestruktur und einen exakt eingegrenzten Diff testen. Fehlende Tool-Fähigkeit nicht mit erweiterten Rechten kompensieren. Siehe [Provider-Konfiguration](../config/README.md) und [OpenCode Tools](https://opencode.ai/docs/tools/).
