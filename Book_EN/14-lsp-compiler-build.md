# 14. LSP, Compiler and Build Are Not the Same Thing

| Signal | Detects | Does not prove |
|---|---|---|
| LSP / editor | Symbols, workspace diagnostics, navigation. | A clean build on the target platform. |
| Compiler / build | Syntax, types, and the configured build pipeline for that target. | Component behavior, platform integration, domain correctness. |
| Tests | Executed expectations for the data and platform of the run. | Untested cases or general production readiness. |

## Choose checks, not rituals

For a .NET change, a targeted `dotnet test <project-path>` may be efficient; for C++, use existing presets and tests instead of invented compiler flags. Link and consistency checks may be more appropriate for documentation. Record command, environment, result, exit code, and limitations. CI is an independent gate on the correct commit, not a substitute for local evidence if it did not run.

**Version boundary:** An external editor can provide LSP. OpenCode v2.4.4 accepts and preserves legacy `lsp` settings but does not run language servers, expose LSP tools, or produce LSP diagnostics. A retained V1 setting is therefore not evidence of an available capability. Replace it with a specific project lint, type-check, or compiler run. [Tagged V1 migration guide](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/migrate-v1.mdx#L450-L458).

## Case: A Public Method Changes Its Contract

1. **Orient:** Identify callers, the test project and existing build configuration (such as global.json/Directory.Build.props or a CMake preset). LSP references may be incomplete if a project, target or generated code is not loaded.
2. **Build:** Run the documented build for the affected target. A local build of one configuration says nothing about other frameworks, platforms or flag combinations.
3. **Behavior:** Run a targeted test at the changed public boundary. A test that reaches only an old overload, or a filter selecting zero tests, does not verify the new contract.
4. **Evidence:** Record the run, commit or diff, project/filter, environment, exit code and relevant test count. Separate a failure or test gap from the agent's proposal.

In the current default template, the human executes verification; the read-only reviewer receives a sanitized excerpt. Test tools cross a different trust boundary from code reading: run packages, build hooks and test processes only in an appropriate environment.

A compiler invocation is only one part of a build: project resolution, dependencies, code generation, resources, and platform-specific stages can fail independently. If the plan specifies `dotnet build` for the relevant target, an editor hint or an unrelated successful check is not evidence for it. Run the planned check, or agree on a justified alternative and record the deviation and result.
