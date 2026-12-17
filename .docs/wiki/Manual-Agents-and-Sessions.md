# Agents and sessions

Part of the [[User-Manual]]. On macOS read Ctrl as Cmd and Alt as Option.

## The terminal dock

Ctrl+J shows or hides the dock. When it opens empty, its first tab is Claude Code if installed, otherwise your shell. Terminal, New Terminal opens your shell in the workspace; New Claude Code Terminal runs `claude` there; New Codex, Cursor, Antigravity, Grok Build, OpenCode and Ollama Terminal do the same for those programs. The dock's + menu lists the same tabs, with Install in place of a program that is not found. Terminals keep running through an engine restart. The Console tab shows engine health, approvals and provider status.

**Installing an agent.** Agents, Install Claude Code (or Codex, Cursor, Antigravity, Grok Build, OpenCode, Ollama) opens a terminal tab that prints the maker's install line and runs it, only when you click. Afterwards Substrate looks again and opens the program. Grok Build signs in with a SuperGrok or X Premium+ plan or an xAI API key. If a program is installed where Substrate does not look, set its path in Preferences, Agents, Agent programs.

## Agent sessions

Agents, New Claude Code Session (Shift+Ctrl+A). Give a title, pick the **Agent** (Claude Code, Codex, Cursor, Antigravity or Grok Build; a program that was not found cannot be picked), a mode and a base branch (blank means the current commit).

- **Interactive** opens the program in a terminal tab.
- **Headless** runs a prompt you type and streams the transcript. Pick a permission mode; the default, Accept edits, lets it change files in its own worktree only and denies Bash and other tools.

Each session gets its own worktree and branch; your working copy is never touched. Sessions start only in a trusted git repository with at least one commit. The Sessions section, Agents, Agent Sessions and Home list them by state.

| Program | What it gets |
| --- | --- |
| Claude Code | Substrate's, formMCP's and formslot's tools, and the formslot gate |
| Codex | the same tools; writes are not gated |
| Cursor, Antigravity | started plainly; no tools, not gated |
| Grok Build | the tools through a private file in the worktree; interactive sessions only; not gated |

## The formslot gate

When a Claude Code session is about to write a file that formslot already has a slot for, the write waits and a card appears:

- **Use:** tell the agent to reuse the existing slot.
- **Adapt:** tell it to adapt the existing slot.
- **Write new anyway:** let the write go ahead.

In an interactive session the card is a bar at the bottom of the terminal tab ("Substrate is waiting for your answer"); a badge such as `+2` counts more waiting. Alt+Ctrl+G jumps to the first open card. Only you can answer. If the check could not run, the write goes through and review marks the file "Gate skipped". The right panel's Slots tab shows which slots cover the open file.

## Claude Code in the editor

Off until you turn on Preferences, Agents, Claude Code in the editor (Connect Claude Code to this window). Then Claude Code started in a Substrate terminal can read the Problems list, the open files and your selection, open a file, and show a proposed change with Accept and Reject. Mention Selection in Claude Code (palette) sends the selected lines. Treat it as untested: it has been run against a stand-in client only.

## Cogentics, providers and the Console

- **Cogentics** (right panel) holds shared channels where you and agent members take turns. Agent turns need a trusted workspace and the Claude command or a provider key.
- **Providers** (Agents, Providers..., the Console's Providers page): OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or your own OpenAI-compatible entry, each with its own key and model list. Agents, Use Ollama for API Agents makes a local Ollama server the provider.
- **Insight** (right panel; palette: Show Usage and Changes) shows usage and the changes per turn.

## Letting outside agents read Substrate

Preferences, Agents, MCP clients: add Claude Code, Codex or Cursor by name; the window shows the client's token once with a config snippet. Such a client can read the open workspace, the session list and each session's status, but cannot write, comment, answer gates or read terminals. See [[Agents-and-MCP]].

## Route through FormNET

Preferences, Terminal: Route through FormNET (off by default) sends new terminals' and sessions' traffic through FormNET's proxy on this computer and trusts its certificate.
