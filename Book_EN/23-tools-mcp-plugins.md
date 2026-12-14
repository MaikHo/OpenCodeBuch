# 23. Tool Calling, Custom Tools, MCP, and Plugins

Not every problem needs an integration. The template uses built-in OpenCode tools and installs no project-specific plugins or MCP servers. First explain why an existing command, skill, or test boundary is insufficient.

| Option | Good use | Additional trust boundary |
|---|---|---|
| Built-in tool | Read, search, and edit specific files. | Actual OpenCode permissions and model quality. |
| Project script | A deterministic test or file comparison with a stable exit code. | A local process, files, and dependencies. |
| V2 custom tool | A narrow typed operation with an internal contract. | Executable plugin code and its privileges. |
| MCP | A capability shared by clients, or a separately scoped remote service. | Authentication, protocol, and server-side policy. |

## A model suggestion is not a backend call

The model proposes a tool and its arguments. The host checks schema and authorization before executing. For small models, choose a clear name, few required fields, short results, and discriminable error states. A small `get_build_status` taking a build ID is easier to test than a universal wrapper that constructs arbitrary commands. If streaming or a provider produces incomplete tool arguments, do not perform a write. An accepted proposal does not prove a successful result: record the structured status and actual effect separately.


## Code Mode: group several calls into one script

Code Mode lets OpenCode run a JavaScript-like program through the `execute` tool. The program can combine available tools, filter results, and run dependent steps without waiting for a new main-model response for each call. It is not merely a pseudocode plan, nor is it an ordinary Node.js application.

**Version boundary:** The [v2.4.3 release notes](https://github.com/anomalyco/opencode/releases/tag/v2.4.3) list `agent()` and `llm()` behind `codemode_agents`, not the original introduction of Code Mode itself. When the effective role makes `execute` available, `"experimental": { "codemode_agents": true }` enables those functions in this version. Alternatively set `OPENCODE_FLAGS=codemode_agents`. The separate `full_codemode` flag turns on broader experimental functionality; it is **not a second requirement** for `agent()` or `llm()`. [Flag resolution](https://github.com/anomalyco/opencode/blob/4e517ca4987fd57daffef1b47dd16c31c165b114/packages/core/src/flag/resolve.ts) · [Tool selection](https://github.com/anomalyco/opencode/blob/4e517ca4987fd57daffef1b47dd16c31c165b114/packages/core/src/tool.ts) · [Agent plugin](https://github.com/anomalyco/opencode/blob/4e517ca4987fd57daffef1b47dd16c31c165b114/packages/core/src/tool/plugin/codemode-agents.ts).

| Function | Useful for | Limit |
| --- | --- | --- |
| `agent(prompt, options?)` | A self-contained task, such as two independent read-only architecture investigations. Calls can run concurrently, but do not have to. | Separate child session without the parent's conversation history. Project instructions apply; the call checks the `subagent` action for the selected role. Provide the task scope and paths explicitly. |
| `llm(prompt, options?)` | Classify text already available to the script or extract facts from it. | A single model call without tools or conversation history. A valid result is not proof of factual accuracy. |

Both support an optional JSON Schema. The [version-pinned upstream guide](https://github.com/anomalyco/opencode/blob/4e517ca4987fd57daffef1b47dd16c31c165b114/packages/core/src/tool/plugin/codemode-agents.md) describes limitations: for example, `pattern` is guidance only in this version. Run independent tasks together where helpful, sequence dependent calls, and handle partial failures explicitly. Do not grant an additional permission wildcard.

**During practical testing:** The template does not enable these flags. In a disposable project, first check `execute` and one bounded read-only call, then a controlled failure case. With a local model, compare completed checks, manual nudges, latency and invalid outputs against the existing workflow. This is a proposed test, not an executed model test. The source confirms the features, not that they make Qwen4-27B reliably complete long tasks. Durable task state, crash recovery and human acceptance remain separate requirements. The [v2.4.6 release notes](https://github.com/anomalyco/opencode/releases/tag/v2.4.6) show further interpreter changes, so tie findings to the version actually in use.

### Counterchecks for Code Mode and automation

[Tristan Behrens: Code Mode](https://de.linkedin.com/posts/dr-tristan-behrens-734967a2_code-mode-activity-7536759909150031872-ahI1), accompanying PDF of 10 December 2026, pp. 8, 11 and 22–25. For a later check on **v2.5.1**: denying `execute` can expose its former tools directly in the catalog. A tool the agent must not use needs its own permission rule in both modes. Check what the agent sees **and** what it can actually call. [Pinned tools documentation](https://github.com/anomalyco/opencode/blob/v2.5.1/services/site/src/docs/content/tools.mdx#L229-L245).

Suspending is not undoing. The [VM contract](https://github.com/anomalyco/opencode/blob/v2.5.1/packages/codemode/README.md#L151-L225) distinguishes blocking, idempotent and durable host calls. If a call might already have taken effect, check the target state before retrying. [Scheduled automation](https://github.com/anomalyco/opencode/blob/v2.5.1/packages/core/src/automation/code.ts#L226-L262) is also separate from an interactive `execute` run: the agent API is unavailable on that path. These are source checks, not model test results or changes to the 2.4.4 practice baseline. [Further reading in the AI KnowledgeBase (German)](https://maikho.github.io/AI-KnowledgeBase/wissen/opencode/einstieg/).

## Enable MCP deliberately

V2 configures named servers under `mcp.servers`. Local servers start a process over stdio; remote servers use Streamable HTTP. This is a deliberately **disabled** reference, not a working endpoint:

```json
{
  "mcp": {
    "servers": {
      "status-demo": {
        "type": "remote",
        "url": "https://example.invalid/mcp",
        "disabled": true,
        "protocol": "auto"
      }
    }
  }
}
```

The [version-pinned MCP guide](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/mcp-servers.mdx#protocol-version) describes `auto` (probe the new revision and possibly fall back to legacy), `legacy` (initialize older revisions), and `2026-07-28` (require the new revision). Unlike legacy, the [MCP 2026-07-28 contract](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning) declares the version per request; the former initialization handshake and session ID were retired according to the [official release announcement](https://blog.modelcontextprotocol.io/posts/2026-07-28/#no-handshake-or-sessions). An SDK setting named “stateless” alone proves neither revision. Verify compatibility using the actual client, SDK, and server combination. Do not equate an accessible HTTP endpoint with successful tool calling. For the first check, use a single bounded read-only tool and verify what its identity is allowed to access. Do not put credentials in the repository. Tool results may contain untrusted text; they cannot grant authority.

## Add V2 plugins only for a concrete need

[Plugins](https://opencode.ai/docs/plugins/) can add executable code to the server or client. The V2 configuration key is `plugins`; `.opencode/plugins/` can discover executable files automatically. A [V2 server plugin](https://opencode.ai/docs/build/plugins/server/) can register custom tools; a skill can only describe them. Renaming the configuration key does not make V1 plugin implementations compatible. Check version, license, and executable code, test changes deliberately, and begin with limited privileges and synthetic data. The core template requires none of these extensions.

**Plugin boundary:** The host runtime constrains model tools. Trusted server plugin code is already executable host code, however; explicitly apply resource checks for its own side effects through the [plugin contract](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/build/plugins/server.mdx#permissions) and in the target system. An installed plugin wrapper must not bypass a denied shell, missing approval, or restricted resources. MCP servers also need their own authorization. A valid response at all, permitted resources, and an observed effect are three separate checks.

### Optional Example: A Tool Contract Instead of a Universal Tool

This is a reading example for the [V2 tool API in the release tag](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/build/plugins/server.mdx#tools). This plugin writes no files and needs no network. It is intentionally not in the template's `.opencode/plugins/`, and it was not run as a plugin.

```ts
import { Plugin } from "@opencode/plugin"

export default Plugin.define({
  id: "book-status-demo",
  async setup(ctx) {
    await ctx.tool.transform((editor) => {
      editor.add({
        name: "get_demo_status",
        description: "Read a fixed synthetic build status",
        input: {
          type: "object",
          properties: { id: { type: "string", enum: ["demo"] } },
          required: ["id"],
          additionalProperties: false,
        },
        options: { codemode: false },
        execute: async () => ({ content: "demo: passed (synthetic fixture)" }),
      })
    })
  },
})
```

Check visibility, a valid call, invalid input and effective tool rules separately. `codemode: false` directly exposes an eligible tool but does not bypass permission checks. Propagate cancellation to a real backend, bound timeouts and output size, and keep authorization in that backend. Do not add a global wildcard grant for this test.
