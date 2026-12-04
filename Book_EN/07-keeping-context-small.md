# 7. Keeping Context Small

Context engineering chooses **which** evidence the model needs for the current step. Read `AGENTS.md`, then `.project/context.md`, `.project/work.md`, and only the relevant excerpts. Reduce error logs to the command, error, and stack frames while retaining a pointer to the original. A bigger window does not make indiscriminate retrieval reliable.

## Compaction is not a checkpoint

[Native `/compact`](https://opencode.ai/docs/compaction/) reduces conversation history within a session. Automatic compaction depends in part on model metadata and settings. OpenCode summaries and opt-in provider-native compaction are different mechanisms. Both can replace or summarize details; neither is an authoritative task record or an approval.

If a small model confuses constraints, do not blindly increase the window. Reduce the scope, input, number of tools, and output format. Split difficult steps. Open a **new** session from versioned files when the old chat is no longer needed.
