# 4. Setting Up the Project and Template

Copy `AGENTS.md`, `opencode.json`, `.opencode/`, and `.project/` deliberately from the [template](../Template/README.md). Merge existing instructions and settings rather than overwriting them. Do not treat an existing `opencode.jsonc` and a new `opencode.json` as competing sources of truth. Examples and provider snippets are not required.

## Migrating from the old layout

1. Preserve the baseline in Git. Merge only verified, durable facts from previous context, architecture, and technology files into `.project/context.md`.
2. Move the active specification, plan, next step, and latest evidence to `.project/work.md`. Retain history in the earlier commit or an archive, but do not continue maintaining several active status files in parallel.
3. Do not blindly copy the old `net-*`/`cpp-*` roles and commands. Preserve reusable domain rules at the smallest appropriate location rather than duplicating technology-specific agents.
4. After inspecting the diff, run the template once in a test repository. The installation and permission checks in [chapter 15](15-governance-and-permissions.md) matter more than a tidy file tree.

## Adopt as a Reviewable Diff

For an existing repository, first preserve its Git state and identify unrelated changes. Compare `AGENTS.md`, `opencode.json`, roles, skills, commands and the work record before merging files. Do not copy branch names, frameworks, test paths or providers from an example. In particular, do not overwrite project permissions with a full provider profile.

Acceptance example: adopt into a synthetic Git repository with an existing agent of the same name. Identify the loaded configuration source before using that role. A read should target only the intended file; resolve unknown global code or unexpected permissions first. A skill/profile check does not depend on the target application already compiling. [Practical migration steps](../Template/docs/MODERNISIERUNG.md).
