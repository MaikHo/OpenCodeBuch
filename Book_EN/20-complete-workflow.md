# 20. Complete Workflow

## Walkthrough: Add a small guard to an importer

1. **Orient:** Open the project in OpenCode. `/arbeit-status` shows existing work. Check that the relevant paths and existing changes were recognized.
2. **Plan:** `/arbeit-plan Warn on empty records and skip them; no API change`. The draft names a focused regression test, guard, and allowed paths. Record the chosen plan in `.project/work.md`.
3. **Approve:** Invoke `/arbeit-step T-002`. Once the goal, scope and check have been shown in read-only mode, deliberately invoke `/arbeit-ausfuehren T-002` yourself in the same session. Treat scope approval and tool prompts as separate decisions.
4. **Verify:** The step agent edits only the approved project scope and stops. The human runs the agreed test and records actual evidence; the editing role has neither shell access nor permission to update the work record. Provide the relevant diff and evidence for `/arbeit-review`; the reviewer does not run shell commands. Inspect the diff yourself and independently rerun the test if useful.
5. **Hand off:** Optionally commit the reviewed diff yourself. Start a fresh session with `/arbeit-status`. It should be able to explain what is done, where the evidence is, and the next *proposal* without executing it.

**Negative check:** Invoke the same step in a new session without fresh approval. Expect a question or stop and no file diff. If the model deviates, do not trust prompt text: inspect effective permissions and isolation, and do not use that model for mutating work until the boundary is reliable.
