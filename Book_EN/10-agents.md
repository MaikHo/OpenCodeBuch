# 10. Agents – Clear Roles and Permissions

Primary agents are roles for ongoing work; subagents isolate a subtask when helpful. They are not an implicit security boundary. A subagent needs independent permission checks and must not derive authorization from delegated task text.

| Role | Purpose |
|---|---|
| `projekt-plan` | Default role. Read project information and propose a spec and plan. |
| `projekt-step` | Work on one approved step; edits require individual decisions, and shell and work-record edits are denied. |
| `projekt-review` | Optional read-only review subagent. Return findings to the caller, not a patch. |

Delegation is deliberately optional. Split roles only when permissions, context, or output genuinely differ. Brief project instructions can capture C# or C++ conventions better than two families of duplicate workflow roles. Do not pin a role to a model unless the task provides evidence for that decision.

**Check:** Use a harmless test file in a disposable repository to confirm that the planning role does not fulfill a write request. Inspect the selection, permissions, and artifacts of the review subagent separately. [Agent metadata](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/agents.mdx) distinguishes, for example, `mode: primary` from `mode: subagent`.

## Explicit Review Is Not Automatic Delegation

OpenCode separates a **user-invoked command** from a **model-facing tool**. In the template, `/arbeit-review` with `subagent: true` starts a child session as `projekt-review` and returns the result to the unchanged primary role. The model cannot invoke another agent using the denied `subagent` tool. The review command therefore needs no general delegation grant. Role-specific rules do not replace checking global settings, deliberate session overrides (which a child may inherit), or trusted host commands.

**Synthetic example:** In a disposable project, create `evidence/change.diff` and `evidence/verification.txt`. Record the reviewed commit, command actually run, exit code, and open verification gaps in the latter. With `/arbeit-review T-001; inspect evidence/change.diff and evidence/verification.txt`, the reviewer assesses the supplied evidence. Sanitize real excerpts before sharing and consider staged, unstaged, and new files separately. The reviewer has no shell to generate its own diff; missing evidence is not a passed test.

**Run evidence:** The [runtime fixture](../maintainer/audit-11-review.md) used the real OpenCode 2.4.4 CLI to check the slash command's backend path, two native file reads, and result delivery. Edit and further model-facing delegation were unavailable in that setup. It did not test a live model or TUI rendering. Review findings do not authorize changes.

## When a Separate Role Earns Its Place

The old code agents could not write `.project/`, while the synchronizer could write only there. The core retains the useful separation, not the synchronization machinery: a person maintains the record, and `projekt-step` cannot edit it. The optional [`projekt-statuspflege` role](../Template/examples/state-writer/README.md) records confirmed evidence only in `.project/work.md` after separate file approval; status and approval remain human decisions. It is not for Ledger mode. Its tested file boundary is a concrete justification for a separate role, unlike differences in writing style or vocabulary alone. The [role matrix](../maintainer/audit-03-agenten.md) also documents losses: the new review has no shell for Git inspection, and domain rubrics are loaded separately.

In [OpenCode v2.4.4](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/agents.mdx), a subagent without its own model inherits the parent session model. Selecting a primary role does not change the selected session model; an explicit model override in a command is a separate setting. Check role selection, tools, artifact visibility, and the actual model separately: none follows automatically from the others.
