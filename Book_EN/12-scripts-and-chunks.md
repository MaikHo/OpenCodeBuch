# 12. Scripts and Chunks – The LLM Does Not Need to Do Everything

A shell or Python program is useful for a well-defined, repeatable transformation it can perform faster and more reliably than a model. Examples include sorting, inventory, size validation, reproducible fixtures, and file comparisons. Several workflow files are not useful if their main purpose is to be synchronized by an agent later.

## Chunks with traceable provenance

Split files at meaningful boundaries; retain the path, section, and where useful the commit for each chunk. The model processes only the required unit. A deterministic final check compares counts, expected paths, and errors. Reporting missing chunks is preferable to claiming imaginary completeness.

The [optional examples](../Template/examples/README.md) show real uses for chunking. They are not prerequisites or automatically executed components. Before running scripts, check dependencies, license, write paths, and expected results. For tools beyond the project shell, see [chapter 23](23-tools-mcp-plugins.md).

## Filter First, Interpret Second

The [optional scripts](../Template/scripts/README.md) handle inventory and log filtering before involving a model. The Bash inventory helper counts file extensions and shows large files; the Batch version only counts files and is **not an equivalent replacement**. PowerShell is useful in Windows projects, and Python works well for structured filters with testable output. Use the existing runtime on the target platform rather than implementing the same job four times. Filtered logs can still contain sensitive information; provide only sanitized excerpts.

The [simple chunk example](../Template/examples/chunked-processing/README.md) splits text **by line count**, not by meaning. For semantic boundaries, select sections beforehand or record a manifest with path, section, and revision; this example does not produce one. Use a fresh run directory for each source revision. Process one chunk, persist its result under its matching name, and resume with the missing results in that same run after interruption. Start a new run for a changed source. The validator expects a nonempty, matching Markdown output for every existing chunk and does not include unrelated output files. It checks the existing chunk set, not the unchanged original input. For higher-assurance runs, verify the expected chunk set separately and sample the substantive results against the source.

**Run on Linux:** inventoried a text file, filtered one synthetic warning with Python, and split three input lines into two chunks. An existing run directory and an absent result were rejected; only after both results existed were they merged. PowerShell, Batch, the OCR example, and model quality were not run or evaluated here.
