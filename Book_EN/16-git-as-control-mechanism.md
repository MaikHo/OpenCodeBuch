# 16. Git as a Control Mechanism

Git makes the baseline, changes, and review inspectable. Before the step, look at `git status --short` and preserve other uncommitted changes. After it, inspect the diff against the relevant baseline; do not accept a formatting flood or accidental secrets.

## Keep diffs small and readable

- Compare changed paths with the approved scope.
- Stop on unexpected changes; never “clean up” with an unattended reset.
- Inspect the diff and test evidence independently of the model report. A commit records a change, not its correctness.
- In this template, integration, commits, pushes, and merges remain user decisions. Project rules express this; technical gates and isolated permissions reinforce it.

Separate branches or worktrees help distinguish parallel changes. They do not automatically isolate shared services, credentials, or directories.
