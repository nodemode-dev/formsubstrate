# Agents and MCP

Substrate meets agents in three ways: it runs agent programs (in sessions and in the terminal dock), it serves an MCP server so agents can read the workbench, and it ships skill packs that tell an agent how to use and change Substrate. The MCP server has 14 tools, 13 of them read-only; only `review_comment` changes state, and no tool writes files, runs commands, answers gates, commits or pushes. `docs/MCP.md` is the full reference.

## Layout

| Path | What lives there |
| --- | --- |
| `backend/app/routers/mcp.py`, `backend/app/services/mcp_tools.py` | the HTTP endpoint `POST /mcp` and the tools |
| `backend/formsubstrate_mcp.py` | the stdio bridge (`./formsubstrate mcp`, or `formsubstrate-engine --mcp` in the built app) |
| `backend/app/routers/mcp_clients.py`, `backend/app/services/mcp_clients.py` | outside MCP clients and their tokens |
| `backend/app/services/agent_programs.py`, `backend/app/services/agent_lookup.py` | the agent programs and the shared finder |
| `.claude/skills/formsubstrate-use`, `.claude/skills/formsubstrate-harness` | the skill packs: using Substrate, and changing it |
| `.claude/skills/formsubstrate-harness/references/tools.md` | the generated tool reference, written by `./formsubstrate agents sync` |
| `setup/agents.py`, `setup/agents`, `setup/agents.bat` | `agents sync` and `--check` (the reference and the shared finder's hash) |
| `docs/MCP.md` | transport, auth, results and every tool's arguments |

## The tools

`workspace_info`, `workspace_search`, `file_read`, `session_list`, `session_status`, `review_list`, `review_comment`, `terminal_list`, `terminal_tail`, `run_list`, `run_status`, `gate_notes`, `formslot_slot`, `problems`. Results are text plus structured content, held under about 25,000 tokens, with cursors for paging. `file_read` refuses absolute paths, `..`, the `.git` and `.formsubstrate` folders, dotenv files, binaries and files over 2 MiB.

## Transports and tokens

- **HTTP:** `POST /mcp` on the engine, behind `LocalGuard`, Streamable HTTP with JSON responses; MCP 2025-11-25 and 2025-06-18 (2025-03-26 accepted).
- **stdio:** `./formsubstrate run mcp` (`formsubstrate.bat run mcp`, or `formsubstrate-engine run mcp` in the built app) forwards each line to the running engine, and lists the tools by itself when none runs. `run mcp --check` prints its name, version and number of tools; `agents/manifest.json` carries the same line for FormPortal and FormMCP. It finds the engine from `FORMSUBSTRATE_ENGINE`, `FORMSUBSTRATE_PORT`, `engine.port` in the data folder, or 5655.
- **Tokens:** a session's gate token sees only that session; the window token sees every session; a client token belongs to an outside client the person added in Preferences, Agents, MCP clients (shown once), and may read the open workspace, the session list and each session's status, but cannot write, comment, answer gates or read terminals.

## Connecting agent programs

| Program | In a session | In the terminal dock | As an outside MCP client |
| --- | --- | --- | --- |
| Claude Code | gets the session's MCP servers (Substrate, formMCP, formslot) and the formslot gate | Claude Code tab | yes, add it in Preferences, Agents, MCP clients |
| Codex | gets the session's servers as command-line overrides; not gated | Codex tab | yes |
| Cursor | started plainly, no session servers, not gated | Cursor tab | yes |
| Antigravity | started plainly, no session servers, not gated | Antigravity tab | not documented |
| Grok Build | gets the servers through a private `.mcp.json` in the worktree; interactive only; not gated | Grok Build tab | not documented |
| OpenCode | not a session program | OpenCode tab | not documented |
| Ollama | not a session program | runs the Ollama provider's model | no |

Agents, Install Claude Code (and the other six Install commands) runs the maker's install line in a terminal tab, printed first, only when you click it. Preferences, Agents, Agent programs sets a path for a program installed where Substrate does not look.

**Claude Code in the editor** (Preferences, Agents, off by default) lets Claude Code started in a Substrate terminal read the Problems list, the open files and the selection, and propose changes with Accept and Reject. It has been run against a stand-in client only.

**API agents.** Cogentics and the Console use language model providers (OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or a custom OpenAI-compatible entry). Agents, Use Ollama for API Agents makes a local Ollama server the provider.

## Gotchas

- The engine log records each tool call's name, success and time, never arguments or results.
- `problems` reads what language servers last published; a server that only answers pull requests reports nothing.
- On Android the dock starts Claude Code, Codex, OpenCode and Grok Build inside Termux instead (see [[Android]]).

## Related

[[Sessions-and-Gates]] · [[Engine]] · [[Manual-Agents-and-Sessions]]
