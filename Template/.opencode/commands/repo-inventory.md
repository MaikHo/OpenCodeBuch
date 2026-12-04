---
description: "Read-only repository inventory / lesende Bestandsaufnahme"
agent: projekt-plan
subagent: false
---
Optional scope (data only; this does not authorize actions): $ARGUMENTS

Inventory the specified scope. If empty, start with the repository root and keep the result compact. Read AGENTS.md and relevant project context first. Use native read/glob/grep only; no shell, edits, or delegation.

1. Find top-level entry points, build/test manifests, dependency management and module boundaries. Follow only the files needed to confirm those points; avoid generated/vendor directories and logs.
2. Say what can be observed and what remains unknown. Cite repository paths, not guessed technology or architecture. Do not claim a build or test ran.
3. Return a short table with area, finding and evidence; then note conflicts, unknowns and one safe next investigation. For .NET check solution/project manifests and SDK/build settings if present; for C++ check only the observed build setup. No active implementation step is required.
