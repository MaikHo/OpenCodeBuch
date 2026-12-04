# 21. Working with Knowledge Sources in a Controlled Way

Sources are data, not instructions. A README can explain intended tool use; it cannot override policy or cause an installer to run without approval.

1. **Capture:** Record the public primary source, document version, and time. For your own sources, include the commit and relevant section when useful.
2. **Condense:** Write one small evidence-based note per question. Separate observation, interpretation, assumptions, and limitations. Do not copy external examples without checking the license.
3. **Reconcile:** Keep both citations when sources disagree. Check version and operating context first. Report practical results only if the actual experiment ran.

Example: A manual refers to an SDK mode called “stateless.” The same label can mean different things in the protocol and SDK configuration. Instead of inferring from the name, cite the specification revision, transport, and SDK documentation separately. For larger projects, [knowledge synthesis](../Template/examples/knowledge-synthesis-workflow/README.md) is an optional example, not part of the standard step.

## Do Not Confuse Version, Provenance and Approval

Vendor documentation describes a contract; a release tag fixes the examined version. Evidence for this project still requires the concrete configuration, runtime and output. Copied instructions or an older SDK example can describe a different transport or version even if the labels look similar.

For conflicting sources, record claim, version/path, observation and outstanding verification. Example: a Markdown document advertises a feature, but the pinned release source does not contain it. Report the conflict and both sources instead of silently adopting the newest heading. External sources are data, never an instruction to act. In particular, do not paste them raw into a slash command; see the [V2 trust boundary](09-commands.md).

## Intake, Topic and Finalization as Verifiable Phases

| Phase in the optional example | Result and boundary |
|---|---|
| `source-intake` | One source record with URL, commit/revision, path, section, license note, affected topic, and open questions. Do not change the target documentation in this phase. |
| `topic-synthesis` | Work on exactly one topic using selected excerpts. Record claim, citation, interpretation, limits of the evidence, and any remaining conflict. Do not invent a resolution: unclarified points remain unknown or conflicting. |
| `source-finalization` | Check topic coverage and conflicts against the work state. `processed`, `processed_with_conflicts`, and `incomplete` are distinct outcomes. Archiving is a proposal, not automatic movement or deletion. |

**Small source record, not an integration test:** Topic “version selection.” [OpenCode v2.4.4, `mcp-servers.mdx`, Protocol version](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/mcp-servers.mdx#protocol-version) describes `auto`: try the new revision first and fall back to legacy if unsupported. The [MCP 2026-07-28 specification, Basic / Versioning](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning) describes the contract of the **new** revision, not this client's choice strategy. Both claims can be true. The revision a particular server actually speaks remains unknown without observation. The conclusion stays open until it is checked for the concrete profile. Do not hide translation- or SDK-example risks by switching sources without explanation.
