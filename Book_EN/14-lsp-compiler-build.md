# 14. LSP, Compiler and Build Are Not the Same Thing

| Signal | Detects | Does not prove |
|---|---|---|
| LSP / editor | Symbols, workspace diagnostics, navigation. | A clean build on the target platform. |
| Compiler / build | Syntax, types, and the configured build pipeline for that target. | Component behavior, platform integration, domain correctness. |
| Tests | Executed expectations for the data and platform of the run. | Untested cases or general production readiness. |

## Choose checks, not rituals

For a .NET change, a targeted `dotnet test <project-path>` may be efficient; for C++, use existing presets and tests instead of invented compiler flags. Link and consistency checks may be more appropriate for documentation. Record command, environment, result, exit code, and limitations. CI is an independent gate on the correct commit, not a substitute for local evidence if it did not run.

Tool capabilities such as language servers, Windows support, and SDKs depend on installation and version. The template does not install an LSP or demand an incompatible platform build.
