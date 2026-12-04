# 9. Commands – The User Interface

A custom command is a named prompt in `.opencode/commands/`, not a shell alias or an approval. Markdown supplies the prompt, and YAML metadata can select an agent. `$ARGUMENTS` inserts user input; it does not add authority.

| Command | Purpose | What it does not do |
|---|---|---|
| `/repo-inventory [scope]` | Inspect an unfamiliar repository using read-only file evidence. | Run a build or change work state. |
| `/readme-draft [audience]` | Draft technical documentation from repository evidence. | Write a file or invent unverified commands. |
| `/arbeit-plan` | Propose a goal, acceptance criteria, and steps. | Implement anything. |
| `/arbeit-status` | Read the work record and report evidence and blockers. | Automatically resume. |
| `/arbeit-step T-001` | Work on one named step with explicit approval and boundaries. | Treat invocation alone as approval. |
| `/arbeit-review` | Start a read-only review subagent with the diff and evidence. | Fix, commit, or merge. |

Named workflows reduce operational mistakes. Too many nearly identical commands move complexity into the interface. Do not use shell substitution for mandatory core command preconditions: read first, describe expected behavior, then invoke a narrowly scoped, verified tool if needed. [Native command fields](https://opencode.ai/docs/commands/) include `agent` and `subagent` (`subtask` is the old alias).
