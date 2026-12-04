# 16. Git as a Control Mechanism

Git makes the baseline, changes, and review inspectable. Before the step, look at `git status --short` and preserve other uncommitted changes. After it, inspect the diff against the relevant baseline; do not accept a formatting flood or accidental secrets.

## Keep diffs small and readable

- Compare changed paths with the approved scope.
- Stop on unexpected changes; never “clean up” with an unattended reset.
- Inspect the diff and test evidence independently of the model report. A commit records a change, not its correctness.
- In this template, integration, commits, pushes, and merges remain user decisions. Project rules express this; technical gates and isolated permissions reinforce it.

Separate branches or worktrees help distinguish parallel changes. They do not automatically isolate shared services, credentials, or directories.

## Three Git Views for a Reliable Checkpoint

- `git status --short` also shows newly untracked files.
- `git diff` and `git diff --cached` answer different questions about the working tree and the index. Neither substitutes for the other.
- `git diff --check` checks certain patch-format problems, not behavior. A test record needs its checked commit or diff.

An existing unrelated diff is not agent output. Before a step, identify which paths belong to the work and leave the rest unchanged. For `/git-checkpoint` or `/arbeit-review`, supply a sanitized excerpt and identify which view was actually checked. The commands review evidence read-only; Git operations and integration stay with the human. Never discard changes belonging to someone else just to restore a “clean” working tree.
