# 2. Models and Providers: Local or Cloud

OpenCode is the client that selects models, assembles context, and controls tools. **Ollama and LM Studio** provide inference, not the workflow. A compatible chat endpoint does not imply identical tool calls or input limits.

| Option | Check first | Limitation |
|---|---|---|
| Ollama | Start the server and select an installed chat model in `/models`. The usual loopback endpoint is `127.0.0.1:11434`. | Native discovery queries Ollama metadata. An arbitrary OpenAI-compatible proxy is not interchangeable. |
| LM Studio | Start the local API server, make a chat model available, and select it in `/models`. The usual loopback endpoint is `127.0.0.1:1234`. | Native discovery uses an LM Studio endpoint, not merely the OpenAI-compatible model catalog. |
| Cloud | Connect a supported provider with `/connect`, then use `/models`. | Check data transit, telemetry, retention, and billing beforehand; never commit credentials. |

For alternate URLs, see [provider examples](../Template/config/README.md). Native V2 uses `providers.<id>.settings`; a custom OpenAI-compatible adapter also declares a `package` and models. Choose the host and model ID deliberately; the template core does not force a provider.

## Select a small model systematically

Use synthetic data and separate three checks: (1) a short text response, (2) a harmless read-tool call with valid arguments, and (3) `/arbeit-status` in a fresh session. Text generation does not establish tool support. On failure, record the client version, model, server, and specific failed check. Prefer small linear tasks over large contexts or automatic agent swarms.

[OpenCode providers](https://opencode.ai/docs/providers/) · [Ollama API](https://docs.ollama.com/api/introduction) · [LM Studio API](https://lmstudio.ai/docs/developer)
