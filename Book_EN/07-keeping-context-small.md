# 7. Keeping Context Small

Context engineering chooses **which** evidence the model needs for the current step. Read `AGENTS.md`, then `.project/context.md`, `.project/work.md`, and only the relevant excerpts. Reduce error logs to the command, error, and stack frames while retaining a pointer to the original. A bigger window does not make indiscriminate retrieval reliable.

## Compaction is not a checkpoint

[Native `/compact`](https://opencode.ai/docs/compaction/) reduces conversation history within a session. Automatic compaction depends in part on model metadata and settings. OpenCode summaries and opt-in provider-native compaction are different mechanisms. Both can replace or summarize details; neither is an authoritative task record or an approval.

If a small model confuses constraints, do not blindly increase the window. Reduce the scope, input, number of tools, and output format. Split difficult steps. Open a **new** session from versioned files when the old chat is no longer needed.

## Three Different Problems

| Symptom | Response | Countercheck |
|---|---|---|
| A large log crowds out the actual question. | Select meaningful lines deterministically and retain the original path. | If the error is missing, change the filter rather than assuming a result. |
| Fixed instructions or tool schemas fill the window. | Shorten the core prompt and load skills/tools only for demonstrated use. | Compaction cannot remove the fixed cost of tools and instructions. |
| Project context contains many independent domains. | Use an index with optional modules when justified; retain one file for small projects. | Interpret the [context experiment](../maintainer/design-09-kontext.md) against targeted line reads as well as a full monolithic read. |

Selected file bytes, reported input tokens and quality are three different measurements. Within each provider use the same model version, tool set, repetitions and question. A precise one-evidence answer is a meaningful first test for a small model; a successful tool call does not prove that the answer used its evidence correctly.

## Configuration and Limits in v2.4.4

The official [compaction documentation in the release tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/compaction.mdx) covers `compaction.auto`, `compaction.background`, `compaction.keep.tokens` and `buffer`. `keep.tokens` is approximately the recent conversation retained **alongside** the summary. The buffer reserves room; it is not the summary length. For a smaller model, check actual runtime context and fixed tools before tuning. Older V1 templates with `prune` or tail-turn rules are not native V2 references.

A compacted chat may still retain older exchanges in storage. Do not treat compaction as deletion of sensitive material or as approval. Before a new session, verify the relevant approval-free work data in the repository.

## One question, two smaller inputs

For “Why does an empty line get imported?”, start with the known entry `importer.py#import_rows`, the three synthetic test lines, and the actual failure. Run only the minimal reproducible fixture from [chapter 8](08-small-steps-spec-plan-step.md) first. Load the persistence layer only if the finding points there. Load skills on demand, not as a whole handbook in the system prompt. For long logs, first filter deterministically for relevant lines and their context, keeping the original location. This updates the current focus without turning the work record into a journal of every model response.
