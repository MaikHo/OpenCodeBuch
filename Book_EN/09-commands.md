# 9. Commands – The User Interface

A custom command is a named prompt in `.opencode/commands/`, not a shell alias or an approval. Markdown supplies the prompt, and YAML metadata can select an agent. `$ARGUMENTS` inserts user input; it does not add authority.

| Command | Purpose | What it does not do |
|---|---|---|
| `/repo-inventory [scope]` | Inspect an unfamiliar repository using read-only file evidence. | Run a build or change work state. |
| `/readme-draft [audience]` | Draft technical documentation from repository evidence. | Write a file or invent unverified commands. |
| `/arbeit-plan` | Propose a goal, acceptance criteria, and steps. | Implement anything. |
| `/arbeit-status` | Read the work record and report evidence and blockers. | Automatically resume. |
| `/arbeit-step T-001` | Preview the step, scope and check in a read-only role. | Approve or implement it. |
| `/arbeit-ausfuehren T-001` | Deliberately release the previewed step and switch roles. | Preapprove tools, enable shell, or allow changes to the work record. |
| `/arbeit-review` | Start a read-only review subagent with the diff and evidence. | Fix, commit, or merge. |

Named workflows reduce operational mistakes. Too many nearly identical commands move complexity into the interface. Do not use shell substitution for mandatory core command preconditions: read first, describe expected behavior, then invoke a narrowly scoped, verified tool if needed. [Native command fields](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/commands.mdx) include `agent` and `subagent` (`subtask` is the old alias).

Independent read-only entries include `/analyze` (bounded findings), `/bug-dataflow` (trace a symptom along an evidenced path), `/project-context` (grounded context draft), `/git-checkpoint` (review supplied Git evidence), and `/arbeit-abschluss` (verify acceptance and actual evidence). These commands need no additional state type and run neither shell nor closeout mutations. With the optional ledger, a human closes work using its explicit write CLI action; the read-only command does not duplicate status.

**Trust boundary:** V2.4.4 processes expanded slash input before the agent. This includes evaluating shell blocks, even when the agent later has no permission to use shell tools. Use only short, self-authored parameters on slash lines; submit third-party diffs, logs, issues or JSON as an ordinary message or a deliberately shared file. [Version-pinned source](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/config/plugin/command.ts#L168-L224).

## One Legacy Sequence, Three Separate Decisions

| Previously on Main | Current replacement | Deliberate change |
|---|---|---|
| `/work-status`, `/work-continue` | `/arbeit-status` in a fresh session | Resuming starts by reading state, not by launching the next step. |
| `/next-step T-003` | First `/arbeit-step T-003`, then `/arbeit-ausfuehren T-003` following a matching preview | Preview and execution use different roles. The latter does not replace the human scope check or the separate native tool decision. |
| `/complete-step`, `/work-finish` | A person maintains the work record; `/arbeit-abschluss` reviews acceptance and evidence read-only | No agent synchronizes multiple copies; missing evidence remains outstanding. |
| `/context-compact` | Separate persistent handoff from native chat compaction | Chat compaction must not replace the work record, a decision, or approval. |

An empty, incorrect, or mismatching ID does not authorize anything. This is a work rule, not a server-side check of the previous preview; see [chapter 15](15-governance-and-permissions.md). For optional Ledger mode, invoke [`/arbeit-ledger`](../Template/examples/task-ledger/README.md) without arguments and submit the compact projection as a normal follow-up message. See the [migration matrix](../maintainer/audit-06-commands.md) for each command's provenance and verification.
