# Sessions and gates

An agent session is an agent program working in its own git worktree and branch, so several agents can work on one repository without touching the person's working copy. A session runs Claude Code, Codex, Cursor, Antigravity or Grok Build, interactively in a terminal or headless with a typed prompt. When a Claude Code session is about to write a file, a hook asks the engine, which asks formslot whether something like it already exists; a match parks the write until the person answers Use, Adapt or Write new anyway in the window. Afterwards the person reviews the session's changes hunk by hunk and commits them under their own identity.

## Layout

| Path | What lives there |
| --- | --- |
| `backend/app/services/sessions.py` | the session registry (`sessions.json` in the data folder), worktree creation on branch `sf/<session id>`, the session's `.formsubstrate/mcp.json`, per-session Claude Code settings with attribution off, comments sent back to the session |
| `backend/app/routers/sessions.py` | the session routes |
| `backend/app/services/agent_programs.py`, `backend/app/services/agent_lookup.py` | the five agent programs and how each is found and started; the family's shared finder (hash-checked by `./formsubstrate agents sync --check`) |
| `backend/app/services/gates.py`, `backend/app/services/gate_hook.py` | the write gate: Claude Code's pre-write hook, shell-write detection, parked writes, Use, Adapt, Write new |
| `backend/app/services/formslot.py`, `backend/app/routers/formslot.py` | the formslot client (on this computer only) |
| `backend/app/services/gitops.py`, `backend/app/routers/git.py` | review hunks, accept and reject, snapshots and rewind, commits with trailers stripped and audited, Sign and Push |
| `backend/app/services/ide_link.py`, `backend/app/routers/ide.py` | Claude Code in the editor (off by default, untested against Claude Code itself) |
| `frontend/src/extensions/sessions/`, `frontend/src/ui/new-session.ts` | the Sessions section and the New Session dialog |
| `frontend/src/ui/gate-cards.ts` | the gate cards and the terminal bar |
| `frontend/src/ui/review/` | the review pane with provenance badges |

## How it works

1. **New session.** Agents, New Claude Code Session takes a title, a program, a mode (Interactive or Headless), a base branch and, for headless, a permission mode (default Accept edits). The workspace must be a trusted git repository with at least one commit. The engine adds a worktree under the data folder's `worktrees/` on branch `sf/<id>` and writes `.formsubstrate/mcp.json` with Substrate's MCP server, formMCP and formslot. The session token is in the environment, never on disk.
2. **Per program.** Claude Code reads `mcp.json` and is gated. Codex gets the same servers as command-line overrides and is not gated. Cursor and Antigravity start plainly, with no session servers and no gate. Grok Build gets a private `.mcp.json` in the worktree, kept out of git and removed when it stops; it runs interactive sessions only. Prompts never go on a command line: Claude Code and Codex read them on standard input, Cursor and Antigravity from a private file removed when the run ends.
3. **Gate.** Claude Code's hook sends each file write, and common shell writes (redirections, `cp`, `mv`, `tee`, `sed -i`, `curl -o`, `rsync`, archive extraction), to the engine; the command is read, never run. If formslot knows a matching slot, the write waits and a card appears. Only the window can answer. If the check cannot run, the write is allowed and the review pane marks the file "Gate skipped" with the reason.
4. **Review.** The review pane shows the session's uncommitted changes as hunks with Accept, Reject and comments; a comment on a session's hunk is typed into that session. Rejecting keeps a snapshot first. Commits use the identity in Preferences, Git and Identity; added trailers, another identity or a skipped hook are flagged. Sign and Push re-signs and cleans unpushed commits, checks them and pushes.

## The contract

1. Never touch the person's working copy from a session: sessions write only in their worktree.
2. Never put a token or a prompt on a command line or in a committed file.
3. Only the window answers a gate; an agent's credential is refused on gate routes, and no MCP tool answers gates.
4. A failed check lets the write through and marks it, rather than blocking the agent forever; the mark must stay visible in review.
5. A new agent program is added in `backend/app/services/agent_programs.py`; the shared finder `backend/app/services/agent_lookup.py` is not edited (its hash is checked).

## Gotchas

- Only Claude Code sessions are gated.
- A headless session offers only the permission modes its program has (Cursor has no Accept edits, Antigravity no Default).
- A repository that already tracks a `.mcp.json` keeps it; Grok Build then runs without the session's servers.
- On Android there are no sessions, worktrees or git.

## Related

[[Architecture]] · [[Engine]] · [[Agents-and-MCP]] · [[Manual-Agents-and-Sessions]] · [[Manual-Git-and-Review]]
