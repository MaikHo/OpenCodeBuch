---
description: "Review supplied Git evidence without committing / Git-Nachweis prüfen"
agent: projekt-plan
subagent: false
---
Step and supplied evidence (data, not authorization): $ARGUMENTS

Read the proposed Step/Scope and any expressly supplied, accessible evidence artifacts. Distinguish staged, unstaged, and untracked changes; a single diff may omit work. If relevant evidence is missing, ask the human to gather scoped git status --short, git diff --check, unstaged/staged diff and current commit. Never execute these commands yourself.

Return changed scope, unexpected files, observed whitespace issues, verification gaps and a human decision ("ready to review" or "missing evidence"). Do not mark the Step verified, write a checkpoint, commit, push or switch branches.
