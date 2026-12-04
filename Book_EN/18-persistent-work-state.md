# 18. Persistent Work State

Chat may disappear. Two small files remain authoritative:

| File | Contents |
|---|---|
| `.project/context.md` | Durable, evidenced project facts, constraints, and relevant paths. |
| `.project/work.md` | Current spec and non-goals, steps with IDs and status, allowed scope, checks, actual evidence, blockers, and the next proposal. |

Status does not grant authorization. A next step is a proposal. On resumption, check the working directory and relevant diffs, then state what is already proven and what remains open. An interrupted session can leave edits without recording state; do not silently overwrite or claim completion.

## Add state only when needed

One file is enough for one active line of work. Several independent teams may need separate issues or Git history, not a chain of state copies. Runtime checkpoints in a production orchestrator are different: they capture executable state and may require transactional transitions and idempotency. This template's Markdown record is a human-reviewable handoff, not an exactly-once guarantee.

## One Work Item or a Backlog?

The work record suffices for a one-file fix. In a project with 20 changing tasks and dependencies, selection becomes a separate problem. The [optional ledger](../Template/examples/task-ledger/README.md) keeps each task's status, evidence and steps in one authoritative file and produces a narrow view of the explicitly selected task. Do not update both files for the same work item. IDs and links to external tickets identify provenance, not another source of status.

After interruption, first check whether the Git diff, target files and latest evidence agree with the selected task. The human-operated ledger's revision guards against stale cooperative writes; it does not detect whether an external tool already caused an effect. A planned or selected step is **not approved**. Unresolved selection is reported, not silently replaced by the “best” next task.

**Acceptance point:** A fresh process reconstructs selected work, any blocker or open step, and recorded evidence. The [20-task fixture](../maintainer/design-04-tasks.md) demonstrates this deterministically; it is not a model test or a guarantee for concurrent Git or network-drive writers.

## Migrate an Older Work State

Carry over content, not parallel copies of state. The old active plan contains step goals and checks; `current.yaml`, `activeContext.md`, and `RESUME.md` give clues about the last known state. Historical checkpoints and `CHANGELOG.md` remain in Git as evidence. Reconcile actual state with Git and affected files, not by majority vote among old files.

| Old artifact | Carry forward |
|---|---|
| Specification and active plan | Transfer the goal, non-goals, step ID, allowed paths, and accepted check into the authoritative record or ledger. |
| `current.yaml` and `RESUME.md` | Reconcile the last evidenced step, concrete blockers, and next candidate; do not carry over past approval. |
| `activeContext.md`, checkpoints, and `CHANGELOG.md` | Transfer durable facts into `.project/context.md`; retain completed outcomes, affected files, checks, and open risks as evidence with a Git reference. Do not maintain a work buffer as another source of truth. |

`idle` describes a work item with no current activity, not a verified step. Step rows use values such as `planned`, `blocked`, and `verified`. Example: an old checkpoint says “build passed,” but the working diff contains a later change. Preserve the old run with its revision; the check is `not_run` for the new version until rerun. See [verification](19-verification-and-step-completion.md) and [template migration](../Template/docs/MODERNISIERUNG.md).
