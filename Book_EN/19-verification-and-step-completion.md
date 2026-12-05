# 19. Verification and Step Completion

“Code written” is not a completion criterion. An **acceptance check** is an observation agreed in advance; **evidence** is the actual observation tied to the state tested. A passing build can show that the compiler accepts the code. It does not show that the requirement is met, all platforms work today, or a specific tool is correctly protected.

## Which State Did I Verify?

The diff is part of the evidence, not just an attachment to the test. Record:

1. **Scope:** Step ID, goal, agreed non-goals, permitted paths, and the relevant acceptance criterion.
2. **Baseline and check:** Starting commit, tested commit or exact working diff, environment, exact command or manual method. Example of provenance: `git rev-parse HEAD` gives the base of the **current** worktree, not necessarily the commit used for a prior check. Inspect `git status --short` and distinguish the working tree, index, and newly added files. `git diff --no-ext-diff -- <path>` shows unstaged changes; `git diff --cached --no-ext-diff -- <path>` shows staged changes. Check untracked files separately. The preview and review roles do not run a shell; the person prepares the required evidence.
3. **Result:** Exit code and decisive output, or concrete observations and the checking party for a manual check. Concise evidence must be traceable. Text written later without a link to the diff is not a recorded run.
4. **Limits:** Skipped cases, untested platforms, blocked dependencies, and residual risks. If the tested diff changes, do not automatically attribute old evidence to the new state.

**Fit for review:** A sanitized diff and a verifiable excerpt provided by a person must say what they support and what they do not. Include relevant hunks and enough context; do not omit failing cases merely to keep the excerpt short. A reviewer who did not run the check marks the evidence as *supplied*, not independently executed. Remove secrets and private data before handing it over; do not send sensitive material to a cloud provider without checking. See [roles and supplied evidence](10-agents.md).

## Four Possible Results

The following records are **synthetic examples**, not claims about tests run in this repository.

| Case | Evidence | Status or decision |
|---|---|---|
| Planned build and relevant behavior check pass | `T-002`, starting commit and tested diff identified; `dotnet build` exits 0; `dotnet test tests/Importer.Tests/Importer.Tests.csproj` exits 0, 14 tests pass; Linux/SDK state recorded | `verified` only for criteria actually met. This does not imply a Windows UI or database check. |
| Relevant check fails | The same test exits 1; expected warning is missing and failure output is supplied. | `failed`. Do not record an unexpected failure as success. |
| Check missing | The test was skipped or manual review of the generated configuration is still due. The tool or platform limitation is recorded. | `not_run` if not executed; `blocked` if a specific prerequisite prevents execution. No evidence of a pass. |
| A person inspects an excerpt | The reviewer compares a named configuration file with referenced expected values and records the result, reviewer name or responsible role, and revision. | Manual evidence for that observation only; it does not replace untested runtime criteria. |

A regression test may intentionally fail before the fix. With the expected, specific failure, it evidences **reproduction before the fix**, not a successful change. Rerun the same regression test after the fix. If some criteria pass and others are missing, record the partial results individually; do not hide a remaining blocker behind a global `verified`. Only a person may accept deliberately limited verification and must record those limits explicitly.

## Check, Hand Off, Stop

The execution agent supplies diff notes and draft evidence; the default role cannot edit the work record directly. A person compares the actual diff with scope and acceptance criteria, enters confirmed evidence in `.project/work.md`, and decides whether to commit, push, or continue. For this Markdown record only, the [optional evidence writer](../Template/examples/state-writer/README.md) can request a separate native edit approval for one entry; it cannot decide completion or maintain the ledger in parallel. This keeps the original plan distinct from completion evidence without copying the same state among plan, checkpoint, resume file, and changelog. A later changelog entry can reference completed work; it does not replace a test result.

If the [optional SQLite task administration](../Template/examples/task-admin/README.md) is authoritative instead, use `projekt-nachweispflege` to record existing evidence. The role reads the task and its revision and records the report against precisely that state or fails on a revision conflict. It does not execute tests or import output from another session. Report the actual result and reference, check both against the diff, and accept the task separately with `human accept`. Do not maintain the SQLite evidence and Markdown record in parallel.

**STOP** after this step. A fresh session checks the authoritative record and Git state; neither a completed step nor a positive review starts anything. [Chapter 15](15-governance-and-permissions.md) distinguishes human completion from native tool permissions. The [runtime acceptance record](../maintainer/runtime-10-evidence.md) is a real example of this evidence discipline: it shows specific API and tool effects in a fixture, not model quality or an OS sandbox.
