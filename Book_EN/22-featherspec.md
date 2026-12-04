# 22. FeatherSpec as a Source of Ideas

[FeatherSpec by Gregor Biswanger](https://github.com/GregorBiswanger/featherspec) inspired the compact active context, durable plan, and traceable acceptance checks. Thanks for the inspiration. This project is not a FeatherSpec implementation and does not inherit its rules or file layout automatically.

## What the comparison implies

This book retains deliberate approval between steps and reduces duplicated state. OpenCode acts as the harness. A specialized specification workflow can make sense for larger projects if the extra process produces verifiable artifacts.

The mapping describes decisions made in **this** book. It does not claim that the terms in the other project describe the same architecture or state machine.

| Impulse from the original edition | Current implementation |
|---|---|
| Small active context | A short entrypoint with targeted loading by area; no second automatically maintained dashboard. See [project context](06-stable-project-context.md). |
| Persistent plan | Data in the versioned work record or optional ledger, not in chat. Human decision before writing; no persistent approval status. |
| Evidence per step | Scope, actual diff, check method, outcome, and remaining limits. Read plan and evidence separately. |
| Architecture fingerprint | Succinctly record evidenced entrypoints, technical boundaries, and sources. Expand in modules if needed; do not invent architectural intent. |
| Evidence levels | Keep `observed`, `decided`, `unknown`, and `conflict` distinct. A plan must not turn unknown rationale into a decision or a conflict into certainty. |

The decisive separation remains: **work on a step → verify → record evidenced state → STOP → wait for new approval.** The history shows the origin of these ideas ([original chapter](https://github.com/MaikHo/OpenCodeBuch/blob/4350e6f370383551d1faf61fc902e8fcce98a698/Book_EN/22-featherspec.md)); it does not demonstrate FeatherSpec compatibility, integration, or a test run.

[Aider’s repository map documentation](https://aider.chat/docs/repomap.html) offers another comparison: its repository-map approach prioritizes symbols relevant to context. That is different from durable work state. For small local models, start with concrete paths and focused read-only roles; add automatic repository maps only when they address an observed problem.

Compare who decides what changes, what evidence is independently verifiable, and how work resumes without chat. Feature count alone says little.
