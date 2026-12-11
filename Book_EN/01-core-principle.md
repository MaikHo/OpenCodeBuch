# 1. The Core Principle

**Goal → evidence → read-only preview → approval → one step → human verification evidence → STOP.** A useful agent can explain the change, the affected paths, and how to recognize a correct result. A person decides whether that change should happen now.

**The foundation is a task that makes sense in its domain:** establish the goal, representative inputs, boundaries, and an observable acceptance criterion before implementation. The agent may gather existing evidence and propose a plan. If a missing rule changes the outcome, it asks a specific question instead of inventing an answer. The user need not choose a parser or model, but domain expertise must be available to decide binding rules and judge the result. A green build does not replace that review.

## What approval covers

Approval is for the named step **in the current session**, not the entire plan. In this template, `/arbeit-step T-003` is a read-only preview. Only after comparing that preview does the human start the approval of intent with `/arbeit-ausfuehren T-003`. A stored step status, direct selection of the execution role, or an earlier model’s claim is not enough. Individual tool prompts remain separate decisions: reject a surprising file path even after approving the step.

Approving T-003 does not mean starting T-004 afterward. A human verifies and records the observed state. After an interruption, conflict, or scope change, compare the diff and record first; do not silently reset or reuse old approval. This template uses instructions and tool permissions for the procedure, not a tamper-proof authorization authority.

## When a short process is enough

A tiny, easily verified fix does not require an elaborate plan. A goal, allowed paths, one check, and one step in [the work record](18-persistent-work-state.md) are enough. The short path still needs a preview and approval; it does not bypass the work record. Architectural decisions and evidence must not live solely in chat.
