# 13. Analyzing Existing Projects

Plan against the repository **as it is**. Start with evidenced entry points, modules, build systems, and dependencies. Trace one relevant path, for example UI handler → application layer → persistence. Infer conventions from a few representative files, not from an idealized architecture.

## A useful analysis report

| Question | Example |
|---|---|
| Where is the evidence? | Build file and the actual included project path. |
| How narrow is the inference? | “Windows target,” not “the build works on Linux.” |
| Where does scope end? | No side-effect migration of UI, runtime, or build system. |
| What can I verify? | Name a reproducible test in the affected layer; report unavailable platforms separately. |

Use `unknown` for missing rationale and cite the observation. If an architecture decision changes, document the alternatives, the downside of the choice, and a verifiable way to reconsider it.

## Two Exploration Paths Instead of a Full Scan

`/repo-inventory` is for an unfamiliar repository: entry points, actual build/dependency files, responsibility boundaries, testable checks and evidenced open questions. Treat architecture diagrams as hypotheses until the affected path is examined. A compact overview may suffice in a small repository; in a larger one, select one domain and follow only its relevant links.

`/bug-dataflow` starts from the actual symptom. Trace one input through the first observed transitions to the output or side-effect boundary. For example, a CSV record disappears between parsing and filtering. Check whether the parser emits it first, then inspect the filter's scope. Report the first evidenced mismatch; a missing runtime observation remains a hypothesis. A proposed reproduction is not an executed test.

## Separate Observations, Inferences, and Platforms

`/project-context` produces a **read-only** draft of durable project knowledge for a bounded topic. Mark each claim as `observed` (from code or build files), `decided` (documented decision), `unknown` (missing rationale), or `conflict` (sources disagree). Example: an ADR mentions a cache, but the observed code path reads the store directly. Cite both locations and the revision; a diagram on its own establishes neither the historical intent nor the active call path. The human adopts the draft if needed; no command saves it automatically.

When reading a Windows project on Linux, a target entry such as `net8.0-windows` identifies a target, not proof it will run there. State the actual result: “Entry point and call path identified statically; Windows-target build and UI run not performed here.” Cross-build feasibility depends on the framework, SDK, and build configuration. Reading the source, building the target when possible, and proving runtime behavior on that target are three independent claims.
