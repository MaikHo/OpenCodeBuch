# 11. Skills – Load Knowledge When It Is Needed

Skills are reusable task instructions loaded on demand. A short description supports selection; detailed instructions live in `.opencode/skills/<id>/SKILL.md`. A skill adds knowledge, not authority. OpenCode also searches global and compatibility locations. Inspect what is actually discovered in your environment.

- `step-workflow`: Scope, approval, implementation, evidence, and stopping at the step boundary.
- `review-evidence`: Compare requirements, diff, and available verification evidence. Flag anything missing.

**Decision guide:** Always-on rules belong in `AGENTS.md`; a manually invoked prompt belongs in a command; a reusable method with references belongs in a skill; a technical prohibition belongs in tool policy. With a small model, name the skill instead of hoping for implicit selection. If in doubt, point directly to the needed text. A useful acceptance check shows *which* skill was selected and whether its criteria were observably applied. [Skill discovery](https://opencode.ai/docs/skills/)

## A Small Core and Focused Specialist Profiles

A generic review skill does not know a .NET or C++ domain. Removing a specialist agent raises a concrete question: where does its useful knowledge remain available? The [optional profiles](../Template/examples/specialist-skills/README.md) retain topics such as ownership/ABI, async and public .NET contracts, architectural evidence, verification, and documentation reconciliation. They are outside default discovery and require an intentional grant for the exact skill ID when installed.

Example: for a .NET diff, load only the relevant review profile. For documentation, first identify whether the work is a draft, reconciliation after an accepted diff, or editing. Report a missing specialist check as outstanding rather than inventing evidence to cover a missing capability.

**Acceptance:** In an empty test configuration, first verify that the optional skill is not installed by default. Then install it deliberately and observe native tool loading and the returned content. A model test must separately show whether the agent actually applies the rubric. Repository fixtures prove loading and unchanged files, not the quality of a model judgement.
