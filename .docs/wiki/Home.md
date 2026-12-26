# Substrate (FormSubstrate)

Substrate is the Form family's code and text editor, GPL-3.0, with Claude Code agents built in. The application is called Substrate (`Substrate.app`); the family name is FormSubstrate and the machine name `formsubstrate`. It edits any text file with CodeMirror 6 and the language servers on your computer, debugs Python and Node.js, runs tasks and does the routine git work. Around that it runs several agent sessions at once (Claude Code, Codex, Cursor, Antigravity or Grok Build), each in its own git worktree, and you review their changes hunk by hunk before committing under your own identity. When a Claude Code session is about to write code that formslot already knows, a gate pauses it until you choose Use, Adapt or Write new anyway. A Studio canvas builds agent graphs, recipes and triggers run them, and an MCP server with 14 tools lets agents read the workbench.

**Current version:** v0.31.0 · **Stack:** TypeScript and Vite with CodeMirror 6 (window), Python and FastAPI (engine, MCP server, pty-host), Tauri 2 (desktop shell), Kotlin and Chaquopy (Android shell) · **Platforms:** macOS, Windows, Linux, Android (14 or later, arm64, without terminals, sessions or git), web (the window in a browser against a local engine, for development)

## Status at a glance

| Area | State |
| --- | --- |
| Editor, search, language servers, previews, tasks | Stable, released on all three desktops |
| Agent sessions in worktrees, review, commits, Sign and Push | Stable |
| formslot gates | Stable for Claude Code sessions; Codex, Cursor, Antigravity and Grok Build sessions are not gated |
| Debugging | Python and Node.js only |
| Claude Code in the editor (IDE link) | **Untested** against Claude Code itself; off by default |
| Studio graphs, recipes, triggers, Cogentics | Working; triggers run only while the app is open |
| Android (v0.29.0, v0.29.1) | **In testing** · built as an experimental formcompiler extra; no terminals, sessions, git or language servers · see [[Android]] |
| Tests | No automated test suite in the repository; CI type-checks, builds, self-checks and checks the language tables · see [[Development-Workflow]] |

## Where to go

- Using Substrate: the [[User-Manual]], with [[Manual-Editing]] · [[Manual-Agents-and-Sessions]] · [[Manual-Git-and-Review]] · [[Manual-Studio-and-Automation]] · [[Manual-Settings-and-Shortcuts]] · [[Manual-Android]]
- New machine or new contributor: [[Getting-Started]]
- How the parts fit together: [[Architecture]]
- Subsystems: [[Engine]] · [[Window]] · [[Sessions-and-Gates]] · [[Studio-and-Automation]] · [[Desktop-Shell]] · [[Android]] · [[Agents-and-MCP]]
- Conventions, CI and branches: [[Development-Workflow]]
- Version sites and the release: [[Releasing]]
- Something broke: [[Troubleshooting]]

The repository's own user guide is `docs/GUIDE.md`; the MCP reference is `docs/MCP.md`; release signing is `docs/RELEASE.md`.

## Editing this wiki

The source of truth is the `.docs/wiki/` folder in this repository. Edit pages there on a `docs/*` branch and merge through a pull request. The `wiki` workflow (`.github/workflows/wiki.yml`) publishes the folder to the GitHub wiki on every push to main that touches `.docs/wiki/`, and can be started by hand. Direct edits in the GitHub wiki UI are overwritten by the next publish, so keep every change in the repository. The GitHub wiki must have one page created by hand once before the first publish, or the workflow stops and says so.

Changing a subsystem's contract, or what the person sees, means updating its page in the same pull request.

Formatting rule for every page: no emoji, no em dash (use the interpunct `·`, a comma, a colon or parentheses), real paths rather than abstract descriptions, versions written `v1.2.3` with dots.
