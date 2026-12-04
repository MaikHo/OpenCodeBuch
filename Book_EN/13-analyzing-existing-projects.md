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
