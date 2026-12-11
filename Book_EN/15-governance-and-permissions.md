# 15. Governance and Permissions

A plan does not authorize implementation. A saved next step, a passing test, or a confirmation from an old session does not authorize it either. The specification and plan describe **what** may change; a person decides **whether and when** to start that one step.

| Boundary | Responsibility | Not guaranteed |
|---|---|---|
| `AGENTS.md`, roles, and skills | Readable work rules: check scope, ask when needed, substantiate results, STOP. | That a model follows those rules reliably. |
| OpenCode permissions | Effective allow, ask, or deny for a tool and the resources checked. | That the approved call is correct for the task or that every effect is predictable. |
| OS and infrastructure | Filesystem and network isolation, minimal privileges, no production credentials. | That authorized changes are wanted. |
| Git and hosting | Diff, history, protected target branch, independent integration. | Control of every tool side effect in the working directory. |

## Intent Scope and Native Per-operation Approval

1. **Preview:** `/arbeit-step T-001` selects `projekt-plan`. The work record supplies the goal, permitted paths, non-goals, and planned verification. Do not approve a conflict or incomplete criterion. Preview itself has no write access.
2. **Execution:** Following a matching preview, the person enters `/arbeit-ausfuehren T-001` in the same session. The native command switches to `projekt-step`. This authorizes intent for one step, **not** arbitrary operations. The role may propose edits; native write requests require a separate decision.
3. **Tool request:** If T-001 authorizes only `src/Importer.cs`, approve just the intended operation on that file. Reject a call targeting `src/BatchWriter.cs` and revise the plan if necessary. A blanket persistent approval does not replace this check. Check every path in a multi-resource request: a single effective `deny` blocks the operation; without a `deny`, any effective `ask` triggers a prompt.
4. **Handoff:** The default execution role cannot use the shell or edit the work record directly. A person reviews diff and evidence, runs independent checks where needed, and enters only observed results in `.project/work.md`. Commit, push, deletion, reset, and integration are not implied by this workflow. Deliberately return to read-only work via `/arbeit-status` or a fresh session.

**Design limit:** OpenCode does not parse the work record as a dynamic path allowlist. The [runtime check](../maintainer/runtime-10-evidence.md) showed that entering `/arbeit-ausfuehren` directly without a preview can technically select the write role and produce a tool request. Do not approve it. A matching prior preview and **STOP** are work rules; the end of a model response does not automatically reset the role.

## Reading Native V2 Rules

[OpenCode v2.4.4](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/permissions.mdx) evaluates `permissions` as ordered rules with `action`, `resource`, and `effect`. The last match wins: broad rule first, then deliberate exceptions. `deny` rejects, `ask` prompts, and `allow` proceeds without that prompt. Role rules are evaluated after shared rules; inspect effective global configuration, saved approvals, and session overrides as well. Do not copy examples with legacy V1 `permission`, `bash`, and `task` as native V2 syntax; the names here are `permissions`, `shell`, and `subagent`.

Short ordering example, **not a substitute for the full template configuration**:

```json
{
  "permissions": [
    { "action": "edit", "resource": "*", "effect": "ask" },
    { "action": "edit", "resource": ".project/**", "effect": "deny" },
    { "action": "shell", "resource": "*", "effect": "deny" }
  ]
}
```

Three implications:

- **A tool name is not always its permission action.** In the V2 version tested, the bundled `opencode_worktree_remove` belongs to `edit`, not `shell`. The template explicitly disables `opencode.tools` and does not enable project automations. In the standard profile tested, `edit` and `write` were still available with approval; shell and worktree mutation tools were absent.
- **Tool denial tells you nothing about every host command.** `/arbeit-review` is a deliberately invoked native command even though the model cannot use the `subagent` tool. External commands and plugins are separate trust boundaries. Command shell interpolation runs before the agent prompt; template bodies define no such blocks. Submit third-party text as an ordinary message, not as slash input, because OpenCode v2.4.4 also processes appended arguments before constructing the agent prompt. See [roles and review](10-agents.md).
- **File rules are not a complete secrets boundary.** Direct reads of the synthetic `.env` and a test path outside the project were denied; this does not prove that every search tool, path, or future extension behaves the same way. `glob` and `grep` use search patterns. Do not use real secrets as test data; constrain read and provider access deliberately.

## What Acceptance Actually Shows

The [native fixture](../maintainer/runtime-10-evidence.md) uses the real CLI and a deterministic test server. It distinguishes an unavailable tool, a natively denied path, a pending request, a once-approved operation, and a human-rejected operation. The original PR preview offered write and shell tools; the updated preview did not in the test. Model compliance, TUI display, arbitrary overrides, OS sandboxing, and remote protections were not tested. Reproduce isolated cases in the intended profile and test model behavior separately; see [technical acceptance](24-lab-and-technical-acceptance.md).

The optionally tested [evidence role](../Template/examples/state-writer/README.md) offers an alternative to manual evidence entry for exactly `.project/work.md`, not to human closeout decisions. It is not active by default. The native path boundary does not protect individual Markdown lines; one-time approval and human review remain necessary.
