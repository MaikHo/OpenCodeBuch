# 18. Persistent Work State

Chat may disappear. In the core template, two small files remain authoritative:

| File | Contents |
|---|---|
| `.project/context.md` | Durable, evidenced project facts, constraints, and relevant paths. |
| `.project/work.md` | Current spec and non-goals, steps with IDs and status, allowed scope, checks, actual evidence, blockers, and the next proposal. |

Status does not grant authorization. A next step is a proposal. On resumption, check the working directory and relevant diffs, then state what is already proven and what remains open. An interrupted session can leave edits without recording state; do not silently overwrite or claim completion.

## Add state only when needed

One file is enough for one active line of work. Several independent teams may need separate issues or Git history, not a chain of state copies. Runtime checkpoints in a production orchestrator are different: they capture executable state and may require transactional transitions and idempotency. This template's Markdown record is a human-reviewable handoff, not an exactly-once guarantee.

## Case study: Save the checkpoint before handing work over

When an agent reaches a usage limit, SleepyToken can let a second coding agent resume with the same specification and working copy. In the [reviewed source revision](https://github.com/erkamyaman/sleepytoken/blob/2e3d7b59e1b8be8fc5f92865f36d38d559e045e0/src/night.rs#L693-L773), the task becomes selectable again before the handoff note is written and the Git checkpoint is attempted. A second worker *can* therefore start earlier than intended. This is a source review finding, not the result of our own run.

**In the OpenCode workflow:** Agent A stops work within the approved scope. Save a commit or a verifiable working snapshot, and record its revision, outstanding checks, and next step in the authoritative record. Agent B can take over only once those details agree and the revision and applicable approval have been checked. If the record is incomplete, the step stays blocked. Neither `DONE.md` nor a successful process exit is acceptance. In an asynchronous runner, publishing the artifact reference and making the task claimable must be visible as one transition in the authoritative ledger; the [technical test design](https://github.com/MaikHo/AI-KnowledgeBase/blob/5c491e65e95383ff186b4086c211e923bf182418/wissen/agentic/coding-harness-erinnerung-nachweis-freigabe.md#sleepytoken-erst-den-checkpoint-sichern-dann-den-auftrag-übergeben) explains that boundary. The template does not need a second record or a new runner for this.

## One Work Item or a Backlog?

The work record suffices for a one-file fix. With 20 changing tasks and dependencies, selection becomes a separate problem. Choose **one** authoritative record for the same work item:

| Variant | Use and responsibility |
|---|---|
| Core Markdown: `.project/work.md` | One active line of work, a Git diff and human-reviewed handoff. The standard commands read this record. |
| [Optional JSON task ledger](../Template/examples/task-ledger/README.md) | A person maintains tasks, status, evidence, and steps. A narrow view shows the explicitly selected task; an orphaned selection is reported, not replaced with another task. |
| [Optional AI task administration with SQLite](../Template/examples/task-admin/README.md) | The AI records tasks, maintains status and evidence, and proposes a runnable task. Explicitly select the appropriate OpenCode role; a person authorizes and accepts work through the separate local CLI. SQLite remains authoritative; an optional Markdown projection is only a handoff to the core commands, not a second source of status. |

IDs or external issue links indicate provenance, not another source of status. After interruption, first reconcile the Git diff, target files, and latest evidence with the record. Revisions help reject stale cooperative writes; a transaction cannot roll back a Git diff or external effects. A planned, selected, or proposed step is **not approved**. With SQLite, explicitly selecting `projekt-aufgaben-fortsetzen` in a fresh session only reads the next proposal; it starts nothing.

**Acceptance point:** A fresh process can recover current work, a blocker or open step, and recorded evidence without chat. See the [deterministic 20-task JSON fixture](../maintainer/design-04-tasks.md) and [separate SQLite CLI, native, and real-model evidence](../maintainer/design-15-task-admin.md). None proves distributed synchronization across clones, network drives, or independent Git working copies.

## Migrate an Older Work State

Carry over content, not parallel copies of state. The old active plan contains step goals and checks; `current.yaml`, `activeContext.md`, and `RESUME.md` give clues about the last known state. Historical checkpoints and `CHANGELOG.md` remain in Git as evidence. Reconcile actual state with Git and affected files, not by majority vote among old files.

| Old artifact | Carry forward |
|---|---|
| Specification and active plan | Transfer the goal, non-goals, step ID, allowed paths, and accepted check into the chosen authoritative format. |
| `current.yaml` and `RESUME.md` | Reconcile the last evidenced step, concrete blockers, and next candidate; do not carry over past approval. |
| `activeContext.md`, checkpoints, and `CHANGELOG.md` | Transfer durable facts into `.project/context.md`; retain completed outcomes, affected files, checks, and open risks as evidence with a Git reference. Do not maintain a work buffer as another source of truth. |

`idle` describes a work item with no current activity, not a verified step. Step rows use values such as `planned`, `blocked`, and `verified`. Example: an old checkpoint says “build passed,” but the working diff contains a later change. Preserve the old run with its revision; the check is `not_run` for the new version until rerun. See [verification](19-verification-and-step-completion.md) and [template migration](../Template/docs/MODERNISIERUNG.md).
