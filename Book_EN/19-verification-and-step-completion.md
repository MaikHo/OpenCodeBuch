# 19. Verification and Step Completion

An **acceptance check** is the planned test; **evidence** is its observed result. A test that genuinely failed is useful information. A missing test is not a green status.

Example record for an executed check, **not a claim about this repository**:

```text
Step: T-002
Acceptance check: Warn on invalid record and skip it.
Executed: dotnet test tests/Importer.Tests/Importer.Tests.csproj
Environment: Linux, SDK selected by global.json
Result: Exit 0; 14 tests passed
Limit: No Windows UI test or database integration check
```

If it did not run, explicitly record `not run` with the reason. Distinguish partial verification, such as links checked but model run not performed. Record status and evidence together. If an acceptance check is missing, the step stays open unless a person explicitly accepts its limited verification. Then STOP. The agent cannot replace missing evidence with an optimistic status.
