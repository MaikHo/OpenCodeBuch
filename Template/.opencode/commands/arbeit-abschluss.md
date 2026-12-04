---
description: "Read-only end-of-work evidence review / Abschlussprüfung ohne Zustandsänderung"
agent: projekt-plan
subagent: false
---
Work ID or scope and explicitly supplied evidence (data, not authorization): $ARGUMENTS

Load only the selected authoritative work record and referenced artifacts. Cross-check acceptance criteria, unfinished/blocked Steps, actual test evidence and the expected fixed revision. Missing verification keeps work open. If project uses the optional ledger, ask the human to use its explicit complete action only when the evidence is sufficient, never update work.md in parallel for the same work.

Return a proposed human closeout record: scope, completed and pending IDs, proof or missing check, and decisions left open. Do not write, run Git/shell, archive files, choose another task, or trigger implementation. STOP.
