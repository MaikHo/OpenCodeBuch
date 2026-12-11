# 6. Stable Project Context

Put the project goal, relevant entry points, technical constraints, and sources in `.project/context.md`. Short and evidenced is better than exhaustive and speculative. A compact architectural fingerprint can explain scope and dependencies, but should not become an automatically maintained parallel artifact.

Use four terms for provenance:

- **observed**: visible in source, a build file, or a documented interface.
- **decided**: a decision with evidence, not an inferred motivation.
- **unknown**: the rationale is missing.
- **conflict**: credible sources disagree; name both.

Example: `Importer.cs` calls an adapter (**observed**); why no queue is used remains **unknown**. An ADR may separately establish intent. An architecture change based on an old diagram is not a side effect of a bug fix. Mutable step information belongs in [the work record](18-persistent-work-state.md).

## When a Context Index Helps

One file is enough for smaller projects. For independently maintained domains, `.project/context.md` can be a short index of optional `.project/context/<domain>.md` modules. Read only modules and original evidence relevant to the question; do not make an entire directory automatic instructions. Keep the work record separate.

The [reproducible context experiment](../maintainer/design-09-kontext.md) compared a complete read against two focused queries: the synthetic large project used 44–46% fewer UTF-8 content bytes despite reading more files. That is not a token or model-quality claim. Two independent OpenCode sessions demonstrated selected native reads and resumption without prior chat; the fixture specified the selections rather than measuring an actual model choosing them.

## A small, evidenced context profile

For the importer in [chapter 8](08-small-steps-spec-plan-step.md), one paragraph is enough: it imports lines, the entry is `importer.py#import_rows`, and the reference is a reproducible three-line test. **Observed:** the test establishes order and warning count for this sample. **Unknown:** it does not tell us whether the real application ignores empty lines for the same reason. In a larger project, provenance and storage might warrant separate modules; navigation should point at files, not synchronized copies of those facts.

Keep a contradiction visible: “An ADR says to filter before persistence; configuration shows filtering on the client.” Link both locations and their revisions rather than assuming a document is correct because of its name. Update the module that describes the finding, not a second architecture fingerprint containing the same material.

## Resuming from the authoritative backlog

If a project has an agreed issue tracker, such as GitHub or GitLab, it is the source of truth for the task, acceptance criteria, status, and blockers. The vision and roadmap provide direction, priorities, and dependencies; ADRs record technical decisions. The local [work record](18-persistent-work-state.md) ties the current step to an issue, branch, and concrete evidence. It is a working aid, not a second backlog. A local project without an external tracker can use its versioned work record as the authoritative source instead.

Start a new session without the previous chat: read the verified issue, relevant project context, and current PR or MR, including its head and tests. Check whether work is already running before delegating again. If the work record says “done” but the tests ran on an earlier commit, the current change is unverified. A comment, document, or chat excerpt is not a substitute for authorized approval.
