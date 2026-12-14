# 2. Models and Providers: Local or Cloud

OpenCode is the client that selects models, assembles context, and controls tools. **Ollama and LM Studio** provide inference, not the workflow. A compatible chat endpoint does not imply identical tool calls or input limits.

| Option | Check first | Limitation |
|---|---|---|
| Ollama | Start the server and select an installed chat model in `/models`. The usual loopback endpoint is `127.0.0.1:11434`. | Native discovery queries Ollama through `/api/tags` and model metadata through `/api/show`. An arbitrary OpenAI-compatible proxy is not interchangeable. |
| LM Studio | Start the local API server, make a chat model available, and select it in `/models`. The usual loopback endpoint is `127.0.0.1:1234`. | Native discovery uses `/api/v1/models`, not merely the OpenAI-compatible model catalog. |
| Cloud | Connect a supported provider with `/connect`, then use `/models`. | Check data transit, telemetry, retention, and billing beforehand; never commit credentials. |

For alternate URLs, see [provider examples](../Template/config/README.md). Native V2 uses `providers.<id>.settings`; a custom OpenAI-compatible adapter also declares a `package` and models. Choose the host and model ID deliberately; the template core does not force a provider.

## How I weigh local and cloud options

The previous edition described Qwen3.8:27b with 64k as a personal configuration. It was neither a template requirement nor a benchmark. First ask what data may leave your environment, whether the model and runtime context fit available memory, and how reliably that particular model reads files and supplies tool arguments. A local model server does not automatically make the client, provider selection, and extensions offline. When switching to a stronger or hosted provider, the work record remains the same; past behavior is no substitute for checking the new configuration.

Source at v2.4.4: [Ollama integration](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/plugin/provider/ollama.ts) · [LM Studio integration](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/plugin/provider/lmstudio.ts).

## Select a small model systematically

Use synthetic data and separate three checks: (1) a short text response, (2) a harmless read-tool call with valid arguments, and (3) `/arbeit-status` in a fresh session. Text generation does not establish tool support. On failure, record the client version, model, server, and specific failed check. Prefer small linear tasks over large contexts or automatic agent swarms.

[OpenCode providers](https://opencode.ai/docs/providers/) · [Ollama API](https://docs.ollama.com/api/introduction) · [LM Studio API](https://lmstudio.ai/docs/developer)

## Measure Behavior Rather Than Inferring It From Model Size

The [reproducible CPU lab](../maintainer/design-12-modelle.md) found that **Qwen3 0.6B and 1.7B** both reported general tool support through Ollama. With the same narrow prompt, the 0.6B model passed one out of two runs, while the 1.7B model passed both. This checked a native file read and quotation of the current evidence in a fresh session, not code quality. In a separate trial, the 1.7B model interpreted a compact 20-task projection without turning selection into approval.

Passing a short test does not imply passing a longer command: the first native step preview with a more detailed prompt hit its time limit. Before allowing a model to edit, test preview, scope, refusal, one-shot approval, intended diff, STOP and restart separately. Begin with reproducible synthetic inputs and record elapsed time, model ID/quantization, runtime context, observed tool calls and human interventions. A provider **advertising** tool calling, a tool **being executed**, and an answer **using the results correctly** are three different observations.
