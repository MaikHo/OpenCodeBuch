# Preface

I like using AI while programming. I still want to see why a change is needed, what the agent actually changed, and when I can stop. That is the purpose of this workflow: **AI takes work off my hands, not control of the work.** I often choose local models; cloud providers remain an option, not a requirement.

## What changes in the second edition

Examples target **OpenCode 2.4.4**. The [template](../Template/README.md) uses native configuration, roles and commands with distinct responsibilities. Specifications, plans, and evidence still belong in the repository; the old stack of synchronization files is no longer necessary. The German edition describes the same flow and paths. Test labs and optional extensions are not hidden defaults.

If you maintain an existing repository, this book takes you from a discovered issue to a small, traceable diff. If you are new to OpenCode, use a disposable project. Decide separately which model helps, what permissions you will grant, and which check actually demonstrates the result.

To try OpenCode first, start with [chapter 3](03-setting-up-opencode.md). To adopt it in an existing project, read [chapter 4](04-setting-up-project-and-template.md). For the complete workflow, skip to [chapter 20](20-complete-workflow.md).

**Reading rule:** Documented behavior, project conventions, and actually executed tests are different things. Validate installation- and model-dependent features in small experiments first.
