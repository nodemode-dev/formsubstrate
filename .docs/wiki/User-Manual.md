# Substrate user manual

This manual is for the person using Substrate v0.29.1. It covers the window, every menu, editing, agents and sessions, git and review, Studio and automation, settings and shortcuts, and Android, with labels as the app shows them. It follows the repository's own guide, `docs/GUIDE.md`, which has every detail; these pages bring it up to date with v0.29 (Android, providers, OpenCode and Ollama, the title bar).

## What Substrate is

A code and text editor for your repositories that also runs AI agents for you. Each agent session works in its own copy of your project (a git worktree), so several agents can work at once without touching your files. When they finish you read their changes hunk by hunk, commit them under your own name and push. Substrate also shows what formslot already knows about your code, so an agent reuses it instead of writing it again. Nothing leaves your computer unless you use a feature that needs it (see "What Substrate sends over the network" in `docs/GUIDE.md`).

## First start

The first start shows a splash, then Home. With no folder open a Welcome dialog checks the engine, git, the `claude` command, a saved key and an open folder (Help, Welcome opens it again). Home offers Open a folder, Open a file, Clone Repo..., New Form App, quick actions (New Claude session, Claude terminal, Review changes, Start formslot, Language servers), recent workspaces, your sessions grouped as Needs input, Working and Done, and the formslot card. Click the Substrate name at the top left, or View, Home, to come back.

**Trust.** A project that carries its own programs (language servers, a Python environment, plugins, tasks, git hooks, tool nodes) is not run until you trust it: the banner "Trust <folder name>?" or File, Trust This Workspace. Without trust you can still edit, search, review and commit.

## The window

| Part | What it does |
| --- | --- |
| Left side bar (Ctrl+B) | Files, Search, Source Control, Run and Debug, Sessions, Recipes, Triggers, Extensions, Tools, formslot |
| Editor | tabs, split (Alt+Ctrl+\), previews |
| Right panel (Alt+Ctrl+B) | Slots, Runs, Approvals, Node, Automation, Cogentics, Insight, Collections, Activity |
| Terminal dock (Ctrl+J) | terminals, agent tabs, Console |
| Status bar | branch, problems, tasks, language servers, formslot |

## The menus

| Menu | Items |
| --- | --- |
| File | Open Folder..., Open File..., Open Recent, Clone Repo..., New Form App, Save, Save All, Close Tab, Trust This Workspace, Preferences..., Quit |
| Edit | Undo, Redo, Cut, Copy, Paste, Select All, Find..., Find in Files... |
| Selection | Select All, Add Next Occurrence, Select All Occurrences |
| View | Home, Command Palette..., Toggle Side Bar, Toggle Right Panel, Toggle Editor Split, Focus Files, Focus Search, File Graph, Studio, New Graph, Word Wrap, Toggle Markdown Preview, Open Preview to the Side, Toggle Light or Dark, Use the Desktop's Titlebar (Linux), Zoom In, Zoom Out, Actual Size |
| Go | Go to File..., Go to Symbol in File..., Go to Symbol in Workspace..., Go to Definition, Find All References, Rename Symbol, Format Document, Show Outline, Show Problems, Language Servers..., Restart Language Servers, Next Tab, Previous Tab |
| Run | Start Debugging (Continue while paused), Stop Debugging, Step Over, Step Into, Step Out, Toggle Breakpoint, Run and Debug, Run Task..., Run Build Task, Stop Task, Configure Tasks |
| Terminal | Toggle Terminal, New Claude Code Terminal, New Terminal, New Codex, Cursor, Antigravity, Grok Build, OpenCode and Ollama Terminal |
| Agents | New Claude Code Session, Agent Sessions, Providers..., Use Ollama for API Agents, Install Claude Code, Codex, Cursor, Antigravity, Grok Build, OpenCode and Ollama |
| Git | Git Status, Commit..., Commit All, Take Snapshot, Review Changes, Push, Sign and Push |
| Window | Minimize, Zoom |
| Help | Help (not available yet), Welcome, System status, About Substrate, Report an Issue... |

On macOS the menus are in the system menu bar only. On Windows and Linux Substrate draws its own title bar with the menus; on Linux, View or Preferences can use the desktop's title bar instead. The command palette (Shift+Ctrl+P or Ctrl+K) finds every command.

## The manual's pages

- [[Manual-Editing]] · files, the editor, language features, search, palette, previews, debugging, tasks
- [[Manual-Agents-and-Sessions]] · terminals, agent programs, sessions, gates, Claude Code in the editor, Cogentics and providers
- [[Manual-Git-and-Review]] · the review pane, Source Control, branches, merges, Sign and Push
- [[Manual-Studio-and-Automation]] · Studio graphs, recipes, triggers, extensions, plugins and MCP servers
- [[Manual-Settings-and-Shortcuts]] · every Preferences page, every default shortcut, where data lives
- [[Manual-Android]] · Substrate on Android

## Common tasks

1. **Open a project.** File, Open Folder... (Ctrl+O), trust it if asked.
2. **Let Claude Code fix something.** Agents, New Claude Code Session (Shift+Ctrl+A), title it, pick Interactive, start. Watch it in its terminal tab.
3. **Review and commit.** Git, Review Changes, pick the session, Accept or Reject each hunk, then Accept all and commit.
4. **Push.** Source Control, Push, or Git, Sign and Push to re-sign and clean the commits first.
5. **Find text everywhere.** Edit, Find in Files... (Shift+Ctrl+F); type a replacement and Replace all to preview each file's diff first.

On macOS read Ctrl as Cmd and Alt as Option.
