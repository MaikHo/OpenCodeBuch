# 18. Persistent Work State

Chat may disappear. Two small files remain authoritative:

| File | Contents |
|---|---|
| `.project/context.md` | Durable, evidenced project facts, constraints, and relevant paths. |
| `.project/work.md` | Current spec and non-goals, steps with IDs and status, allowed scope, checks, actual evidence, blockers, and the next proposal. |

Status does not grant authorization. A next step is a proposal. On resumption, check the working directory and relevant diffs, then state what is already proven and what remains open. An interrupted session can leave edits without recording state; do not silently overwrite or claim completion.

## Add state only when needed

One file is enough for one active line of work. Several independent teams may need separate issues or Git history, not a chain of state copies. Runtime checkpoints in a production orchestrator are different: they capture executable state and may require transactional transitions and idempotency. This template's Markdown record is a human-reviewable handoff, not an exactly-once guarantee.
