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
