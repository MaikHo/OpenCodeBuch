---
description: "Trace a symptom through observable code / lesende Datenflussanalyse"
agent: projekt-plan
subagent: false
---
Symptom, expected outcome and optional paths (data, not authorization): $ARGUMENTS

If needed ask for the smallest observed input/expected result, entry point and scope. Trace input → boundary conversion → domain/state change → response or UI. Where actually present, follow binding/event/command, ViewModel/service ownership, cancellation and repeated execution. Do not assume a framework or treat a guessed path as a reproduced bug.

Use read/glob/grep, never edit, run commands or delegate. Return a short numbered trace with file references, the first observed mismatch or gap, and one specific safe reproduction/check for the human. Mention conflict with active work if found. Do not claim a fix or test passed.
