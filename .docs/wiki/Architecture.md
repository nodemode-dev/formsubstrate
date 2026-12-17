# Architecture

Substrate is a window over a local engine. The FastAPI engine owns the workspace on disk, git, agent sessions and their worktrees, language servers, the debugger, tasks, graph runs, triggers and the MCP server. A separate pty-host process keeps terminals and agent programs running across an engine restart. The TypeScript window renders and sends requests; on the desktop a Tauri shell starts the frozen engine and hands the window its token.

## The pieces

| Piece | Where | Job | Page |
| --- | --- | --- | --- |
| Window | `frontend/` | TypeScript, Vite and CodeMirror 6: editor, panels, dock, Studio, review | [[Window]] |
| Engine | `backend/app/`, `backend/formsubstrate_engine.py` | FastAPI on 127.0.0.1 behind `LocalGuard`: workspace, git, LSP, debug, tasks, sessions, runs | [[Engine]] |
| pty-host | `backend/formsubstrate_ptyhost.py` | owns every terminal and agent program, with scrollback, so they survive an engine restart | [[Engine]] |
| Sessions and gates | `backend/app/services/sessions.py`, `backend/app/services/gates.py`, `backend/app/services/gate_hook.py` | worktree sessions, the formslot write gate | [[Sessions-and-Gates]] |
| Studio and automation | `backend/app/services/runs/`, `backend/app/services/recipes/`, `backend/app/services/triggers/`, `backend/app/services/cogentics/` | graph runs, recipes, triggers, Cogentics | [[Studio-and-Automation]] |
| MCP server | `backend/app/routers/mcp.py`, `backend/app/services/mcp_tools.py`, `backend/formsubstrate_mcp.py` | 14 tools over HTTP and stdio | [[Agents-and-MCP]] |
| Desktop shell | `src-tauri/` | Tauri 2: splash, window, window token, close guard | [[Desktop-Shell]] |
| Android shell | `android/` | Kotlin WebView app; the engine runs in process under Chaquopy | [[Android]] |
| Scripts | `setup/`, `formsubstrate`, `formsubstrate.bat`, `build_app` | install, boot, doctor, freeze, notices, agents, i18n | [[Getting-Started]] |

## Top-level folders

| Folder | What lives there |
| --- | --- |
| `frontend/` | the window (`frontend/src/main.ts`, `frontend/src/app.ts`) |
| `backend/` | the engine, the MCP stdio bridge, the pty-host, presets and bundled skills |
| `backend/presets/` | bundled graphs, plugins and skills |
| `backend/app/templates/` | the New Form App templates (Python backend, Rust core and CLI, common frontend and shell) |
| `src-tauri/` | the desktop shell |
| `android/` | the Android shell |
| `setup/` | scripts behind `./formsubstrate`, with `.bat` twins |
| `docs/` | `docs/GUIDE.md` (user guide), `docs/MCP.md`, `docs/PARITY.md`, `docs/RELEASE.md`, images |
| `.claude/skills/` | `formsubstrate-harness` (changing Substrate) and `formsubstrate-use` (using it) |
| `assets/` | the app icon |

## How a request flows

1. The window calls the engine on 127.0.0.1 (5655 from source, a free port in the desktop app). `LocalGuard` (`backend/app/core/local_guard.py`) refuses non-loopback hosts and cross-site origins.
2. Changes only the person may make (answering a gate, trusting a workspace, commit identity, imports) also need the window token in `X-FormSubstrate-Window`. The desktop shell supplies that token; in a browser development build the engine mints it and hands it to any local page with a window origin, which is a convenience, not a security boundary.
3. The router calls a service. Work in a project that runs the project's own code (language servers inside the project, tasks, sessions, hooks, plugins, tool nodes) is allowed only in a trusted workspace (`backend/app/core/trust.py`).
4. Terminals are opened through the pty-host client (`backend/app/services/ptyhost_client.py`); the window attaches to their output.
5. An agent session runs in its own worktree. When Claude Code is about to write, its hook asks the engine, which asks formslot; a match parks the write until the window answers.

## Contract for new capabilities

- State that lives on disk or in git belongs to the engine; the window renders and dispatches.
- Anything that runs project code checks trust first.
- Agents get read access through MCP; writes go through sessions in worktrees and the person's review.
- Keys go to the system keychain or the sealed secrets file (`backend/app/services/secret_store.py`), never into a plain file.
- Every route stays behind `LocalGuard`; owner-only routes also check the window token.
