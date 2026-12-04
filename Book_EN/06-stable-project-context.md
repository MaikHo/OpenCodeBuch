# 6. Stable Project Context

Put the project goal, relevant entry points, technical constraints, and sources in `.project/context.md`. Short and evidenced is better than exhaustive and speculative. A compact architectural fingerprint can explain scope and dependencies, but should not become an automatically maintained parallel artifact.

Use four terms for provenance:

- **observed**: visible in source, a build file, or a documented interface.
- **decided**: a decision with evidence, not an inferred motivation.
- **unknown**: the rationale is missing.
- **conflict**: credible sources disagree; name both.

Example: `Importer.cs` calls an adapter (**observed**); why no queue is used remains **unknown**. An ADR may separately establish intent. An architecture change based on an old diagram is not a side effect of a bug fix. Mutable step information belongs in [the work record](18-persistent-work-state.md).
