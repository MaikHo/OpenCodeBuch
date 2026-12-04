# 11. Skills – Load Knowledge When It Is Needed

Skills are reusable task instructions loaded on demand. A short description supports selection; detailed instructions live in `.opencode/skills/<id>/SKILL.md`. A skill adds knowledge, not authority. OpenCode also searches global and compatibility locations. Inspect what is actually discovered in your environment.

- `step-workflow`: Scope, approval, implementation, evidence, and stopping at the step boundary.
- `review-evidence`: Compare requirements, diff, and available verification evidence. Flag anything missing.

**Decision guide:** Always-on rules belong in `AGENTS.md`; a manually invoked prompt belongs in a command; a reusable method with references belongs in a skill; a technical prohibition belongs in tool policy. With a small model, name the skill instead of hoping for implicit selection. If in doubt, point directly to the needed text. A useful acceptance check shows *which* skill was selected and whether its criteria were observably applied. [Skill discovery](https://opencode.ai/docs/skills/)
