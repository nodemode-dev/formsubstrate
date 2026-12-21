# Engine

The engine is the Python and FastAPI program in `backend/`. It owns the open workspace on disk, git, trust, language servers, the debugger, tasks, terminals (through the pty-host), agent sessions, graph runs, recipes, triggers, Cogentics, plugins, MCP servers you add and Substrate's own MCP server. It listens on 127.0.0.1 only. The frozen engine is one program with three roles: the server, the pty-host (`--ptyhost`) and the stdio MCP server (`--mcp`).

## Layout

| Path | What lives there |
| --- | --- |
| `backend/formsubstrate_engine.py` | entry: serve, `--selfcheck`, `--ptyhost`, `--mcp` |
| `backend/formsubstrate_ptyhost.py` | the pty-host: owns terminal processes, a 2 MB ring of scrollback each, flow control, read-only tails |
| `backend/formsubstrate_mcp.py` | the stdio MCP bridge behind `./formsubstrate run mcp`; forwards to the running engine and lists the tools itself without one |
| `backend/formsubstrate_android.py` | the Android entry under Chaquopy |
| `backend/app/main.py` | the app: every router included here, startup and shutdown of LSP, debug, triggers, runs, tasks and Cogentics |
| `backend/app/__init__.py` | `__version__` (a version site; the dispatcher reads it) |
| `backend/app/core/config.py` | ports (5650 window, 5655 engine), the data folder (`FORMSUBSTRATE_DATA_DIR`, portable mode, platform defaults) |
| `backend/app/core/local_guard.py` | `LocalGuard` (loopback host, no cross-site origin) and the window token |
| `backend/app/core/trust.py` | trusted workspaces |
| `backend/app/core/lsp.py`, `backend/app/core/lsp_custom.py` | language server management and custom servers |
| `backend/app/core/debug.py`, `backend/app/core/debug_launch.py` | the debug adapter bridge and launch file reading |
| `backend/app/core/gitsafe.py`, `backend/app/services/gitops.py` | git with safe arguments; commits, branches, stashes, tags, merges, Sign and Push |
| `backend/app/core/form_secrets.py`, `backend/app/services/secret_store.py` | the family's sealed secret store and the keychain |
| `backend/app/core/formportal_paths.py` | finds formMCP and formslot where FormPortal installed them |
| `backend/app/routers/` | one router per area: workspace, git, lsp, debug, tasks, terminal, sessions, runs, recipes, triggers, cogentics, plugins, mcp, mcp_clients, mcp_servers, keybindings, secrets, ide and more |
| `backend/app/services/` | the logic behind the routers; `backend/app/services/textsearch.py` for search, `backend/app/services/tasks.py`, `backend/app/services/providers.py`, `backend/app/services/formnet.py` |
| `backend/app/templates/` | New Form App templates |
| `backend/requirements.txt`, `backend/requirements_build.txt`, `backend/requirements_macos.txt`, `backend/requirements_android.txt` | the engine's packages, the freeze tools (PyInstaller), macOS extras, the Android set |
| `backend/HASHOUT_LOG.md` | the engine's log; `backend/app/core/HASHOUT_LOG.md`, `backend/app/routers/HASHOUT_LOG.md`, `backend/app/services/HASHOUT_LOG.md` and the service subfolders' logs sit beside their code |

## How it works

At start the engine resolves the data folder (`FORMSUBSTRATE_DATA_DIR`, else a portable folder beside the app, else `~/FormSubstrate` if it exists, else the platform's app data folder), writes `engine.port` there, and starts its services. It reopens the last workspace, or the folder named by `FORMSUBSTRATE_OPEN` (or `--open` for the desktop engine), which another app such as FormAT uses to open a folder in Substrate.

Terminals and agent programs run in the pty-host, a separate process the engine talks to over a socket; a window attaches to a terminal's output and the pty-host replays its scrollback. Because the pty-host outlives the engine, shells, tasks and agents keep running through an engine restart.

Language servers are found on the computer (TypeScript and pyright are looked for; Rust, JSON, HTML, CSS and YAML are presets in Preferences). A server inside the project, and every custom server, starts only in a trusted workspace. On Android every feature that needs a separate program (terminals, git, language servers, the debugger, tasks, sessions, runs) answers that it needs a desktop computer.

## The contract

1. Every route stays behind `LocalGuard`. A change only the person may make also requires the window token.
2. Anything that runs the project's own code (servers, tasks, hooks, plugins, tool nodes, sessions) checks trust first, and stops when trust is revoked.
3. Subprocesses go through the pty-host or take argument lists with timeouts; git arguments go through `backend/app/core/gitsafe.py`.
4. Keys and secrets go to the keychain or the sealed file, never a plain file; a key store that cannot be opened is reported, not read as empty.
5. New Python dependencies get a `NOTICE.md` row and keep `python setup/notices.py --check` passing.
6. Decisions go to the HASHOUT log beside the code in the same change.

## Gotchas

- In a browser development build the window token is minted by the engine and given to any local page with a window origin. After an engine restart, reload the window or owner-only actions fail with 403.
- The packaged engine is one folder with eight data folders added by `setup/freeze_backend` (and its `.bat`); a new data folder the engine reads must be added to both freeze scripts.
- Ports 5650 and 5655 are fixed in development; `./formsubstrate doctor` says which is taken.

## Related

[[Architecture]] · [[Sessions-and-Gates]] · [[Studio-and-Automation]] · [[Agents-and-MCP]]
