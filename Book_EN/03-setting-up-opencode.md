# 3. Setting Up OpenCode

1. Check the [release artifacts](https://github.com/anomalyco/opencode/releases/tag/v2.4.4) or [installation guide](https://opencode.ai/docs/). Use `opencode --version` to confirm that V2 actually starts.
2. Install the project files in a disposable repository. Back up existing global V1 configuration: according to the [migration guide](https://opencode.ai/docs/migrate-v1/), V1 and V2 share configuration locations. Do not point V1 at native V2 files.
3. Start `opencode` from the project. Choose a model, verify that `projekt-plan` is active, and try `/arbeit-status`.
4. Start a new session in that directory. Check that it reconstructs the state from `.project/work.md` rather than old chat.

## Where configuration belongs

Project `opencode.json` holds rules that should be visible to collaborators. Personal provider and model selections belong in personal settings; managed rules have higher precedence. OpenCode combines several sources. Versioning the project is necessary but does not guarantee identical behavior on every machine. Test the **effective** configuration. See [configuration precedence](https://opencode.ai/docs/config/).
