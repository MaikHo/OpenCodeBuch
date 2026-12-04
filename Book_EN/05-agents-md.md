# 5. AGENTS.md – The Rules of the Game

Put stable workflow rules in `AGENTS.md`: where state lives, what evidence is required, when approval is needed, and when to stop. It is a short orientation, not a knowledge dump or a sandbox. [OpenCode Instructions](https://opencode.ai/docs/instructions/) describes when instruction files enter context.

| Content | Location |
|---|---|
| “Stop before changing the scope.” | `AGENTS.md` |
| “The app has a PostgreSQL adapter; the port belongs to the application core.” | `.project/context.md`, with evidence |
| “T-002 affects the importer; test X was run.” | `.project/work.md` |
| “The planning agent cannot write.” | OpenCode permissions, additionally documented |

When merging into an existing project, do not silently discard coding conventions. Conflicting rules call for clarification, not for choosing the more convenient statement.
