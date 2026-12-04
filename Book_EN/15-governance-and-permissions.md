# 15. Governance and Permissions

There are two approval layers: **people approve scope**; **the runtime decides per tool and resource**. A tool prompt to write one file does not authorize an architectural change. “Show status” does not authorize a commit, push, or subsequent step.

## Native V2 rules

[V2 permissions](https://opencode.ai/docs/permissions/) are an ordered array of `{action, resource, effect}` rules. The last match wins; put specific exceptions after broad rules. Do not copy V1 examples with `permission`, `bash`, and `task` as a V2 reference. In V2, use `permissions`, `shell`, and `subagent`. Where an operation covers multiple resources, one denial can deny the whole operation. Glob and grep resources are search patterns, not secure path boundaries.

Example for an isolated review profile (excerpt, **not** a complete security policy):

```json
{
  "permissions": [
    { "action": "edit", "resource": "*", "effect": "deny" },
    { "action": "shell", "resource": "*", "effect": "deny" },
    { "action": "subagent", "resource": "*", "effect": "deny" }
  ]
}
```

OpenCode permissions are not an OS sandbox. Shell patterns do not replace isolation: processes, tests, dependencies, plugins, servers, and foreign instructions extend the trust boundary. For sensitive jobs use a separate checkout, minimal OS privileges, no production credentials, and controlled network access. Machine-wide restrictions also belong in [managed policies](https://opencode.ai/docs/policies/) or in the OS.

## Acceptance checks before use

In a disposable project, check that planning can read; a write request does not change a dummy file; a step does not start without intent approval; an approved write is handled by the effective tool policy; and the workflow stops after one step. Do not infer cloud or headless behavior from an interactive smoke test on another runtime.
