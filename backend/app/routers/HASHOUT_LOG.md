# HASHOUT_LOG · backend/app/routers (workspace and secrets) · formsubstrate

Living log for the F3 and F4 engine routes and their helpers: routers/workspace.py, routers/secrets.py, core/workspace_root.py, core/binres.py. Source files stay comment-free; what they would have said lives here. The engine-wide log is backend/HASHOUT_LOG.md.

Current build version: v0.25.1
Last updated: 2026-11-22

### backend/app/routers/workspace.py · search flags

- refers-to: backend/app/routers/workspace.py :: search
- kind: rationale
- logged: v0.4.0 · 2026-10-30

`regex` and `case` are booleans, so FastAPI accepts `true`/`false` as the window sends them and `1`/`0` as curl does. As ints the window's `case=false` was a 422 and the search panel showed nothing (found by the F4 exit check).

### backend/app/core/binres.py · find_bin
- refers-to: backend/app/core/binres.py :: find_bin
- kind: rationale
- logged: v0.4.0 · 2026-10-30

Ported from substrata backend/app/core/binres.py (MIT, owner's). One choke point for every program the engine shells out to. Order: the folder named by SUBFORM_BIN_DIR (renamed from SUBSTRATA_BIN_DIR), then a `bin` folder inside the PyInstaller unpack folder (`sys._MEIPASS`) so a frozen build with a vendored ripgrep needs no setting, then PATH. A candidate must be a file with the execute bit; on Windows the `.exe` spelling is tried too.

### backend/app/core/workspace_root.py · module
- refers-to: backend/app/core/workspace_root.py :: _root
- kind: explainer
- logged: v0.4.0 · 2026-10-30

The workspace root is a process-wide singleton (current root or None), not persisted: the window reopens its last folder from the recent list. The stored root is `normpath` of what the window sent; every use goes through `realpath` (`real_root`). recent.json lives in the data folder, 12 entries, newest first, `{path, name, opened}` with a UTC ISO time; it is rewritten through a temp file and `os.replace` under a lock. An unreadable or malformed file reads as an empty list.

### backend/app/core/workspace_root.py · resolve
- refers-to: backend/app/core/workspace_root.py :: resolve
- kind: rationale
- logged: v0.4.0 · 2026-10-30

The one confinement helper every workspace route calls. Refuses (403) an absolute path (posix, backslash, or drive-letter form), any part equal to `..`, and any path whose `realpath` is not equal to or under `realpath(root)`; a NUL or non-string is 400; no open workspace is 409. Parts are split on both slashes and `.` parts dropped, so `a/./b` and `a\b` behave the same on every platform. With `write=True` it also refuses (403) when any part of the request, or of the resolved path relative to the root, is `.git`: the second check stops a symlink inside the workspace pointing into a `.git` folder. `follow=False` (rename source and destination, delete) resolves only the parent and keeps the last name, so a symlink can be renamed or removed as a link without being followed; the parent still has to be inside the root. Reads of `.git` stay allowed (only the tree listing hides it).

### backend/app/core/workspace_root.py · HIDDEN_NAMES
- refers-to: backend/app/core/workspace_root.py :: HIDDEN_NAMES
- kind: explainer
- logged: v0.4.0 · 2026-10-30

`.git, node_modules, __pycache__, .venv, venv, target, dist`: hidden from the tree listing and skipped by search (both engines). Listing-only: a path inside them can still be read by name (except writes into `.git`). Edit the tuple to change it.

### backend/app/routers/workspace.py · isFormRepo and branch
- refers-to: backend/app/routers/workspace.py :: _is_form_repo
- kind: explainer
- logged: v0.4.0 · 2026-10-30

True when CLAUDE.md or AGENTS.md (first 64 KiB) names one of formvis, formcut, formwav, formslot, formhub, formnodal, formbend, formai, subform as a whole word, or package.json `name`, or Cargo.toml `[package] name`, starts with `form` or is `subform`. The guide-file words are an explicit list, not a `form*` pattern, because "format" and "formal" would match. Branch is `git rev-parse --abbrev-ref HEAD` in the root; a folder inside a bigger repo reports that repo's branch; a repo with no commit, or no git on PATH, gives null; a detached HEAD gives "HEAD".

### backend/app/routers/workspace.py · read and write
- refers-to: backend/app/routers/workspace.py :: read_file, write_file, _atomic_write
- kind: rationale
- logged: v0.4.0 · 2026-10-30

Read: 415 with `{"detail"}` for over 4 MiB, a NUL in the first 8 KiB, or bytes that are not UTF-8. Write: expectedMtime compares with a 1e-6 s tolerance (a JSON round trip of a Python float is exact; the tolerance only forgives other clients); a missing file with an expectedMtime is 409 (deleted behind the editor's back). The temp file (`.sf-*.tmp`) is made in the target's folder so `os.replace` is atomic on one volume; it is fsynced, takes the old file's mode (or `0666 & ~umask` for a new file, because `mkstemp` makes 0600), and is removed on any failure. Writing through a symlink inside the workspace replaces the real target file. Text is encoded as given: line endings are never changed.

### backend/app/routers/workspace.py · delete, rename, mkdir
- refers-to: backend/app/routers/workspace.py :: delete, rename, mkdir
- kind: explainer
- logged: v0.4.0 · 2026-10-30

Replies are `{"path"}`, `{"from","to"}`, `{"path"}`. delete: a file or symlink is unlinked, an empty folder removed, a non-empty folder 409, the root 400. rename: destination existing is 409 (never overwrites), destination parent must exist (404). mkdir: creates intermediate folders, 409 if it exists. Substrata's recursive `rmtree` delete is deliberately not ported.

### backend/app/routers/workspace.py · search
- refers-to: backend/app/routers/workspace.py :: search, _rg_search, _py_search
- kind: rationale
- logged: v0.4.0 · 2026-10-30

Ported from substrata routers/workspace.py (MIT, owner's), reshaped to the contract. ripgrep runs with `--hidden --no-ignore` plus `--glob !name` for each hidden name so it agrees with the Python fallback, which has no .gitignore support; `case=0` is `--ignore-case`, `regex=0` is `--fixed-strings`. Output is streamed and the process killed once limit+1 hits exist, which is what sets `truncated`; a 15 s timer kills a runaway search. Column is converted from rg's byte offset to a character count. The Python fallback skips symlinks, files over 4 MiB, binary files and non-UTF-8 files, and its glob matches the relative path or the bare name. Limit is clamped to 1..1000; an invalid regex is 400 (rg's first stderr line, or the Python `re` error); results are not sorted (rg is parallel). Text is stripped and cut to 240 characters.

### backend/app/routers/secrets.py · keyring store
- refers-to: backend/app/routers/secrets.py :: router
- kind: rationale
- logged: v0.4.0 · 2026-10-30

Values live only in the system keyring under service "subform". `secrets-index.json` in the data folder holds names only, because keyring cannot list. The PUT body is parsed by hand (not a pydantic model) so a malformed body can never be echoed back in a 422 that contains the submitted input. Any KeyringError (including NoKeyringError, which is what a container without a backend raises) becomes 503 `{"detail":"no system keyring"}`; the index is changed only after the keyring call succeeded. DELETE of a name the keyring does not hold is still 204 and drops the name from the index. A value is 1 to 65536 characters.

### backend/app/main.py · routers
- refers-to: backend/app/main.py :: include_router
- kind: explainer
- logged: v0.4.0 · 2026-10-30

workspace and secrets routers mounted under /api, behind the existing LocalGuard like every route. Version bumped to 0.4.0 in app/__init__.py.

### backend/app/routers/workspace.py · removed-code
- refers-to: backend/app/routers/workspace.py :: browse, locate, configure, upload
- kind: removed-code
- logged: v0.4.0 · 2026-10-30

Substrata's /browse, /locate, /upload and the plugin and skill loading in /configure are not ported: the folder picker is the desktop shell's, there are no plugins here, and upload is not in the contract.

## Review fixes (v0.4.1)

### backend/app/routers/workspace.py · hardening

- refers-to: backend/app/routers/workspace.py :: open_workspace, write_file, rename, search, _regular
- kind: rationale
- logged: v0.4.1 · 2026-10-30

From the fresh-context review, each reproduced first. The Form-repo probe reads CLAUDE.md, AGENTS.md, package.json and Cargo.toml only when they are regular files of at most 1 MiB, and runs in the thread pool: a FIFO named CLAUDE.md used to block the whole engine. Writes over 8 MiB are 413 (checked on Content-Length and on the text). `create: true` refuses an existing path with 409 so New File never truncates a file; null `expectedMtime` without `create` still means overwrite (the editor's Overwrite after a conflict). A read-only file is 403 instead of being replaced. Rename into itself or under itself is 409, and other OS errors from rename are 409, not 500. Malformed JSON is 400 on every route. A NUL in the query or glob is 400. ripgrep skips files over 4 MiB (`--max-filesize 4M`), matching the read limit. Without ripgrep a regular-expression search is refused with 400, because Python's `re` has no timeout and a hostile pattern could pin the engine; plain-text search still works.

### backend/app/routers/secrets.py · names

- refers-to: backend/app/routers/secrets.py :: _check
- kind: rationale
- logged: v0.4.1 · 2026-10-30

Names are checked with `fullmatch`: `$` in `match` accepts a trailing newline.

### backend/app/core/workspace_root.py · case of .git

- refers-to: backend/app/core/workspace_root.py :: resolve
- kind: rationale
- logged: v0.4.1 · 2026-10-30

On a case-insensitive file system (macOS default, Windows) a write to `.GIT/config` reaches the git folder, so the protected-name check compares lowercased parts. On Linux `.GIT` is a different folder and is refused too, which costs nothing.

### backend/app/routers/debug.py · relay

- refers-to: backend/app/routers/debug.py :: debug_ws
- kind: explainer
- logged: v0.7.0 · 2026-10-30

GET /api/debug/adapters reports root, and per adapter: available, python (the debuggee's), adapterPython, debugpy version, source (workspace venv or system), the probed candidates and, when missing, the exact install command for the python that would run the program. WS /api/debug/ws: one session at a time (a second connection gets the event subform/busy and close code 4409), no open workspace or no debugpy gets subform/unavailable with the install hint and close 4404. Messages are DAP JSON as text frames, framed with Content-Length towards the adapter and unframed back. Engine shutdown calls core.debug.shutdown from the lifespan, after terminals. The route sits behind LocalGuard like every other.

### backend/app/routers/lsp.py · _answer

- refers-to: backend/app/routers/lsp.py :: _answer
- kind: warning-context
- logged: v0.7.0 · 2026-10-30

The relay answers three server-to-client requests itself (client/registerCapability, client/unregisterCapability, window/workDoneProgress/create get a null result; workspace/configuration gets a list of nulls). @codemirror/lsp-client answers every server request with MethodNotFound, which makes the native TypeScript server and pyright log failures. Everything else passes through untouched.

### backend/app/routers/git.py · CommentBody.hunk

- refers-to: backend/app/routers/git.py :: CommentBody
- kind: rationale
- logged: v0.7.0 · 2026-10-30

review5 L4: `hunk` was unbounded and is stored in sessions.json (200 kept). It is capped at 200000 characters. The size of whole diff output is still capped only per file text; not done.

### backend/app/routers/git.py · push

- refers-to: backend/app/routers/git.py :: push
- kind: rationale
- logged: v0.7.0 · 2026-10-30

A refused plain push answers like a refused sign-and-push: `detail` plus `ok`, `check`, `output` in the body, so the window can show the check line.

### backend/app/routers/git.py · WorktreeFileBody

- refers-to: backend/app/routers/git.py :: WorktreeFileBody
- kind: rationale
- logged: v0.7.1 · 2026-10-30

review LOW: `text` had no length limit, so a very large body was parsed and held before the engine's own 8 MiB refusal. It now has `max_length` of 8 * 1024 * 1024 characters, so the model rejects an oversized body with a 422 first; the byte-length check in `write_worktree_file` still covers multi-byte text. Sign and Push: a refusal because the range holds a commit by someone other than the stored identity or the session's agent identity uses the same `detail` plus `ok`, `check`, `output` body as before.

### backend/app/routers/lsp.py · lsp_ws

- refers-to: backend/app/routers/lsp.py :: lsp_ws
- kind: warning-context
- logged: v0.7.1 · 2026-10-30

review M1: the `serverStarted` send was outside the try/finally, so a client that dropped right after the upgrade left the spawned server running. Everything after spawn is now inside the try, and the finally stops the process (shielded from cancellation). Verified: a reset right after accept leaves no process and `running` stays 0. A server refused by the cap or for being unavailable gets a close code (4409 for the cap) with the reason text. `?trust=1` on the socket lets a workspace-local server run; without it only system servers do.

### backend/app/routers/debug.py · debug_ws, relay

- refers-to: backend/app/routers/debug.py :: debug_ws
- kind: rationale
- logged: v0.7.1 · 2026-10-30

review M3, M4, M6 and LOW: `?trust=1` on the debug socket lets the workspace venv python run (probe, adapter, debuggee); `GET /api/debug/adapters` never runs it. The unavailable answer reuses the resolved result instead of calling `describe` again on the event loop (a 2 s python no longer stalls other requests: worst concurrent poll 0.03 s). The relay uses the `ALLOWED` list, clears the debuggee on exited and terminated, and closes with 4500 after an `adapterError` event if the adapter sends an over-long header line.

### backend/app/routers/media.py · media_raw, media_info

- refers-to: backend/app/routers/media.py :: media_raw, media_info, _file
- kind: warning-context
- logged: v0.8.0 · 2026-10-30

Read-only bytes for the preview tabs. The path goes through `workspace_root.resolve` (no `..`, no absolute path, realpath must stay inside the open workspace, so a symlink out is refused) and only an allowlist of image, video, audio and PDF extensions is served; anything else is 415, so this route cannot be used to read source or secrets. Starlette's FileResponse supplies Range (206, 416), ETag and Last-Modified, which video seeking needs; the route answers GET and HEAD behind LocalGuard like every route. Every response is `nosniff`; all but PDF also carry a sandbox Content-Security-Policy so an svg opened directly in the webview cannot run script (it is only ever used through an img tag). A PDF cannot carry sandbox because the viewer would not load. `Cache-Control: no-cache` makes the browser revalidate, and the window adds `v=mtime` to its URLs.

### backend/app/routers/graph.py · graph

- refers-to: backend/app/routers/graph.py :: graph
- kind: explainer
- logged: v0.8.0 · 2026-10-30

`GET /api/graph?sig=` returns the workspace file graph (nodes as path, size, mtime; edges as index pairs importer to imported) or `{unchanged: true, sig}` when `sig` matches. No open workspace is 409 through `workspace_root.Refused`. The computation and its bounds are described in backend/app/services/HASHOUT_LOG.md under services/graph.py.

### backend/app/routers/workspace.py · browse, get_recent, _state

- refers-to: backend/app/routers/workspace.py :: browse, get_recent, _recent_row, _git_summary, _local_tools, _state
- kind: rationale
- logged: v0.8.0 · 2026-10-30

`GET /api/workspace/browse` lists any absolute directory for the window's own folder and file picker (the browser build has no native dialog). It only scandirs: nothing is opened, read or run, symlinks are followed only to decide folder or file, dot names are left out unless `hidden=true`, files are left out unless `files=true`, and the answer is capped at 5000 entries. It sits beside the workspace routes but does not use the workspace guard on purpose, because choosing a workspace has to reach outside the current one. `get_recent` now adds `branch`, `changed` (tracked files with changes, from one `git status --porcelain -b -uno` with a 2 s limit, four at a time), `formRepo` and `missing` per row, so Home can show branch and status without opening each folder. `_state` carries `localTools`: names of workspace-local language servers and the workspace venv python that exist on disk. It only looks at files; the window asks the person before the engine is told `trust=1`.

### backend/app/routers/mcp.py · mcp_post

- refers-to: backend/app/routers/mcp.py :: mcp_post, mcp_other, _token
- kind: rationale
- logged: v0.10.0 · 2026-10-30

`POST /mcp` (no `/api` prefix, so MCP clients use the plain path; GET and DELETE are 405) is Streamable HTTP with JSON replies, the shape formslot uses. LocalGuard already runs for it. Auth is a second layer: no token is 401, an unknown token 403. A token is the window token or a live session gate token (`mcp_tools.principal`); the token is read from `Authorization: Bearer`, `X-Subform-Session` (what the gate hook sends) or `X-Subform-Window`. It is deliberately not the CORS-origin route that hands out the window token: the stdio launcher has no window origin and must not be able to get one, so an agent only ever holds its own session token. Body is capped at 1 MiB, batches at 20. The `initialize` answer issues an `Mcp-Session-Id` that is never required back.

### backend/app/routers/create.py · router

- refers-to: backend/app/routers/create.py :: router, clone, job, cancel, options, port, app
- kind: rationale
- logged: v0.10.0 · 2026-10-30

Every route of the Create actions sits behind `require_window`, so a local agent or script without the window token cannot clone, scaffold or probe ports; the window gets the token from `POST /api/window-token` like the formslot actions. `POST /api/create/clone` starts a job and returns it, `GET /api/create/jobs/{id}` is the poll, `POST /api/create/jobs/{id}/cancel` stops it. `GET /api/create/options?dest=` gives the kinds, a suggested free port block, whether formslot was found and the identity the first commit will use; `GET /api/create/port?base=&dest=` checks one block; `POST /api/create/app` scaffolds. Failures are `Refused` from the service mapped to HTTP status codes.

### backend/app/routers/workspace.py · _rg_search excludes

- refers-to: backend/app/routers/workspace.py :: _rg_search
- kind: rationale
- logged: v0.10.0 · 2026-10-30

`_rg_search` takes an optional `excludes` tuple of extra `--glob '!x'` patterns. The window's search passes none and behaves as before; the MCP search passes dotenv and metadata patterns (see the services log, M2).

### backend/app/routers/create.py · port

- refers-to: backend/app/routers/create.py :: port
- kind: rationale
- logged: v0.10.0 · 2026-10-30

The port route resolves the destination and checks the block in the threadpool, because both touch the disk and the sibling scan could block (see the services log, M5). The `/create/*` routes still depend on `require_window`, so they are behind the window token like the formslot actions.

### backend/app/routers/formslot.py · add_gate_note, list_gate_notes

- refers-to: backend/app/routers/formslot.py :: add_gate_note, list_gate_notes
- kind: rationale
- logged: v0.11.0 · 2026-10-30

`POST /api/gates/notes` takes the per-session token like `POST /api/gates` (the Bash PostToolUse hook records a file written by Bash that overlaps a slot). `GET /api/gates/notes?session=` has LocalGuard only, like `GET /api/gates`, and returns repository-relative paths, slot ids and the formslot text; nothing owner-only changes state. See the services log, gate_hook.py (Bash tool, PostToolUse).

### backend/app/routers/formslot.py · list_gate_notes

- refers-to: backend/app/routers/formslot.py :: list_gate_notes
- kind: rationale
- logged: v0.11.0 · 2026-10-30

review L7. `GET /api/gates/notes` now needs the window token (`require_window`) and answers `gates.live_notes`, which drops notes whose file is clean or committed. The earlier entry above that says it has LocalGuard only is superseded. Caller change needed outside this scope: `bashNotes` in frontend/src/io/sessions.ts must use the `owner` helper from io/window-token.ts instead of `request`, or the badge text reads as none.

### backend/app/routers/terminal.py · terminal_env, inherited_env

- refers-to: backend/app/routers/terminal.py :: terminal_env, inherited_env, PARENT_DROP, PARENT_KEEP
- kind: rationale
- logged: v0.13.0 · 2026-10-30

A Claude Code session started from a terminal tab inherited the engine's environment, and when the engine itself ran under Claude Code that carried the parent's markers (`CLAUDE_CODE_SESSION_ID`, `CLAUDECODE`, `CLAUDE_CODE_ENTRYPOINT` and the rest of `CLAUDE_CODE_*`, `CCR_*`, `AI_AGENT`, a few `CLAUDE_*` helpers). The child then reported the parent's session id in hook payloads until `/clear` and said "Transcript saving is off". `inherited_env` drops every key with those prefixes and keeps `CLAUDE_CONFIG_DIR` plus a short list of configuration and provider keys (`CLAUDE_CODE_OAUTH_TOKEN`, `CLAUDE_CODE_USE_BEDROCK`, `_VERTEX`, `_FOUNDRY`, the skip-auth switches, git-bash path, client certificate keys, a few size and model settings). `CLAUDE_SESSION_*` is not dropped on purpose: `CLAUDE_SESSION_INGRESS_TOKEN_FILE` is how this machine's Claude Code authenticates, and a session id marker is not named that way. Checked with a real interactive session: the child's environment had no `CLAUDE_CODE_*`, `CLAUDECODE`, `CCR_*` or `AI_AGENT` key, its transcript was written under its own id (602287d0-..., not the parent's 5075d72d-...), and the parent's id appears nowhere in it. Shell tabs get the same environment, so a `claude` started by hand in one is also its own session. A user who needs another inherited key must set it in the terminal.

### backend/app/routers/terminal.py · inherited_env, _parent_marker, PARENT_DROP_EXACT, PARENT_DROP_GLOB, PARENT_DROP_PREFIX, PARENT_KEEP

- refers-to: backend/app/routers/terminal.py :: inherited_env, _parent_marker, PARENT_DROP_PREFIX, PARENT_DROP_EXACT, PARENT_DROP_GLOB, PARENT_KEEP
- kind: rationale
- logged: v0.13.0 · 2026-10-30

The whole `CLAUDE_CODE_` prefix was dropped, which also removed the user's own configuration (telemetry, compaction window, extra body, provider switches, OAuth token). Now only session and IPC markers are dropped: `CLAUDECODE`, `CLAUDE_CODE_ENTRYPOINT`, `CLAUDE_CODE_SESSION_ID`, `CLAUDE_CODE_CONTAINER_ID`, `CLAUDE_CODE_WORKER_EPOCH`; the prefixes `CCR_`, `AI_AGENT` and the older `CLAUDE_AUTO`, `CLAUDE_AFTER_`, `CLAUDE_EFFORT`, `CLAUDE_PID`, `CLAUDE_PROJECT_`, `CLAUDE_INTERNAL_`, `CLAUDE_ENABLE_`, `CLAUDE_CHROME_`, `CLAUDE_CLIENT_`, `CLAUDE_ADDITIONAL_`; and, for names starting with `CLAUDE`, the patterns `*_SSE_PORT`, `*_SESSION_*`, `*_SESSION`, `*_WEBSOCKET_*`, `*_REMOTE*`, `*_CCR_*`, `*_MESSAGING_*` (the last three cover the remote-control and messaging socket and token markers; the patterns are limited to `CLAUDE*` names so `XDG_SESSION_ID` and `DBUS_SESSION_BUS_ADDRESS` stay). Intentionally forwarded: `CLAUDE_CODE_OAUTH_TOKEN` (the user's own login for the child `claude`, same user and machine as the shell it was typed in), `CLAUDE_CODE_USE_*` and the Bedrock, Vertex and Foundry skip-auth switches, `CLAUDE_CODE_CLIENT_CERT`/`KEY`/`KEY_PASSPHRASE`, `CLAUDE_CODE_API_KEY_HELPER_TTL_MS`, `CLAUDE_CODE_DISABLE_*`, `CLAUDE_CODE_ENABLE_TELEMETRY`, `CLAUDE_CODE_AUTO_COMPACT_WINDOW`, `CLAUDE_CODE_EXTRA_BODY`, `CLAUDE_CODE_MAX_OUTPUT_TOKENS`, `CLAUDE_CODE_SUBAGENT_MODEL`, `CLAUDE_CODE_SHELL`, `CLAUDE_CONFIG_DIR`, and `CLAUDE_SESSION_INGRESS_TOKEN_FILE` (listed in `PARENT_KEEP` because `*_SESSION_*` would match it and it is how this machine's Claude Code authenticates). They are forwarded because a user who set them wants the sessions and shells subform starts to behave the same way; the cost is that a secret in those variables reaches the child process and anything the child runs, which is already true of the shell the user would have used. A variable set by the host that is not on the drop list (feature flags such as `CLAUDE_CODE_ARTIFACT_*`, account and organization ids) is forwarded too; the child session id check still holds because the id and entrypoint markers are gone. Checked on this machine's real environment: every session, remote, CCR and messaging marker present is dropped, 68 other `CLAUDE_CODE_*` keys are kept, and a set of sample user variables (telemetry, compaction window, extra body, disable, use-bedrock, OAuth token) survives.

### backend/app/routers/formslot.py · onboard

- refers-to: backend/app/services/formslot.py :: onboard, _connected, _version
- kind: rationale
- logged: v0.14.0 · 2026-10-31

GET /api/formslot/onboard is read-only (LocalGuard only). It reports the binary (the existing resolver), its version (`--version`, cached by path and mtime), the service (existing discovery), the data folder and whether it exists, corpus names, and for the open workspace `indexed` (a corpus path contains it, false while the service is down) and `connected`. Connected is not read from `formslot install --dry-run` alone: v0.13.0 prints "would change" for the hooks of an already connected repository, and exits 1 ("the merge would change the existing value of hooks") when the installed hooks differ from what it would write (a different binary path after setup), so the exit code and the hooks lines mean nothing here. Connected needs the repository's `.claude/settings.json` to hold formslot hooks, `.mcp.json` to list the formslot server, and the dry run not to report the `.mcp.json` as created. The dry run writes nothing.

### backend/app/routers/formslot.py · onboard token and cache

- refers-to: backend/app/routers/formslot.py :: onboard; backend/app/services/formslot.py :: onboard, _onboard
- kind: rationale
- logged: v0.14.0 · 2026-10-31

Review follow-up. The route now needs the window token (require_window; the window calls it through `owner`), because each call can spawn `formslot --version` and `formslot install --dry-run`. The answer is cached for 2 s per (binary, workspace, data folder) behind a lock, so a burst of Home refreshes runs the subprocesses once. 2 s is short enough that the refresh after a launched terminal exits sees the new state.

### backend/app/routers/harness.py · harness export and import

- refers-to: backend/app/routers/harness.py :: export, import_harness, summary
- kind: rationale
- logged: v0.14.0 · 2026-10-30

Ported from substrata `backend/app/routers/harness.py` (MIT, the owner's) with the folder renamed from `.substrata` to `.subform`. Differences: the substrata router read and wrote through its workspace object; this one walks `<workspace>/.subform` with os.walk, skips symlinked files and folders, reads text only (a file over 400,000 bytes or not valid UTF-8 is reported in `skipped`, not sent), and stops at 500 files. Import is an owner-only state change, so it depends on `require_window` (the window token); export and the new `summary` (file counts per group, used by the System dialog) are read only. Every import path must start with `.subform/` and goes through `workspace_root.resolve(write=True)`, so parent references, absolute paths, symlink escapes and the `.git` folder are refused; the whole plan is validated (including a 4,000,000 byte total) before the first file is written, and each file is written through a temp file and `os.replace`. Substrata reloaded its skills after an import; subform has no in-engine skill registry, so the window raises `subform:harness-imported` and the extensions that read `.subform` refresh on it.

### backend/app/routers/runs.py · routes

- refers-to: backend/app/routers/runs.py :: router; backend/app/services/runs/HASHOUT_LOG.md
- kind: explainer
- logged: v0.14.0 · 2026-10-30

Merges substrata's `run.py` and `runs.py` under `/api/runs` and adds `/api/presets/graphs` from `presets.py`. Reads are open to the local window and agents; every change (start, rerun, resume, cancel, delete, approve or deny, preset install) needs the window token, because starting a run spends the user's claude quota and may write files. The reasoning for the engine, the model call and the expression evaluator is in `backend/app/services/runs/HASHOUT_LOG.md`.

### backend/app/routers/harness.py · import preview and group rules

- refers-to: backend/app/routers/harness.py :: _plan, preview, import_harness
- kind: warning-context
- logged: v0.14.0 · 2026-10-30

Review finding: the first import wrote anything under `.subform/`, but other features execute or trust parts of that tree (plugins run code, runs and cogentics hold records the engine trusts as its own). Import is now two steps over one planner `_plan`: `POST /api/harness/preview` returns the manifest (path, group, bytes, action write, overwrite, skip or refuse, reason) and writes nothing; the window shows it in a dialog and only a click on Import sends `POST /api/harness/import`, which recomputes the same plan and writes it, so a stale preview cannot widen what is written. Groups `runs` and `cogentics` are skipped always. Group `plugins` is refused unless the request carries `trust=1`; trust is a window preference (`io/trust.ts`), not engine state, so the window passes it the way the plugins and cogentics routes already take it. Entries outside `.subform/` are listed as skipped. Path confinement, size limits and atomic validation before the first write are unchanged.

- refers-to: backend/app/routers/runs.py :: StartRun, RerunBody, Decision, _begin, decide, approvals
- kind: warning-context
- logged: v0.14.0 · 2026-10-30

Security review changes to `/api/runs`: the start and rerun bodies carry `trusted`, and claude mode or any graph with a tool node answers 403 without it (checked in `_begin`, server side). `GET /api/runs/approvals` lists every pending park (id, run_id, node, tool, arguments, diff); `POST /api/runs/approvals/{run_id}` needs `{approval: <park id>, approved}` and answers 404 for an unknown park; a body without `approval` is a 422, which breaks the older callers in `extensions/approvals` and the recipes bridge until they send the id. `POST /runs/{id}/resume` takes an optional `park`. Graph errors from path checks answer 403. History is read from the data directory, not the workspace; the earlier note about `.subform/runs` is superseded.

### backend/app/routers/terminal.py · create_owned_terminal

- refers-to: backend/app/routers/terminal.py :: TerminalOwned, owned_argv, create_owned_terminal; frontend/src/io/terminals.ts :: createOwnedTerminal
- kind: rationale
- logged: v0.15.0 · 2026-10-30

`POST /api/terminals/owned` starts a terminal for the owner's own commands (the Home formslot card) with no workspace open. It needs the window token (`require_window`), which a page without the token, and so an agent session, does not have. The folder is always the user's home folder (`~`), never a body field, so `confine()` and its workspace rule are untouched for every other route. The body is an argv list, not a typed line: the first element must be an absolute path of an existing executable file (on Windows it goes through `binres.windows_argv`, the family finder's `start_argv`: an npm, pnpm or bun shim runs as its script or program, any other `.bat` or `.cmd` is wrapped in `%COMSPEC% /c` and refused when an element holds `& | < > ^ ( ) ! %` or a double quote; see `backend/app/core/HASHOUT_LOG.md`, agent_lookup 1.1.0), no element may hold a control character or exceed 2048 characters, and at most 16 elements. The program is spawned directly with that argv, so nothing is parsed by a shell and the old timing hack (wait for the socket, then type) is gone. The terminal is an ordinary shell-kind terminal for listing, attaching, resizing and killing, and it ends when the program ends. This is as powerful as the owner already is (the shell terminal runs anything), so the window token is the whole gate.

### backend/app/routers/terminal.py · window token on terminal routes

- refers-to: backend/app/routers/terminal.py :: create_terminal, delete_terminal, terminals_ws; frontend/src/io/terminals.ts :: createTerminal, deleteTerminal, TerminalSocket.connect
- kind: warning-context
- logged: v0.15.0 · 2026-10-30

Review finding: LocalGuard lets a request with no Origin through, so an agent session holding only its gate token could open a shell in the workspace (skipping the Bash gate), attach to and type into the owner's terminals, or delete them. `POST /terminals` and `DELETE /terminals/{id}` now carry `require_window`. The WebSocket honours nothing until its first message is `{t: "auth", token}` with the window token (constant-time compare); a wrong token, or any other message first, closes it with code 4403. The window client sends the auth message on open before it attaches or sets the socket up, and forgets its cached token when a socket closes without ever coming up so a rotated token is refetched. Listing (GET) stays open. The engine's own session launches call `launch()` directly and never use these routes, so interactive and headless agent sessions are unchanged.

### backend/app/routers/presets.py · unified presets and the aliases

- refers-to: backend/app/routers/presets.py :: router; backend/app/routers/graphs.py :: _preset, presets; backend/app/routers/runs.py :: graph_presets, graph_preset, install_preset; backend/app/main.py :: presets_router
- kind: rationale
- logged: v0.16.0 · 2026-10-30

`/api/presets`, `/api/presets/{group}`, `/api/presets/{group}/{name}` and `POST /api/presets/{group}/{name}/install` (window token; `trust` and `replace` query flags) are the one presets service; see `services/presets/HASHOUT_LOG.md`. The router is included before the graphs and runs routers. `/api/graphs/presets` and its install stay in `graphs.py` as aliases whose reads now go through the service (the saved-graph install keeps its response shape for the Studio). The three `/presets/graphs` routes still defined in `runs.py` are now shadowed by the unified router because it is registered first; they are dead code to delete when `runs.py` is next edited (sf-runs3 owned it this turn). The Studio list now reads `/api/presets/graphs` (`frontend/src/io/studio.ts`, one line); its install still posts to the alias.

### backend/app/routers/runs.py · the three shadowed /presets/graphs routes removed

- refers-to: backend/app/routers/runs.py :: graph_presets, graph_preset, install_preset (removed)
- kind: removed-code
- logged: v0.18.1 · 2026-11-22

The entry above left three routes in `runs.py` to delete at its next edit. The presets router is included first, so `/api/presets/{group}` with `group` = `graphs` always answered and these never ran. Removed, with the `presets` name from the import of `app.services.runs`:

- `GET /presets/graphs` → `return {"presets": presets.list_presets()}`
- `GET /presets/graphs/{name}` → `presets.read_preset(name)`, 404 `no graph preset {name}` when missing
- `POST /presets/graphs/{name}/install` (window token) → `_root()`, `presets.install(name)`, `ws.Refused` to its status, `rt.GraphError` to 403, 404 when missing, `{"installed": rel}`

`app/services/runs/presets.py` stays: the presets service reads through it. Run after the removal with a made-up data folder: `GET /api/presets/graphs` answers 200 with the list, and `POST /api/presets/graphs/<name>/install` without the window token answers 403.

### backend/app/routers/sessions.py, git.py, workspace.py · window token on every owner change

- refers-to: backend/app/routers/sessions.py :: create, resume, stop, delete; backend/app/routers/git.py :: OWNER, worktree_file, hunks, stage, unstage, discard, commit, set_identity, snapshot, rewind, comments, push, sign_and_push; backend/app/routers/workspace.py :: OWNER, open_workspace, delete_recent, write_file, mkdir, rename, delete
- kind: warning-context
- logged: v0.19.0 · 2026-11-22

Owner decision Q7: every owner-only change needs the window key. Before this entry none of these 22 routes carried `require_window`; LocalGuard admits a request with no Origin, so an agent session (or any local program) holding nothing could commit, push, rewrite the git identity, rewind, discard, write or delete files in the main workspace, open another folder, or stop and delete sessions. Each now carries `require_window` (`dependencies=OWNER` in `git.py` and `workspace.py`, `Depends(require_window)` inline in `sessions.py`). Reads (GET) stay open.

Session scope was considered and not built. An agent session reaches the engine only through `/api/gates`, `/api/gates/notes`, `/api/gates/waived` and `/api/gates/{id}/wait` (`services/gate_hook.py`) and through `POST /mcp` with its bearer (`formsubstrate_mcp.py`); the MCP tools in `services/mcp_tools.py` call `gitops` and helper functions of `routers/workspace.py` in process and never these routes over HTTP. No session calls any route listed above, so no session token is accepted on them. Review comments are written by the window into a session, not by the session.

Removed from `sessions.py :: create`, now redundant because the route needs the token: the parameter `window: str | None = Header(default=None, alias=WINDOW_HEADER)` and the line `trusted = body.trusted and bool(window) and secrets.compare_digest(window.encode("utf-8"), WINDOW_TOKEN.encode("utf-8"))`; `body.trusted` is passed as is. With them went the imports `secrets`, `Header` and `WINDOW_HEADER, WINDOW_TOKEN`.

Run with a made-up data folder and TestClient: each of the 22 routes answers 403 without `X-FormSubstrate-Window` and a non-403 status (200, 400, 404 or 409 for the made-up bodies) with it; an opened made-up folder took a file write, mkdir, rename and delete with the token and refused the write without it.

### backend/app/routers/mcp.py · mcp_post refuses an unsupported MCP-Protocol-Version and batches under 2025-06-18

- refers-to: backend/app/routers/mcp.py :: mcp_post, VERSION_HEADER, BATCHLESS; backend/app/services/mcp_tools.py :: VERSIONS, handle (initialize)
- kind: rationale
- logged: v0.21.0 · 2026-11-22

Milestone E, from the E4 investigation of 22 November. Both 2025 revisions say a server MUST answer an unsupported `MCP-Protocol-Version` with 400; `mcp_post` never read the header, so `1900-01-01` was served. It now reads it after the body is parsed (so the answer carries the request's own id, or null for a batch or a bad id) and answers 400 with JSON-RPC `-32600` and "unsupported MCP-Protocol-Version X; Substrate follows 2025-11-25 and 2025-06-18; send initialize", the value clipped to 40 printable characters. It is never `-32020` or `-32022`: those mark a 2026-07-28 server and stop the SDKs' fallback to `initialize`. No header is accepted, as before. `server/discover` and unknown methods keep `-32601` inside HTTP 200, because a 404 with `-32601` reads as a modern answer under 2026-07-28. A batch is refused with 400 and `-32600` when the header names 2025-06-18 or newer (2025-06-18 removed batching); without a header or with 2025-03-26 it is served as before.

`VERSIONS` lost `2024-11-05`, so `initialize` no longer echoes it and the header refuses it; `PROTOCOL` stays `2025-06-18`. The `Mcp-Session-Id` header the `initialize` answer carried was read by nothing (grep over the engine, window and shell) and is gone; the line removed from `handle` was `extra["Mcp-Session-Id"] = uuid.uuid4().hex`. The `import uuid` at the top of `mcp_tools.py` is now unused and was left because the import block was outside this edit; remove it at the next edit of that file. The 401 and 403 messages now name `FORMSUBSTRATE_MCP_TOKEN` and the Preferences card.

Run from /tmp with a made-up data folder and TestClient: header `1900-01-01` and `2024-11-05` answered 400 with `-32600` and the id; `2025-06-18` and no header answered 200; `server/discover` 200 with `-32601`; a batch with `2025-06-18` 400, with `2025-03-26` and without a header 200.

### backend/app/routers/mcp_clients.py · approved MCP clients outside Substrate

- refers-to: backend/app/routers/mcp_clients.py :: list_clients, add_client, remove_client; backend/app/services/mcp_clients.py :: create, revoke, find, list_clients; backend/app/services/mcp_tools.py :: principal, call_tool; backend/formsubstrate_mcp.py :: main, forward, NOT_ADMITTED; backend/app/main.py
- kind: warning-context
- logged: v0.21.0 · 2026-11-22

Owner decision Q8: MCP clients outside Substrate get access with a token the person approves in the window, shown once. `GET /api/mcp-clients` (id, name, created, lastUsed; never a hash), `POST /api/mcp-clients` with `{"name"}` (1 to 80 characters after control characters are folded; at most 50 clients; answers `{client, token}` with `Cache-Control: no-store`, the one time the token leaves the engine) and `DELETE /api/mcp-clients/{id}` (204, 404 for an unknown id). The router carries `require_window` on every route. The service keeps `mcp-clients.json` in the data folder through `secret_store._write_private` (mode 0600, written to a temporary file and replaced), holding id, name, created, lastUsed and the SHA-256 of the token; the token itself is never stored or logged. Tokens start with `fsmcp_`, so `find` skips the hash for any other token. The file is cached by path, mtime and size, so a request costs one `stat`. `lastUsed` is written at most once a minute per client (a monotonic time in memory); a failed write only logs the client id. A file that does not parse admits no client and logs one line without its content.

`principal` checks the window token, then the session tokens, then the client list, and answers `{"kind": "client", "session": None, "client": id}`. Scope is enforced at the top of `call_tool`, not in the tool bodies, and computed from `TOOLS`: a client may call a tool whose `annotations.readOnlyHint` is `True` and whose name does not start with `terminal_`; anything else is an `isError` result naming the tools a client may use. A `session` argument is refused on every tool but `session_status`, so a client reads the open workspace and sees sessions through `session_list` and `session_status` like the window does, but not their worktrees. Tools added later fall under the rule by their annotations; a new tool that reads a session worktree through some other argument name would not be caught by the `session` check, so name such arguments `session`. `tools/list` still lists every tool for a client.

The stdio launcher sends `FORMSUBSTRATE_GATE_TOKEN`, or `FORMSUBSTRATE_MCP_TOKEN` when that is empty. On 401 or 403 it answers each request id with `-32001` and a message telling the person to add a client in Preferences, Agents, MCP clients, and prints the same line to stderr; before, it relayed the engine's body, whose id was null.

Run from /tmp with a made-up data folder and TestClient: list and create answered 403 without the window key; the token appeared only in the create response; the file held no token and was 0600; with the client token `initialize`, `tools/list`, `session_list`, and on an opened made-up folder `workspace_info`, `file_read` and `workspace_search` worked; `review_comment`, `terminal_tail`, `terminal_list` and `workspace_info` with a `session` were refused; after revoke the token answered 403. The launcher against a live engine on port 5658 with `FORMSUBSTRATE_MCP_TOKEN` answered `initialize` and `tools/list`, and with a wrong token gave the Preferences message.

### backend/app/routers/workspace.py · regular expression search without ripgrep

- refers-to: backend/app/routers/workspace.py :: search, _py_search, _py_found, _py_run, _budget_detail; backend/app/services/textsearch.py :: run, _child, search_files, walk, Filter, glob_regex, compile_pattern
- kind: removed-code
- logged: v0.22.0 · 2026-11-22

Without ripgrep a regular-expression search used to be refused. The removed lines in `search` were `if regex: raise HTTPException(status_code=400, detail="regular expression search needs ripgrep (rg) on this system")`. The reason was that Python's `re` has no timeout and a hostile pattern could pin the engine; the guard now lives in a separate process instead. A regex search (and a regex preview or replace) runs in a child started with the `spawn` method (`multiprocessing.freeze_support()` already runs in `formsubstrate_engine.py`, so the frozen engine can start it), which walks and matches and sends hits back per file over a pipe. Budget: each file over 4 MiB (`READ_MAX`) is skipped, as `--max-filesize 4M` does; the child stops between files after `REGEX_BUDGET` (8 s); the parent waits at most 8 s plus 2 s for start-up, then kills the child, so one catastrophic line cannot hold more than that and the engine's own threads are never stuck in `re`. If the budget ends with hits found they are answered with `truncated: true` and `stopped: true`; with none the answer is 400 "the regular expression ran past its 8 s budget without a result; it may backtrack heavily, or the workspace is large. Make the pattern more specific or narrow the files". A plain-text search stays in-process (an escaped pattern cannot backtrack) under a 15 s budget checked between files, the same number as ripgrep's timer. The child costs a Python start (about 0.3 s) per regex request. Answers keep their shape (`hits`, `truncated`, `engine`) and add `stopped`; `engine` is `rg` or `python`.

The removed body of `_py_search` walked with `os.walk`, pruned folders named in `HIDDEN_NAMES`, matched the glob with `fnmatch.fnmatch(rel, glob) or fnmatch.fnmatch(name, glob)` and split lines with `text.splitlines()`; `import fnmatch` went with it. `_py_search(base, q, regex, case, glob, cap, excludes=())` keeps its name and return value for `services/mcp_tools.py`, which still refuses regex itself when rg is missing (that file is outside this change; drop its refusal when it is next edited).

What matches ripgrep as called by `_rg_search`: hidden files are searched (`--hidden`); `.gitignore` is not read (`--no-ignore`); every name in `HIDDEN_NAMES` and every MCP exclude is an exclude glob that prunes a folder or skips a file of that name at any depth (`--glob !name`); symlinks are not followed; case is `re.IGNORECASE` unless `case` is true; the person's glob is translated the way ripgrep reads one: a glob without a slash matches the file name at any depth, one with a slash is anchored at the workspace root, `**/` matches zero or more folders, `*` and `?` stop at a slash, `[...]`, `[!...]` and `{a,b}` work, and a leading `!` makes it an exclude; globs are case-sensitive. Lines are split on `\n` only and a trailing `\r` is not part of the line, so line numbers agree with ripgrep on files with form feeds or Unicode line separators, which `splitlines` used to count as line breaks. What differs: the dialect is Python's (lookaround and backreferences work; `\p{...}` classes and Rust-only syntax are a 400 "bad pattern"); a file with a NUL in its first 8 KiB, or that is not UTF-8, is skipped, where ripgrep searches non-UTF-8 text lossily and transcodes UTF-16 with a BOM; a `\r` before the newline is not seen by `.` or `$`, where ripgrep without `--crlf` sees it; results come sorted by path instead of in ripgrep's parallel order; a directory-only glob (`src/`) also matches files named `src`. Checked from /tmp with TestClient and `find_bin` returning None (on this machine ripgrep is `/usr/bin/rg`, so the four system folders on PATH did not hide it): groups, case on and off, `src/**/*.ts`, `*.md`, `!*.ts`, a bad pattern 400, and `(a+)+$` against 40 `a` and a `!` answered the budget 400 after 10.0 s, with the next search answered in 0.4 s.

### backend/app/routers/workspace.py · replace across files with a preview

- refers-to: backend/app/routers/workspace.py :: replace_preview, _preview, replace_files, _replace, _held, _replace_query, _refused, _atomic_write; backend/app/services/textsearch.py :: plan_files, apply_many, replace_text, compile_template, digest
- kind: warning-context
- logged: v0.22.0 · 2026-11-22

Two owner routes behind `OWNER` (the window key), both 403 without it. `POST /api/workspace/replace/preview` takes `{q, regex, case, glob, replace, limit?, paths?, full?}` and answers `{files: [{path, hash, size, mtime, hits: [{line, col, before, after, count}], before?, after?}], hits, truncated, stopped, engine}`; it writes nothing. `hash` is the SHA-256 of the file's bytes as read. `before` and `after` per hit are the whole line, stripped and cut to 240 characters; the full file texts come only with `full: true`, which needs `paths` (1 to 20, each through `workspace_root.resolve`), and that is how the window loads one file's diff. `POST /api/workspace/replace` takes the same query plus `files: [{path, hash, lines?}]` (1 to 1000) and answers `{results: [{path, status: written | refused | skipped, reason?, count?, size?, mtime?, hash?}], written, engine}` in the order sent. Matching is per line, as search is, and always uses Python's `re`, also when ripgrep is installed, so a pattern ripgrep accepts but Python does not fails the preview with 400.

The replacement is literal when `regex` is false. With `regex` true it takes `$1` to `$99`, `${n}`, `${name}`, `$&` or `$0` for the whole match and `$$` for a dollar; a reference to a group the pattern does not have is 400 before anything is written; a backslash is literal (there is no `\n` escape). `$12` with only one group reads as group 1 then a literal `2`.

Each file is refused on its own: a path the confinement refuses (outside the workspace, `..`, absolute, `.git` for writes) with the helper's own detail, a file outside the search's glob or under a hidden folder, not a regular file, over 4 MiB, binary, not UTF-8, read only, listed twice, or whose hash differs from the preview's ("changed since the preview"). The texts of all accepted files (at most 64 MiB together) go to one regex child for the new text under the same budget; a file it did not reach is refused with the budget reason. `lines`, when sent, limits the change to those line numbers, so a preview cut short by the limit replaces only what was shown. A file whose confirmed lines no longer match is `skipped`. Files are then written one by one: each is read again and its hash compared just before `_atomic_write` (the same temp file, fsync and `os.replace` as `PUT /workspace/file`, keeping the file's mode), so one file is never half written and a failure leaves the earlier files written and says so. The window between that last read and the replace is not locked. The answer never carries file text except the preview's own `before`, `after` and full texts, and nothing is logged. Checked with TestClient against three files: preview and replace with `foo(\w+)` to `baz$1_${1}`, CRLF kept, a file appended to after the preview refused, `../etc/passwd` refused by the confinement, a binary file refused, no `.sf-` temp files left, and 403 without the window key on both routes.

### backend/app/routers/workspace.py · list_files, _list_files

- refers-to: backend/app/routers/workspace.py :: list_files, _list_files, FILES_MAX, HIDE_MAX; frontend/src/io/workspace.ts :: listFiles; frontend/src/ui/palette/files.ts :: FileIndex.run
- kind: rationale
- logged: v0.22.0 · 2026-11-22

`GET /api/workspace/files` answers `{files: [relative path, ...], truncated}` for the open workspace in one request, for Go to File, which used to walk `/workspace/tree` folder by folder (213 requests for 2,000 files). It is a read like `tree` and `file`: no window key, behind LocalGuard; 409 with no workspace open. It is a plain `def` route, so FastAPI runs it in its thread pool and the event loop never walks the disk. The walk is breadth first over `os.scandir` with names sorted, so a capped answer holds the shallow files. Skipped, as `tree` skips them, is every entry named in `HIDDEN_NAMES` (`.git`, `node_modules`, `__pycache__`, `.venv`, `venv`, `target`, `dist`), at any depth and file or folder alike. Folders named in the `hide` query parameter (repeatable, the window's `hiddenFolders` preference; at most 200, names with a slash or NUL ignored) are skipped too, folders only, as the Files panel hides them. Symbolic links are skipped, file or folder, so nothing outside the workspace is listed and a link loop cannot run; `tree` differs here (it lists linked files and reports linked folders as folders). Entries that are neither a regular file nor a folder are skipped, and an unreadable folder is passed over. At 20,000 files (`FILES_MAX`, the cap the window's walk had) the walk stops and answers `truncated: true`.

Checked from /tmp with TestClient on a made-up workspace: 409 before a workspace was open; `.git`, `node_modules`, `dist` (top level and `src/dist`), `__pycache__`, `venv`, `.venv` and `target` left out; `.env` and dotfiles listed, as `tree` lists them; `hide=secret_dir&hide=deep` dropped those two folders and nothing else; `hide=../x` and an empty name ignored; a linked folder pointing outside, a linked file and a link back to the root all absent; 21,000 extra files answered 20,000 paths with `truncated: true` in 0.02 s, and `truncated: false` again after they were removed.

### backend/app/routers/git.py · stage, TakeBody, conflicts_take, PathsBody.force

- refers-to: backend/app/routers/git.py :: stage, TakeBody, conflicts_take, PathsBody; backend/app/services/gitops.py :: stage, take_side
- kind: rationale
- logged: v0.23.0 · 2026-11-22

`POST /api/git/stage` now goes through `_locked`, so the conflict-marker refusal reaches the window as JSON with `detail`, `markers`, `path` and `line` beside it; other refusals are unchanged. `PathsBody` gained `force` (ignored by unstage and discard). `POST /api/git/conflicts/take` with `{path, side: "ours"|"theirs", session?}` sits directly after the stage route and takes `dependencies=OWNER` and the target lock. Checked with curl against a live engine: both routes answer 403 without the window key; 409 with line 2 for a file with markers; 409 for a side deleted in the merge; 400 for `../x` and for side `middle`.

### backend/app/routers/lsp.py · custom_servers, add_custom, change_custom, remove_custom, announce_trust, servers, lsp_ws
- refers-to: backend/app/routers/lsp.py :: OWNER, TrustBody, _custom_public, _custom_listing, _refused, servers, custom_servers, add_custom, change_custom, remove_custom, announce_trust, lsp_ws.refuse, lsp_ws.client_to_server
- kind: rationale
- logged: v0.24.0 · 2026-11-22

Routes: `GET /api/lsp/custom` (no key) answers `root`, `trusted` (the engine's record), `servers` (each entry plus `lang` `custom:<id>`, `found`, `path` and the preset's `install` lines; finding a program never runs it) and `presets`. `POST /api/lsp/custom`, `PUT /api/lsp/custom/{id}` and `DELETE /api/lsp/custom/{id}` take `dependencies=OWNER`; the body is read as plain JSON and checked by `lsp_custom`, which answers 400 with one readable sentence (for example "the program is empty", "'rs' is not a file extension like .rs", ".py belongs to a built-in language", "the arguments must be a list of text values"), 409 for an extension another server owns or a full list, 404 for an unknown id. A change or a removal stops the running processes of that server, so the window's next start uses the new entry. `POST /api/lsp/trust` (OWNER) sets the engine's trust record for the open workspace, the same record `POST /api/triggers/trust` sets, and when the open workspace is then untrusted it stops every custom server and every server started from inside the workspace. `GET /api/lsp/servers` gains `trusted` and `custom`. The socket accepts `lang=custom:<id>`, reads trust from the engine record and ignores `trust=1`; `formsubstrate/serverUnavailable` gains `reason` (`untrusted` or `missing`). For a custom server with `initializationOptions`, the client's `initialize` request has `params.initializationOptions` set to the stored value before it is forwarded, so the window's LSP client needs no per-server code. Every change route answered 403 without the key in the run above. Removed from `lsp_ws`: `trust = ws.query_params.get("trust") == "1"` and `if isinstance(msg, dict): await proc.send(msg)` (now `continue` for a non-object, then the initialize rewrite, then `send`).

### backend/app/routers/debug.py · launch_file, create_launch_file, read_settings, write_settings, debug_ws (adapter, trust)
- refers-to: backend/app/routers/debug.py :: adapters, launch_file, create_launch_file, read_settings, write_settings, debug_ws, relay; backend/app/core/debug_launch.py :: listing, create; backend/app/core/debug.py :: settings, save_settings, launch_arguments, spawn_node
- kind: rationale
- logged: v0.24.0 · 2026-11-22

Reads take no key: `GET /api/debug/adapters` (now two entries, `python` and `node`, each with `reason` when missing), `GET /api/debug/launch` (the launch file's listing, or why it was not read), `GET /api/debug/settings`. Changes take the window key: `POST /api/debug/launch` (write the starter file) and `PUT /api/debug/settings` (the js-debug path); both answer 403 without it, checked. `/api/debug/ws?adapter=python|node` picks the adapter; trust comes from `trust.is_trusted(root)` and no longer from a `trust` query flag, for the workspace venv and for the launch file alike. The `launch` request is rebuilt in a worker thread by `debug.launch_arguments(raw, root, kind, runtime)`: the window's fields are never passed on, and a configuration of the other adapter's kind is refused.

### backend/app/routers/tasks.py · list_tasks, task_state, run_task, stop_task, create_task_file

- refers-to: backend/app/routers/tasks.py :: OWNER, RunBody, StopBody, list_tasks, task_state, run_task, stop_task, create_task_file; backend/app/services/tasks.py :: listing, state, run, stop, create_file; backend/app/main.py :: tasks_router
- kind: rationale
- logged: v0.25.0 · 2026-11-22

Reads take no key: `GET /api/tasks` answers `{root, trusted, file, error, tasks: [{label, origin: file | npm, error, detail, type, group, isDefault, matchers, notes}]}` (`file` is `.formsubstrate/tasks.json`, `.vscode/tasks.json` or null, which is how the window knows to say the VS Code file is in use; untrusted answers `trusted: false`, no tasks and the reason in `error`), and `GET /api/tasks/state` answers `{root, seq, running: [{label, terminal, started}], finished: [{label, terminal, exitCode, stopped, ended, problems}], problems: [{path, line, col, severity, message, code, source}]}` with lines and columns from 1. Changes take `dependencies=OWNER`: `POST /api/tasks/run` `{label, cols?, rows?}` (403 when the workspace is not trusted, 404 for an unknown label, 400 for a task that failed its check, 409 when it is running, and the terminal router's own answers when the terminal cannot start; the answer is `{label, terminal}` with the terminal in the `/api/terminals` shape), `POST /api/tasks/stop` `{label?}` (no label stops every running task of the open workspace; 404 when none runs) and `POST /api/tasks/file` (open or create the task file, answer `{path, created}`). The body never carries a command line: a label is all the window can send. Checked with curl and from the window: all three change routes answer 403 without the key, and run answers 403 with the key while the workspace is untrusted.

### backend/app/routers/keybindings.py · read_keybindings, write_keybindings, clean, load, save

- refers-to: backend/app/routers/keybindings.py :: FILE_NAME, BODY_MAX, COMMANDS_MAX, COMBOS_MAX, ID_RE, COMBO_RE, clean, load, save, read_keybindings, write_keybindings; backend/app/services/secret_store.py :: _write_private; backend/app/main.py :: keybindings_router
- kind: rationale
- logged: v0.25.0 · 2026-11-22

The window's changed shortcuts live in `<data>/keybindings.json` as `{"version": 1, "keys": {"<command id>": ["Alt+Shift+Mod+key", ...]}}`, holding only the commands that differ from their defaults; an empty list means the shortcut was removed. `GET /api/keybindings` takes no key and answers the same shape; a missing, oversized or malformed file answers no keys, so a damaged file gives the defaults back and never stops the window. `PUT /api/keybindings` takes `dependencies=OWNER` and replaces the file. The body is read raw and refused over 64 KiB (413, by the declared length first, then by what arrived), then checked: an object with a `keys` object of at most 500 ids matching `[A-Za-z0-9][A-Za-z0-9._:-]{0,79}`, each a list of at most 4 shortcuts written in the order the window's `comboOf` builds them (`Alt+`, `Shift+`, `Mod+`, then one visible character or a key name of 2 to 20 letters and digits); anything else is 400 with one sentence. Unknown top-level fields are dropped. The write is `_write_private` (temp file, fsync, `os.replace`, user-only mode), under a lock, in a worker thread. Checked: 403 without the key, 400 for `B+Mod`, 413 for a 70 KB body, and the file after each change in the window.

### backend/app/routers/lsp.py · announce_trust (running tasks stop when trust is removed)

- refers-to: backend/app/routers/lsp.py :: announce_trust; backend/app/services/tasks.py :: stop
- kind: rationale
- logged: v0.25.0 · 2026-11-22

Tasks run only in a trusted workspace, but a task already running kept running after trust was removed. The trust route now stops every running task of the workspace when it becomes untrusted, as it already stops custom language servers. `tasks.stop(None)` answers "no task is running" as a refusal when there is none; that is expected here and is not an error.

### backend/app/routers/agents.py · agents and FormNET routes; sessions.py NewSession.agent; terminal.py launch

- refers-to: backend/app/routers/agents.py :: OWNER, AgentPath, FormnetBody, list_agents, set_agent_path, formnet_status, formnet_save; backend/app/routers/sessions.py :: NewSession, create; backend/app/routers/terminal.py :: launch; backend/app/main.py :: agents_router
- kind: rationale
- logged: v0.25.0 · 2026-11-22

Reads without the window key: `GET /api/agents` (the four programs: path, version, finding runs, broken or missing, how it was found, install line, the person's path, whether it gets MCP servers and gates, its headless modes) and `GET /api/formnet` (switch, whether the port answers, certificate found and where it was looked for, bundle, the reason when there is none). Changes with `dependencies=OWNER`: `PUT /api/agents/{program}/path` (`path`, empty clears; 400 for a relative path, a missing file or a file that cannot run, 404 for an unknown program) and `PUT /api/formnet` (`enabled`, `certPath`; 400 for a relative path, a missing file or a file that is not a PEM certificate). `GET /api/agents` runs each found program with `--version` once (the finder keeps the answer until the file changes), in threads, so the route does not block the loop. `POST /api/sessions` gained `agent`. `launch` gained one line that merges `formnet.terminal_env`. All three change routes answered 403 without the key.

### backend/app/routers/ide.py · routes of the IDE connection
- refers-to: backend/app/routers/ide.py :: read_settings, write_settings, post_state, post_reply, post_mention, events; backend/app/services/ide_link.py :: status, set_enabled, set_state, reply, mention, subscribe; backend/app/services/sessions.py :: subscribe, CLOSE
- kind: rationale
- logged: v0.25.0 · 2026-11-22
`GET /api/ide/settings` (no key) answers `{enabled, running, port, clients, ideName, lockFile}` and never the token. `PUT /api/ide/settings {enabled}`, `POST /api/ide/state`, `POST /api/ide/reply` and `POST /api/ide/mention` take the window key. `GET /api/ide/events` is the read-only stream on which the engine asks the window to open a file, save, show a proposal or close one; it replays proposals that are still waiting, so a reloaded window shows them again. The stream also listens on the sessions service's queue for its close signal, because an open event stream keeps uvicorn from leaving and the signal handler in `main.py` already ends the session streams that way; this needed no edit there.

### backend/app/routers/terminal.py · terminal_env
- refers-to: backend/app/routers/terminal.py :: terminal_env; backend/app/services/ide_link.py :: add_env
- kind: rationale
- logged: v0.25.0 · 2026-11-22
`terminal_env` calls `ide_link.add_env(env)` after the inherited `*_SSE_PORT` markers of a parent Claude Code were dropped, so plain terminals and every session (all go through `launch`) carry this engine's port. The import is local to the function to keep the edit to one region and to avoid a cycle (sessions imports this router, `ide_link` reads the session worktrees). `sessions.py` was not edited.

### backend/app/routers/system.py · notices; backend/app/core/config.py · notices_path; setup/notices.py, notices_python.py, notices_crates.py
- refers-to: backend/app/routers/system.py :: NOTICES_CAP, notices; backend/app/core/config.py :: NOTICES_NAME, notices_path; backend/formsubstrate_engine.py :: selfcheck; setup/notices.py (whole file); setup/notices_python.py (whole file); setup/notices_crates.py (whole file); setup/freeze_backend; setup/freeze_backend.bat; src-tauri/tauri.conf.json :: bundle.resources; .github/workflows/ci.yml :: engine
- kind: rationale
- logged: v0.25.4 · 2026-11-29

NOTICE.md lists every component and its licence but did not carry the licence texts, which most of those licences ask to travel with the copies. `THIRD-PARTY-NOTICES.txt` at the root now holds the full texts, modelled on FormDAM's generator. `setup/notices.py` writes it from the interpreter running it (stdlib `LICENSE.txt`), the engine's requirement roots and everything they pull on any of the four build platforms (markers evaluated for macOS arm64 and x86_64, Linux x86_64 and Windows, Python 3.13, with extras such as `uvicorn[standard]` followed), PyInstaller's bootloader (the one part of the freeze tool that ships), the production packages in `frontend/package-lock.json` and the registry crates reachable from the `formsubstrate` crate in `src-tauri/Cargo.lock`. A package that is not installed where the file is generated (pywinpty and pywin32-ctypes on a Mac, SecretStorage and its chain) is read from a wheel in the `--wheels` folder, as a zip file only; a crate missing from the cargo registry is read from a `.crate` file in a `--crates` folder or the registry cache, as a tar archive only. Without them, a package entry from the previous file is kept and said so on stderr. A crate that publishes no licence file gets its SPDX id and repository and a note saying so.

`--check` (run in CI's engine job) fails when the file is missing, an entry has neither text nor a note, a pinned requirement or the pinned PyInstaller is listed at another version, an installed package of the engine's closure is not listed, or the npm or crate entries differ from the lock files in either direction. The file is frozen into the engine (`--add-data ...;.`) and placed beside the app through `bundle.resources` (with LICENSE and NOTICE.md); `build_app` passes the engine folder through `--config`, which Tauri merges into that object. `GET /api/notices` serves it as plain text, capped at 16 MB, 404 when the build has none; `--selfcheck` reports `notices` and fails when it is missing. The engine does not download any binary, so there is no binary entry.

Not reproduced yet: the texts of the libraries built into the interpreter (OpenSSL, libffi, SQLite, zlib, bzip2, xz, expat, libgcc_s); the runtime entry says so and NOTICE.md lists them.

### backend/app/routers/terminal.py · shell_argv (Windows)

- refers-to: backend/app/routers/terminal.py :: shell_argv, launch
- kind: rationale
- logged: v0.27.0 · 2026-12-11

Checked for the family's terminal rule: the shell tab starts the person's shell as one word, with the folder given to the pseudo console as its working folder, so neither the folder (which may hold spaces) nor any word of Substrate's is parsed by cmd.exe; nothing is typed into the shell. The one change: `COMSPEC` is used only when it names an existing file. An empty or stale `COMSPEC` used to be passed as the program and the tab failed to start; now the tab falls back to PowerShell, then `cmd.exe`, found on the PATH. macOS and Linux are unchanged (`$SHELL -l`, else bash, else `/bin/sh`).

### backend/app/routers/agents.py · install_agent, list_agents (fresh); backend/app/services/agent_programs.py · install_words

- refers-to: backend/app/routers/agents.py :: AgentInstall, list_agents, install_agent; backend/app/services/agent_programs.py :: install_words; backend/app/services/agent_lookup.py :: install, install_argv, forget
- kind: rationale
- logged: v0.27.0 · 2026-12-11

`POST /api/agents/install {kind, cols, rows}` needs the window token and takes only a program name from `agent_programs.ORDER` (404 otherwise). It opens an ordinary shell-kind terminal titled "Install <Program>" in the home folder that runs the finder's `install_argv(kind)`: the maker's line from the shared table, PowerShell on Windows and the login shell elsewhere, with no word from the request. A program with no line for this system is refused with 409. So that the person sees what runs, the line is printed first: `echo '<line>'; echo;` before it in the shell (left out if the line ever holds a single quote), `Write-Host '<line>'` with doubled quotes in PowerShell. The answer is the terminal record plus `install` (the line). `GET /api/agents?fresh=true` clears the finder's remembered PATH and checks first (`agent_lookup.forget`), which the window asks for after an install tab ends so a program that has just appeared is found.

### backend/app/routers/workspace.py · rename, _other_spelling

- refers-to: backend/app/routers/workspace.py :: rename, _other_spelling
- kind: rationale
- logged: v0.31.1 · 2026-12-25

On a disk that ignores letter case the new name of `readme.md` to `README.md` "exists": it is the file itself. The rename goes ahead when both names lead to the same entry and the folder does not list the new spelling. The listing is what tells this from two hard links to one file, where a rename would silently do nothing; it also covers names that differ only in how an accent is written, as macOS allows. Checked with a stand-in for such a disk, not on macOS or Windows.

### backend/app/routers/workspace.py · browse on Android
- refers-to: backend/app/routers/workspace.py :: browse
- kind: fix
- logged: v0.31.0 · 2026-12-25

The folder picker started in the app's private files folder, beside the engine's own data folder. On Android it starts in `Projects` and answers 403 for anything outside it.
