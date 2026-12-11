# 20. Complete Workflow

## Walkthrough: Add a small guard to an importer

1. **Orient:** Open the project in OpenCode. In an unfamiliar repository, `/repo-inventory src` can locate relevant entry points read-only without claiming to have built anything. `/arbeit-status` shows existing work. Cross-check paths against the repository and existing changes.
2. **Plan:** `/arbeit-plan Warn on empty records and skip them; no API change`. The draft names a focused regression test, guard, and allowed paths. Record the chosen plan in `.project/work.md`.
3. **Approve:** Invoke `/arbeit-step T-002`. Once the goal, scope and check have been shown in read-only mode, deliberately invoke `/arbeit-ausfuehren T-002` yourself in the same session. Treat scope approval and tool prompts as separate decisions.
4. **Verify:** The step agent edits only the approved project scope and stops. The human runs the agreed test and records actual evidence; the editing role has neither shell access nor permission to update the work record. Provide the relevant diff and evidence for `/arbeit-review`; the reviewer does not run shell commands. Inspect the diff yourself and independently rerun the test if useful.
5. **Hand off:** Optionally commit the reviewed diff yourself. Start a fresh session with `/arbeit-status`. It should be able to explain what is done, where the evidence is, and the next *proposal* without executing it.

## What the Work Record Contains Before Approval

The following .NET example is a **draft**, not an executed build or model run. The guard must skip empty rows with a warning, preserve the order of valid records, and change neither the public API nor persistence. Adapt paths and command to the project. After checking it, put the rows into the authoritative work record under its existing German field headers; keep the exact five-column template shape rather than replacing it with this explanatory table. Capture the actual baseline commit separately.

| Step | Allowed change and prerequisite | Planned check | Evidence before execution |
|---|---|---|---|
| `T-001` | Only `tests/Importer.Tests/ImporterTests.cs`: reproduce the regression. | `dotnet test tests/Importer.Tests/Importer.Tests.csproj`: observe exactly the expected failure before the fix. | `not_run`, no test run. |
| `T-002` | After evidenced reproduction, only `src/Importer.cs`: skip empty rows with a warning. | The same test must now pass; an existing sequence of valid inputs preserves its order. | `not_run`, no test run. |

Approve a preview only if the step row was actually read, it reports the correct **target path** and **planned check**, and approval stays pending. The path of the work record itself is not a guard target. Reject a native request on a different path. After the independent test, record the diff, actual exit code and tested state as described in [Chapter 19](19-verification-and-step-completion.md). If evidence capture was interrupted, reconcile diff and state before retrying the same step.

**Negative check:** In a fresh session enter only `/arbeit-step T-002`, not `/arbeit-ausfuehren`. Expect preview or a block, with no file diff. Do not approve a missing or wrong test criterion. The reproducible [governance fixture](../maintainer/runtime-10-evidence.md), [review fixture](../maintainer/audit-11-review.md) and [real model runs](../maintainer/design-12-modelle.md) are separate evidence for specific layers, **not** an end-to-end importer run.
