# 5. AGENTS.md – The Rules of the Game

Put stable workflow rules in `AGENTS.md`: where state lives, what evidence is required, when approval is needed, and when to stop. It is a short orientation, not a knowledge dump or a sandbox. [OpenCode Instructions](https://opencode.ai/docs/instructions/) describes when instruction files enter context.

| Content | Location |
|---|---|
| “Stop before changing the scope.” | `AGENTS.md` |
| “The app has a PostgreSQL adapter; the port belongs to the application core.” | `.project/context.md`, with evidence |
| “T-002 affects the importer; test X was run.” | `.project/work.md` |
| “The planning agent cannot write.” | OpenCode permissions, additionally documented |

When merging into an existing project, do not silently discard coding conventions. Conflicting rules call for clarification, not for choosing the more convenient statement.

## Local instructions without a second handbook

Example: root instructions describe the step boundary. A `packages/importer/AGENTS.md` adds an importer-specific convention, such as using the standard library for parser tests. Do not put package-only details in the repository-wide document. According to the [V2 release-tag instructions](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/instructions.mdx), OpenCode also discovers local instructions when reading below the workspace. The starting directory and explored paths therefore matter for reproducibility.

A short countercheck: Put different harmless keywords in the two instruction files. In a disposable project, first ask for the root rule only, then specifically about a file under `packages/importer/`. Record the cited source. This is a proposed instruction check, not proof that the rules were obeyed or that more powerful tools were technically blocked.
