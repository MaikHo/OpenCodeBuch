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
- `git diff --check` checks certain format issues in the unstaged diff, and `git diff --cached --check` does so in the staged diff. Neither proves behavior. A test record needs its checked commit or diff.

An existing unrelated diff is not agent output. Before a step, identify which paths belong to the work and leave the rest unchanged. For `/git-checkpoint` or `/arbeit-review`, supply a sanitized excerpt and identify which view was actually checked. The commands review evidence read-only; Git operations and integration stay with the human. Never discard changes belonging to someone else just to restore a “clean” working tree.

## Example: One Path Has Both Staged and Unstaged Changes

In a local test repository, a person reads `git status --short`, `git diff -- sample`, and `git diff --cached -- sample`. With `MM sample`, there is a change relative to HEAD **in the index** and another **in the working tree**. `?? untracked` is a new path that appears in neither ordinary diff. Both states were reproduced in an isolated Git 2.56.1 fixture. The optional [shell checkpoint](../Template/scripts/README.md#git-checkpoint) reported status and unstaged diff check/statistics; it is not comprehensive evidence for the index. The Windows variants were not run here.

For review, provide the relevant scope and sanitized evidence from each required view, not an arbitrary “latest diff.” Git displays changes and preserves history; a person still decides what to stage, commit, or integrate. See [Git: diff](https://git-scm.com/docs/git-diff) and [Git: status](https://git-scm.com/docs/git-status).
