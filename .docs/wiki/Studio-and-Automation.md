# Studio and automation

Studio is a node canvas for agent graphs. A graph runs with the simulator (no model) or through Claude Code, can park for approval, and, when it can edit files, works in its own worktree like a session. Recipes wrap a graph with a task template and inputs; triggers start recipes or graphs on a timer, on file changes or from a signed webhook. Cogentics holds shared channels where the person and agent members take turns. Plugins, MCP servers you add, collections and blocks extend the engine's tool registry.

## Layout

| Path | What lives there |
| --- | --- |
| `backend/app/models/graph.py` | the graph model |
| `backend/app/services/graph.py`, `backend/app/routers/graph.py`, `backend/app/routers/graphs.py` | graph files in the project's `.formsubstrate/graphs` |
| `backend/app/services/runs/` | the run engine: `engine.py`, `agent.py`, `park.py` (approvals), `worktree.py` (a run's worktree on branch `sf/run-<id>`), `safe_expr.py`, `tools.py`, `manager.py` |
| `backend/app/routers/runs.py` | run routes |
| `backend/app/services/recipes/`, `backend/app/routers/recipes.py` | recipes: store, launch, the bridge to runs |
| `backend/app/services/triggers/`, `backend/app/routers/triggers.py` | triggers: interval, once, file watch (`watch.py`), signed webhooks (`hooks.py`) |
| `backend/app/services/cogentics/`, `backend/app/routers/cogentics.py`, `backend/app/routers/insight.py` | Cogentics channels, turns, members, model calls, usage; Insight |
| `backend/app/services/providers.py` | language model providers for API agents (OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, custom) |
| `backend/app/services/library/`, `backend/app/routers/plugins.py`, `backend/app/routers/mcp_servers.py`, `backend/app/routers/collections.py`, `backend/app/routers/tools.py` | plugins, MCP servers you add, collections, the tool registry, activity |
| `backend/presets/` | bundled graphs, plugins and skills |
| `backend/skills/formsubstrate-graphs` | the skill bundled for graph agents |
| `frontend/src/ui/studio/`, `frontend/src/extensions/studio/`, `frontend/src/extensions/runs/`, `frontend/src/extensions/approvals/`, `frontend/src/extensions/recipes/`, `frontend/src/extensions/triggers/`, `frontend/src/extensions/cogentics/`, `frontend/src/extensions/console/` | the window side |

## How it works

A graph needs a start node. A **Simulator** run walks it without a model and needs no trust. A **Claude** run runs each agent node through the `claude` command and needs a trusted workspace; when it can edit files it gets its own worktree with the same formslot gate as a session, and Review run changes opens the review pane on it. A step set to wait for approval, or a step that needs a decision before a shell command or file write, parks the run and shows a card in the Approvals tab.

Triggers run only while Substrate is open: a trigger due while the app was closed is shown as missed and does not catch up. A webhook lives at `/api/hooks/<id>` on the engine (this computer only), with a secret of 24 or more characters; callers sign the body and send the `X-FormSubstrate-Signature`, `X-FormSubstrate-Timestamp` and `X-FormSubstrate-Nonce` headers, and bodies over 256 KB are refused. If a recipe changed after its trigger was made, the trigger must be confirmed again.

Cogentics runs agent turns through the Claude command or a provider key, and needs a trusted workspace for agent turns.

## The contract

1. Anything that runs a model or a tool node in a project checks trust.
2. Runs that edit files work in their own worktree and go through review like sessions.
3. Webhook secrets, plugin secrets and MCP headers live in the keychain or the sealed secrets file only.
4. Plugins from a project's `.formsubstrate/plugins` folder load only after trust; bundled plugins load at once.
5. Graph runs in Studio always use Claude Code; other agent programs are for sessions.

## Gotchas

- A Cogentics turn that wrote a lot of error output used to hang until its timeout (fixed, CHANGELOG).
- On Windows, a Claude Code or Codex installed as a batch program used to stop turns with a command interpreter refusal (fixed, CHANGELOG).
- On Android, Studio, the graph and Cogentics with API agents work; graph runs need a desktop computer and say so.

## Related

[[Architecture]] · [[Sessions-and-Gates]] · [[Manual-Studio-and-Automation]]
