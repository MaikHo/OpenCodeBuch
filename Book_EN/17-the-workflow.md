# 17. The Workflow as a Whole

The normal flow is **read → plan → explicit approval → one step → verify → persist state → STOP**. For larger tasks, `/arbeit-plan` produces a draft; a person confirms the goal and scope, and records or authorizes recording the confirmed text. A stored plan is not implementation approval.

- **Small fix:** Record just one short step with allowed paths and a check in the work record; no separate planning bureaucracy is required. When using the template execution role, still preview and approve the step.
- **Larger task:** Keep the spec and steps in `.project/work.md`. Approve again per session and step. Use a separate reviewer only if helpful.
- **Resume:** Begin a new session with `/arbeit-status`. Check paths and actual Git state against the work record. Confirm earlier proposals afresh.
- **Blockage:** Mark incomplete checks, conflicts, or scope expansion. Do not invent completion or run a chain of steps.

If a task does not fit a small goal with a verifiable result, split the task rather than making the command more complex.

## Step approval and tool access

```mermaid
flowchart TD
    A["Read and preview one step"] --> B{"Does the person approve this step?"}
    B -->|No| X["Stay read-only and clarify the proposal"]
    B -->|Yes| C["Person deliberately selects the execution role"]
    C --> D{"Does the tool request fit and have separate approval?"}
    D -->|No| X
    D -->|Yes| E["Work on this step only"]
    E --> F{"Is the agreed check evidenced?"}
    F -->|No or failed| G["Keep open or record the blocker"]
    F -->|Yes| H["Person records the result and evidence"]
    G --> I["STOP: no automatic next step"]
    H --> I
```

Approving a step and approving a native tool request are separate decisions. The table below describes the same flow without the diagram.

## Resuming in a new session

```mermaid
sequenceDiagram
    participant M as Person
    participant L as Read-only role
    participant G as Git
    participant A as Authoritative work record
    M->>L: Start a new session with a status check
    L->>G: Check the actual state
    L->>A: Read the last step and verification evidence
    L-->>M: Show differences and propose the next step
    alt Evidence missing, check failed, or effect unclear
        M->>M: Verify or resolve the blocker first
    else Evidence and scope match
        M->>M: Make a fresh decision on one next step
    end
    Note over M,L: Nothing starts automatically
```

In brief: start with `/arbeit-status`, reconcile Git with the authoritative work record, resolve missing evidence or an uncertain effect first, then make a fresh decision for one step. The core workflow uses `.project/work.md`; with the optional SQLite ledger, Markdown is a projection only.

## Separate States Along the Workflow

| State | Authoritative evidence | Next human decision |
|---|---|---|
| Draft | Scope, acceptance and planned check in a read-only proposal. | Accept or revise the plan. |
| Planned | Accepted work, stable step IDs and permitted paths. | Preview a specific step read-only, then deliberately release it. |
| In progress | The individual request shows affected paths; Git shows the actual diff. | Allow the matching access once or reject it. |
| Ready for review | Diff and the actual check, or an explicit missing check. | Record the evidence, request a correction, or leave it open. |
| STOP | Interaction ended; no follow-up step is automatically approved. | Select the read-only role or open a new session. |

If scope expands, do not continue on a past approval. New requirements change the plan. With multiple tasks, the optional ledger shows the selected state and next possibility; it grants no approval and starts no execution.

## Operation Without Hidden Transitions

The earlier workflow exposed start, status, and completion through separate commands. The distinction still matters although fewer state files are synchronized: `/arbeit-step` **shows** one stored step with its evidenced criteria, `/arbeit-ausfuehren` **selects** the execution role following a human decision in the intended workflow, and `/arbeit-status` **reads** the current record. The record remains inspectable; no command counts as approval of the next step. [Chapter 15](15-governance-and-permissions.md) describes the separate native tool request, and [Chapter 20](20-complete-workflow.md) walks through the whole flow.
