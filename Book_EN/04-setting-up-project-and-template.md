# 4. Setting Up the Project and Template

Copy `AGENTS.md`, `opencode.json`, `.opencode/`, and `.project/` deliberately from the [template](../Template/README.md). Merge existing instructions and settings rather than overwriting them. Do not treat an existing `opencode.jsonc` and a new `opencode.json` as competing sources of truth. Examples and provider snippets are not required.

## Migrating from the old layout

1. Preserve the baseline in Git. Merge only verified, durable facts from previous context, architecture, and technology files into `.project/context.md`.
2. Move the active specification, plan, next step, and latest evidence to `.project/work.md`. Retain history in the earlier commit or an archive, but do not continue maintaining several active status files in parallel.
3. Do not blindly copy the old `net-*`/`cpp-*` roles and commands. Preserve reusable domain rules at the smallest appropriate location rather than duplicating technology-specific agents.
4. After inspecting the diff, run the template once in a test repository. The installation and permission checks in [chapter 15](15-governance-and-permissions.md) matter more than a tidy file tree.
