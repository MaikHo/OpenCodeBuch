# 17. The Workflow as a Whole

The normal flow is **read → plan → explicit approval → one step → verify → persist state → STOP**. For larger tasks, `/arbeit-plan` produces a draft; a person confirms the goal and scope, and records or authorizes recording the confirmed text. A stored plan is not implementation approval.

- **Small fix:** Record just one short step with allowed paths and a check in the work record; no separate planning bureaucracy is required. When using the template execution role, still preview and approve the step.
- **Larger task:** Keep the spec and steps in `.project/work.md`. Approve again per session and step. Use a separate reviewer only if helpful.
- **Resume:** Begin a new session with `/arbeit-status`. Check paths and actual Git state against the work record. Confirm earlier proposals afresh.
- **Blockage:** Mark incomplete checks, conflicts, or scope expansion. Do not invent completion or run a chain of steps.

If a task does not fit a small goal with a verifiable result, split the task rather than making the command more complex.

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
