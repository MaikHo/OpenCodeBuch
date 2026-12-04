# 17. The Workflow as a Whole

The normal flow is **read → plan → explicit approval → one step → verify → persist state → STOP**. For larger tasks, `/arbeit-plan` produces a draft; a person confirms the goal and scope, and records or authorizes recording the confirmed text. A stored plan is not implementation approval.

- **Small fix:** Agree on one short step, scope, and check in the session; record evidence in the work file when needed.
- **Larger task:** Keep the spec and steps in `.project/work.md`. Approve again per session and step. Use a separate reviewer only if helpful.
- **Resume:** Begin a new session with `/arbeit-status`. Check paths and actual Git state against the work record. Confirm earlier proposals afresh.
- **Blockage:** Mark incomplete checks, conflicts, or scope expansion. Do not invent completion or run a chain of steps.

If a task does not fit a small goal with a verifiable result, split the task rather than making the command more complex.
