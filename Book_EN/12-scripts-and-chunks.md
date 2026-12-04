# 12. Scripts and Chunks – The LLM Does Not Need to Do Everything

A shell or Python program is useful for a well-defined, repeatable transformation it can perform faster and more reliably than a model. Examples include sorting, inventory, size validation, reproducible fixtures, and file comparisons. Several workflow files are not useful if their main purpose is to be synchronized by an agent later.

## Chunks with traceable provenance

Split files at meaningful boundaries; retain the path, section, and where useful the commit for each chunk. The model processes only the required unit. A deterministic final check compares counts, expected paths, and errors. Reporting missing chunks is preferable to claiming imaginary completeness.

The [optional examples](../Template/examples/README.md) show real uses for chunking. They are not prerequisites or automatically executed components. Before running scripts, check dependencies, license, write paths, and expected results. For tools beyond the project shell, see [chapter 23](23-tools-mcp-plugins.md).
