# 10. Agents – Clear Roles and Permissions

Primary agents are roles for ongoing work; subagents isolate a subtask when helpful. They are not an implicit security boundary. A subagent needs independent permission checks and must not derive authorization from delegated task text.

| Role | Purpose |
|---|---|
| `projekt-plan` | Default role. Read project information and propose a spec and plan. |
| `projekt-step` | Work on one approved step and verify it; do not blanket-allow mutating tools. |
| `projekt-review` | Optional read-only review subagent. Return findings to the caller, not a patch. |

Delegation is deliberately optional. Split roles only when permissions, context, or output genuinely differ. Brief project instructions can capture C# or C++ conventions better than two families of duplicate workflow roles. Do not pin a role to a model unless the task provides evidence for that decision.

**Check:** Use a harmless test file in a disposable repository to confirm that the planning role does not fulfill a write request. Inspect the selection, permissions, and artifacts of the review subagent separately. [Agent metadata](https://opencode.ai/docs/agents/) distinguishes, for example, `mode: primary` from `mode: subagent`.
