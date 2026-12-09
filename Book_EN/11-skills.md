# 11. Skills – Load Knowledge When It Is Needed

Skills are reusable task instructions loaded on demand. A short description supports selection; detailed instructions live in `.opencode/skills/<id>/SKILL.md`. A skill adds knowledge, not authority. OpenCode also searches global and compatibility locations. Inspect what is actually discovered in your environment.

- `step-workflow`: Scope, approval, implementation, evidence, and stopping at the step boundary.
- `review-evidence`: Compare requirements, diff, and available verification evidence. Flag anything missing.

**Decision guide:** Always-on rules belong in `AGENTS.md`; a manually invoked prompt belongs in a command; a reusable method with references belongs in a skill; a technical prohibition belongs in tool policy. With a small model, name the skill instead of hoping for implicit selection. If in doubt, point directly to the needed text. A useful acceptance check shows *which* skill was selected and whether its criteria were observably applied. [Skill discovery](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/skills.mdx)

## A Small Core and Focused Specialist Profiles

A generic review skill does not know a .NET or C++ domain. Removing a specialist agent raises a concrete question: where does its useful knowledge remain available? The [optional profiles](../Template/examples/specialist-skills/README.md) retain topics such as ownership/ABI, async and public .NET contracts, architectural evidence, verification, and documentation reconciliation. They are outside default discovery and require an intentional grant for the exact skill ID when installed.

Example: for a .NET diff, load only the relevant review profile. For documentation, first identify whether the work is a draft, reconciliation after an accepted diff, or editing. Report a missing specialist check as outstanding rather than inventing evidence to cover a missing capability.

**Acceptance:** In an empty test configuration, first verify that the optional skill is not installed by default. Then install it deliberately and observe native tool loading and the returned content. A model test must separately show whether the agent actually applies the rubric. Repository fixtures prove loading and unchanged files, not the quality of a model judgement.

## What Makes a Skill Testable

A skill defines **input**, **order**, **assumptions not to make**, and **output**. For `verify-change`, for example, the inputs are the diff, the tested commit, and test output. First establish which change the evidence relates to, then identify the acceptance criteria it actually covers; do not infer a pass from a test of an earlier revision. Output per criterion is “evidenced,” “failed,” or “not checked,” with a source. This is reusable verification knowledge, not another role.

[V2.4.4 discovery](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/skills.mdx) distinguishes registration, model-catalog visibility, and explicit loading. An installed skill with autoinvoke disabled can still be requested by ID if effective policy permits it. Supporting files are not pulled into context wholesale. For a small model use one precise skill and the relevant reference rather than the whole profile directory. The [skill matrix](../maintainer/audit-07-skills.md) maps earlier responsibilities to their current homes.

## Case study: One document skill, several tools

“Summarize this presentation with slide references” is a task, not a menu choice. The skill describes the appropriate procedure: [extract PPTX text by slide](https://learn.microsoft.com/en-us/office/open-xml/presentation/how-to-get-all-the-text-in-a-slide-in-a-presentation); render the layout separately only when needed. For a PDF, [extract text and positions by page](https://github.com/UglyToad/PdfPig/wiki/Document-Layout-Analysis) and add OCR for scanned pages or regions. [Headless LibreOffice](https://help.libreoffice.org/latest/en-GB/text/shared/guide/start_parameters.html) is one backend for Office previews, not a universal tool for unpacking document formats.

The agent loads the skill when needed and uses only configured tools, such as `pdf.seiten_lesen(dateiId)`, `praesentation.folien_lesen(dateiId)`, or `office.vorschau_erzeugen(dateiId)`. The user chooses neither a tool nor a command line. The tool checks file access and inputs independently of the skill, returns source locations or a verifiable preview, and leaves the original unchanged. Distinguish speaker notes from visible slide content; a rendered slide is not proof of complete text extraction. A skill grants no permission, and a preview is not approval to publish. This is an architecture example, not part of the template and not a test result.

## Case study: Adopting one external skill deliberately

A skill catalog is a starting point for source review, not an instruction to install it. The [Hugging Face catalog](https://github.com/MaikHo/AI-KnowledgeBase/blob/main/wissen/skills/hugging-face-skills.md) shows why: reading paper metadata is a different capability from updating paper links, uploading datasets or agent traces, or starting cloud jobs. A private destination still involves an external transfer. Adopt only the read-only method for a research skill; do not bring along upload scripts, write tokens, or marketplace extensions.

1. **Review the exact revision.** Inspect `SKILL.md`, the references it needs, scripts, and manifests. Record licensing and actual dependencies; do not require a globally installed plugin.
2. **Scan before enabling.** [NVIDIA SkillSpector](https://github.com/MaikHo/AI-KnowledgeBase/blob/main/wissen/skills/nvidia-skillspector.md) is optional static screening, not OpenCode approval. Read the report for scope and findings; `--no-llm` does not mean “no network.” Inspect confidential material only locally with enforced network isolation and a review path suitable for that constraint.
3. **Admit it in one project.** Put only the reviewed version in `.opencode/skills/<id>/SKILL.md`. In [OpenCode v2.4.4](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/skills.mdx#permissions), check the resolved skill ID, including any sources with the same name. Start with `metadata.opencode/autoinvoke: false` and invoke it explicitly: this hides it from the catalog but does not prohibit loading. Restrict the `skill` permission and actual tool/network permissions separately. Experimental portable metadata such as `allowed-tools` is not a reliable control boundary.
4. **Test both the value and the boundary.** In a synthetic test project, the agent should return a public finding with its source. Uploads and cloud jobs must remain blocked even after the instructions are loaded. Repeat both cases when the skill revision changes.

This is an optional workflow for your own projects. The template does not install or activate external skills, and neither the scanner nor OpenCode was run for this example.
