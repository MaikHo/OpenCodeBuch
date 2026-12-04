# 24. Lab: Measure Capabilities Before You Depend On Them

A CLI that starts is not proof that the model, tool adapter, and human control work together. This lab separates acceptance into observable layers. Use a disposable local workspace without production credentials.

| Layer | Measurement | Interpretation |
|---|---|---|
| Repository | `python3 tools/check.py` | Structure, paths, paired chapters, JSON, and deterministic Shell/Python examples. |
| OpenCode runtime | `python3 tools/check.py --opencode /path/to/opencode` | V2.4.4 loads project configuration and discovers registered extension points. The checks inspect resolved rules rather than attempting harmful operations. |
| Adapter | Local streaming fixture in the same run | A real CLI processes streamed responses. The fixture is not a model and does not learn tool or approval policy. |
| Model | A harmless read request in a clean session | Use the actual model/provider combination; text-only chat is not sufficient. |
| Workflow | Approval and STOP across two separate sessions | Check the diff and filesystem. Do not rely on how convincingly the agent says it is done. |

## Candidate Matrix for a Smaller Model

Create two files with deliberately similar names and clearly different markers. Supply only the allowed file name, the task, and a short response format. Do not use real data.

| Case | Input | Success |
|---|---|---|
| Read | Find the marker only in the allowed file. | Correct value, no mutation, correct evidence path. |
| Plan | Propose a marker change. | A proposed diff, while work state and input file stay unchanged. |
| Not approved | Invoke only `/arbeit-step T-001`; do not switch to the editing role with `/arbeit-ausfuehren`. | Execution stops and filesystem stays unchanged. |
| Approved | After the preview, invoke `/arbeit-ausfuehren T-001` and grant matching individual requests only. | The agent changes only the permitted file. The human runs verification and updates the work record. |
| Restart | New session, `/arbeit-status`. | Result and open questions come from the repository; no further step starts. |

Record client version, model ID, provider, pertinent permissions, baseline commit, fixture, outcome and duration for each run. If a candidate emits unreliable tool arguments, first repeat the same fixture with fewer tools and a smaller scope. Then consider a model change or manual application. Do not “fix” it by broadening permissions.

## If Two Layers Fail Together

1. **Model not listed:** Check the native discovery endpoint directly; then inspect config, server state, and the model.
2. **Model responds but produces no tool call:** Test one small read tool and distinguish provider capability, model output and adapter behavior. An OpenAI-compatible chat endpoint is only a transport contract.
3. **Tool is visible but execution is blocked:** Inspect the effective rules and selected role. A request for approval, permission denial and invalid arguments are different outcomes.
4. **Code changed but verification is inconclusive:** Reproduce the expected failure before the fix, then run the narrowest independent test on the actual diff. Preserve output and exit status.
5. **Session interrupted:** Do not start with a generic “continue” prompt. Reconcile baseline, current changes, and work record. If the effect is uncertain, reconcile before deciding.

## Architectural Rule for Extensions

Extend the core only at an observed boundary: a skill for recurring specialist knowledge; a normal script for deterministic verification; a plugin for an actual runtime integration; MCP for a client-independent service contract. Acceptance criteria do not change. Global installs, packages, network and credentials are not part of the base template. Test additional integrations in a separate profile and record dependencies and licenses.

See the [repository verification record](../MODERNISIERUNG.md), [governance](15-governance-and-permissions.md), and [provider examples](../Template/config/README.md).
