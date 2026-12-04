# 14. LSP, Compiler and Build Are Not the Same Thing

| Signal | Detects | Does not prove |
|---|---|---|
| LSP / editor | Symbols, workspace diagnostics, navigation. | A clean build on the target platform. |
| Compiler / build | Syntax, types, and the configured build pipeline for that target. | Component behavior, platform integration, domain correctness. |
| Tests | Executed expectations for the data and platform of the run. | Untested cases or general production readiness. |

## Choose checks, not rituals

For a .NET change, a targeted `dotnet test <project-path>` may be efficient; for C++, use existing presets and tests instead of invented compiler flags. Link and consistency checks may be more appropriate for documentation. Record command, environment, result, exit code, and limitations. CI is an independent gate on the correct commit, not a substitute for local evidence if it did not run.

Tool capabilities such as language servers, Windows support, and SDKs depend on installation and version. The template does not install an LSP or demand an incompatible platform build.

## Case: A Public Method Changes Its Contract

1. **Orient:** Identify callers, the test project and existing build configuration (such as global.json/Directory.Build.props or a CMake preset). LSP references may be incomplete if a project, target or generated code is not loaded.
2. **Build:** Run the documented build for the affected target. A local build of one configuration says nothing about other frameworks, platforms or flag combinations.
3. **Behavior:** Run a targeted test at the changed public boundary. A test that reaches only an old overload, or a filter selecting zero tests, does not verify the new contract.
4. **Evidence:** Record the run, commit or diff, project/filter, environment, exit code and relevant test count. Separate a failure or test gap from the agent's proposal.

In the current default template, the human executes verification; the read-only reviewer receives a sanitized excerpt. Test tools cross a different trust boundary from code reading: run packages, build hooks and test processes only in an appropriate environment.
