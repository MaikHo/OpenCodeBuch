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
