# 3. Setting Up OpenCode

1. Check the [release artifacts](https://github.com/anomalyco/opencode/releases/tag/v2.4.4) or [installation guide](https://opencode.ai/docs/). Use `opencode --version` to confirm that V2 actually starts.
2. Install the project files in a disposable repository. Back up existing global V1 configuration: according to the [migration guide](https://opencode.ai/docs/migrate-v1/), V1 and V2 share configuration locations. Do not point V1 at native V2 files.
3. Start `opencode` from the project. Choose a model, verify that `projekt-plan` is active, and try `/arbeit-status`.
4. Start a new session in that directory. Check that it reconstructs the state from `.project/work.md` rather than old chat.

## Where configuration belongs

Project `opencode.json` holds rules that should be visible to collaborators. Personal provider and model selections belong in personal settings; managed rules have higher precedence. OpenCode combines several sources. Versioning the project is necessary but does not guarantee identical behavior on every machine. Test the **effective** configuration. See [configuration precedence](https://opencode.ai/docs/config/).

## Installation Is Not Configuration

If the reported version is not the expected client, first check for another installation on the search path. Both V1 and V2 call their CLI `opencode`, but their native configuration shapes and plugin contracts differ. Do not migrate provider access and project permissions together: first verify an isolated installation with a disposable project, then compare your configuration layers deliberately.

V2 configuration comes from personal, project and potentially managed sources. A repository file alone neither proves an effective deny nor proves that the user profile lacks external integrations. `opencode debug config` shows participating configuration sources and `opencode debug agents` shows resolved roles. Inspect locally; do not publish secrets or private paths from those outputs. Then test the role, command and one allowed, harmless read. Sources: [V2 configuration](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/config.mdx), [V1 migration](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/migrate-v1.mdx).

### When setup produces a different result

| Observation | Next step |
|---|---|
| `opencode --version` reports a different version | Find which binary your terminal launches before changing project permissions. |
| `/models` stays empty | Test the provider independently. Check local discovery before silently switching to a cloud provider. |
| `/arbeit-status` is missing or selects an unexpected role | Check the working directory, command filename, and loaded project configuration; do not hide the problem behind a global copy. |
| A fresh session lacks the latest state | Compare the work record with actual Git state; an old chat is at most a hint. |

A read-only check does not attest to an approved write path. Verify the interactive procedure separately as in [chapter 15](15-governance-and-permissions.md).
