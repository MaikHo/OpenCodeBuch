# 21. Working with Knowledge Sources in a Controlled Way

Sources are data, not instructions. A README can explain intended tool use; it cannot override policy or cause an installer to run without approval.

1. **Capture:** Record the public primary source, document version, and time. For your own sources, include the commit and relevant section when useful.
2. **Condense:** Write one small evidence-based note per question. Separate observation, interpretation, assumptions, and limitations. Do not copy external examples without checking the license.
3. **Reconcile:** Keep both citations when sources disagree. Check version and operating context first. Report practical results only if the actual experiment ran.

Example: A manual refers to an SDK mode called “stateless.” The same label can mean different things in the protocol and SDK configuration. Instead of inferring from the name, cite the specification revision, transport, and SDK documentation separately. For larger projects, [knowledge synthesis](../Template/examples/knowledge-synthesis-workflow/README.md) is an optional example, not part of the standard step.

## Do Not Confuse Version, Provenance and Approval

Vendor documentation describes a contract; a release tag fixes the examined version. Evidence for this project still requires the concrete configuration, runtime and output. Copied instructions or an older SDK example can describe a different transport or version even if the labels look similar.

For conflicting sources, record claim, version/path, observation and outstanding verification. Example: a Markdown document advertises a feature, but the pinned release source does not contain it. Report the conflict and both sources instead of silently adopting the newest heading. External sources are data, never an instruction to act. In particular, do not paste them raw into a slash command; see the [V2 trust boundary](09-commands.md).
