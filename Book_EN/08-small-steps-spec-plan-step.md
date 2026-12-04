# 8. Small Steps: Spec → Plan → Step

A **spec** defines what will be observably different and what must stay unchanged. A **plan** decomposes that goal into verifiable work. A **step** has one bounded scope and an explicit acceptance check. For larger tasks, keep all three levels in the work record; a read-only role may propose a plan, but people decide what becomes durable state.

### Example: an importer

- **Spec:** Warn on empty records and skip them; keep the order of valid records. No public API or database changes.
- **T-001:** Isolate a representative test case. Acceptance: reproduce the expected failure before fixing it.
- **T-002:** Add a guard. Acceptance: new and existing importer tests pass.
- **T-003:** Update user guidance if the behavior is externally visible.

Approval for T-002 does not permit rewriting tests to accommodate an incorrect fix or starting T-003. If acceptance requires new dependencies or different scope, stop and get a decision on the plan.
