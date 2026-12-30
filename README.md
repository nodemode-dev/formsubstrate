<p align="center">
  <img src="assets/app-icon/formsubstrate-256.png" width="128" height="128" alt="FormSubstrate icon">
</p>

<h1 align="center">FormSubstrate</h1>

<p align="center">
  <b>FormSubstrate - instead of VS Code: the code &amp; text editor from the FormAI family of apps, with Claude Code agents built in.</b><br>
  The application is called Substrate (<code>Substrate.app</code>). It runs several Claude Code agents at once,<br>
  each in its own git worktree; you review their changes hunk by hunk, with what FormSlot already knows shown before an agent writes.
</p>

<p align="center">
  <img alt="version 0.31.2" src="https://img.shields.io/badge/version-0.31.2-eef0f4?style=flat-square">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-7-3178c6?style=flat-square&logo=typescript&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-engine-009688?style=flat-square">
  <img alt="Tauri 2" src="https://img.shields.io/badge/Tauri-2-2f7bf5?style=flat-square">
  <img alt="License: GPL-3.0" src="https://img.shields.io/badge/license-GPL--3.0-3a3a3a?style=flat-square">
  <img alt="Status: Live - v0.31.2" src="https://img.shields.io/badge/status-Live%20--%20v0.31.2-2ea043?style=flat-square">
</p>

<p align="center">
  <a href="https://formai.tools/"><b>Download Substrate on formai.tools</b></a> ·
  <a href="#run-it-from-source">Run it from source</a>
</p>

<p align="center">
  <img src="docs/images/formsubstrate-hero.png" alt="Substrate editing a TypeScript file with the FormSlot panel open on the left, showing the Prefs slot and the copies of its code found in another repository" width="100%">
  <br>
  <sub>The editor on Substrate's own source, with the FormSlot panel showing a slot and its copies.</sub>
</p>

<p align="center">
  <a href="#features">Features</a> ·
  <a href="#everything-in-the-box">In the box</a> ·
  <a href="#built-for-agents">Agents</a> ·
  <a href="#under-the-hood">Under the hood</a> ·
  <a href="#download">Download</a> ·
  <a href="#run-it-from-source">Run from source</a>
</p>

<table>
  <tr>
    <td width="25%" valign="top">
      <h3>Agents in worktrees</h3>
      Agent sessions each get their own git worktree, so several agents work on one repository without stepping on each other. A session runs Claude Code, or Codex, Cursor, Antigravity or Grok when that program is on your computer, and Install in the terminal dock runs the maker's own installer for one that is not.
    </td>
    <td width="25%" valign="top">
      <h3>Review before commit</h3>
      Accept or reject an agent's changes hunk by hunk, send comments back to the session, and commit under your own identity.
    </td>
    <td width="25%" valign="top">
      <h3>FormSlot gates</h3>
      A Claude Code agent about to rewrite code that already exists pauses until you choose to use it, adapt it or write new.
    </td>
    <td width="25%" valign="top">
      <h3>Agent-ready</h3>
      An MCP server with 14 tools lets an agent read the workbench's sessions, review, terminals, graph runs, gate notes, FormSlot slots and language-server problems.
    </td>
  </tr>
</table>

## Features

**What Substrate is today.** An editor and review bench for projects in git, built around agent sessions. It edits any text file; language features come from the language servers on your computer (TypeScript, JavaScript and Python are found for you; Rust, JSON, HTML, CSS, YAML and others are added in Preferences); it debugs Python and Node.js; and it does the routine git work, tasks and search an editor is expected to do. Agent sessions run Claude Code, Codex, Cursor, Antigravity or Grok in their own worktrees, and you review what they change before it is committed.

**What it does not have.** There is no extension marketplace: extensions are compiled into the app, and plugins and MCP servers are the way to add tools. There is no notebook editor, no remote development over SSH or in containers, and no settings sync. Debugging covers Python and Node.js only. Substrate has no updater of its own; updates come through FormPortal.

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/formsubstrate-formslot.png" alt="Substrate with the FormSlot panel listing slots and code units that match a search for prefs" width="100%">
      <br><sub>Search slots, code and decisions from the side panel.</sub>
      <h3>FormSlot in the editor</h3>
      A status item, a slots panel with search and manifests, and provenance badges in review show what already exists.
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/formsubstrate-review.png" alt="Substrate Source Control panel beside a side-by-side diff of a changed file" width="100%">
      <br><sub>Source Control with a side-by-side diff of a working-tree change.</sub>
      <h3>Git and review</h3>
      Stage, diff, snapshot and rewind, then commit with trailers stripped and every commit audited. Branches, fetch, pull, stashes, tags, merge conflict resolution and file history are in Source Control. Push and Sign and Push check each push.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/formsubstrate-file-graph.png" alt="File graph of a repository with files as nodes coloured by type and links between them" width="100%">
      <br><sub>The file graph of this repository: 527 files and 1385 links.</sub>
      <h3>File graph</h3>
      See how a repository's files link to each other, filter by folder or type, and click a node to open the file.
    </td>
  </tr>
</table>

## Everything in the box

<table>
  <tr>
    <td width="33%" valign="top">
      <h4>Editor</h4>
      CodeMirror 6 · TypeScript and pyright language servers · custom language servers with presets for Rust, JSON, HTML, CSS and YAML · quick fixes and Organize Imports · Go to File · search and replace across files · folding · multiple cursors · auto save · format on save · Outline · Problems · editor split · Markdown preview · Python debugging with debugpy and Node.js debugging with js-debug · conditional breakpoints, logpoints, Watch and a launch file · tasks from a task file or package.json scripts, with Run Build Task and problem matchers · keyboard shortcuts you can change
    </td>
    <td width="33%" valign="top">
      <h4>Agents and git</h4>
      Claude Code terminals · headless chat runs · worktree sessions with Claude Code, Codex, Cursor, Antigravity or Grok · one-click installs of the five · hunk review · snapshots · commit audit · Studio graphs · an optional Claude Code connection to the editor, off by default
    </td>
    <td width="33%" valign="top">
      <h4>Formats</h4>
      Opens: code, Markdown, images, video, audio, PDF · Saves: files in your workspace
    </td>
  </tr>
</table>

## Built for agents

Substrate's engine is an MCP server with 14 tools, 13 of them read-only. Only `review_comment` changes state, and no tool writes files, commits or answers a gate.

```sh
./formsubstrate run mcp    # MCP server on stdio for Claude Code, Codex and Cursor; run mcp --check says what it offers
./formsubstrate doctor     # toolchain, installs and ports
```

The HTTP endpoint is `POST /mcp`, behind a local guard and a bearer token. It works inside Substrate sessions automatically, and for an outside client (Claude Code, Codex or Cursor) after you add the client in Preferences, Agents, MCP clients, which shows its token once. An outside client may read the open workspace, the session list and each session's status; it cannot write, comment, answer gates or read terminals. A routing skill pack for agents is in [`.claude/skills/formsubstrate-harness/`](.claude/skills/formsubstrate-harness/SKILL.md). See [`docs/MCP.md`](docs/MCP.md) and [`AGENTS.md`](AGENTS.md).

## Under the hood

- **Engine:** FastAPI on `127.0.0.1` behind a local guard; owner-only changes need the window token.
- **Window:** TypeScript and Vite 8 with CodeMirror 6, wrapped by a Tauri 2 desktop shell.
- **Terminals:** a detached pty-host keeps shells, tasks and agent programs running through an engine restart.
- **Keys:** provider keys, MCP headers, plugin and webhook secrets go to the system keychain; where there is none, to an AES-GCM sealed file readable only by you, with its key kept apart in your config folder.
- **Menus and titlebar:** on Linux and Windows Substrate draws its own titlebar with the menus in it (Linux can use the desktop's titlebar instead, in Preferences or View); on macOS the menus are in the system menu bar only.

## Android

Substrate also builds for Android 14 and newer (arm64), as `formsubstrate-[version]-android-arm64.apk`, built by FormCompiler with `setup/build_android`. The same engine runs inside the app and the same window shows in it: the desktop layout on a wide window with a mouse, touch sizes on a tablet, one column on a phone, and the full menu row on each, scrolling sideways when narrow.

- **Works on Android:** the editor, the file tree, search, previews, the graph and Studio, Cogentics with API agents and every provider, the Console, and text and code files opened from other apps (View and Send).
- **Saving:** your folders live in the app's own storage, and File, Save a Copy puts a file, a folder or the whole workspace where you choose with Android's own save sheet.
- **Agents:** the dock lists the providers, Ollama by its address, and Claude Code, Codex, OpenCode and Grok Build when Termux has them, started inside Termux. Without Termux, or before you allow it, the dock shows the two steps that set it up.
- **Not on Android:** terminals, agent sessions in worktrees, git, tasks, graph runs, language servers, the debugger and the Claude Code connection need a desktop computer; Substrate says so where they would appear.
- **Keys** are sealed with a key the Android Keystore protects. Substrate's only GPU use is the terminal's WebGL renderer, and Android has no terminals, so nothing runs slower there for want of WebGPU or WebGL2.

See [`android/README.md`](android/README.md).

## What Substrate sends over the network

Nothing leaves your computer unless you use a feature that needs it. Substrate collects no usage data: there is no telemetry, no crash reporting and no update check. The engine and the window talk to each other on `127.0.0.1` only.

- **The model provider you configure** (Cogentics, Console, Providers). Chats, Test connection and the model list go to the chosen provider's address only: OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama or LM Studio (at any address you give), or your own OpenAI-compatible entry. The price list is fetched only when a provider is configured. Requests to OpenRouter name Substrate in two headers. Each provider's key goes to that provider only.
- **The web search plugin.** When an agent or recipe runs it, the search words go to DuckDuckGo (`html.duckduckgo.com`).
- **The HTTP connector plugin.** Requests go to the address its settings name, only when it runs.
- **MCP servers you add.** An HTTP server gets requests at the address you gave, with the headers you saved. A command server runs on your computer and does whatever that program does.
- **git.** Clone repo fetches the address you enter (https and ssh only). Push runs `git push` to the remote you pick; Sign and Push runs `git fetch` and then `git push`. Fetch, Pull and pushing a tag in Source Control reach the remotes your repository already names, when you click them. Nothing is fetched or pushed in the background.
- **Claude Code.** Sessions run the `claude` command found on your computer. Its traffic to Anthropic is Claude Code's own, under its own settings; Substrate does not see or relay it.
- **Codex, Cursor, Antigravity and Grok Build.** A session with one of these runs that program as found on your computer. Its traffic to its maker is its own, like Claude Code's. OpenCode and Ollama tabs in the terminal dock are the same: OpenCode's traffic is its own, and an Ollama tab talks to the Ollama address you set.
- **Install buttons.** Install Claude Code, Codex, Cursor, Antigravity, Grok Build, OpenCode or Ollama runs that maker's own install line in a terminal tab, printed first, only when you click it; the installer downloads from its maker.
- **Route through FormNET.** Off by default. With it on, new terminals and agent sessions send their traffic through FormNET's proxy on this computer (`127.0.0.1:8761`). The engine, language servers and git actions are not routed.
- **Claude Code in the editor.** Off by default. With it on, Substrate listens on `127.0.0.1` only for Claude Code on this computer, and a connection needs a token from a file only your user can read.
- **Tasks** run the commands in your task file or `package.json` as your programs; what they reach is up to them.
- **Language servers and debuggers** you installed run as your programs; what they download is up to them. The install commands Substrate shows are text for you to copy; it does not run them.
- **formslot** is reached on this computer only (`127.0.0.1`).
- **Links.** The desktop app opens an `http`, `https` or `mailto` link in your browser only when you click it.

<!-- formbench:start -->
## FormBench

<p>
  <a href="https://formai.tools/benchmarks/formsubstrate/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://formai.tools/benchmarks/formsubstrate/score-dark.svg">
      <img src="https://formai.tools/benchmarks/formsubstrate/score.svg" alt="FormSubstrate's current FormBench scores: Parity and Beyond" width="720">
    </picture>
  </a>
</p>

How FormSubstrate compares with what it replaces and with its open rivals, check by check: [formai.tools/benchmarks/formsubstrate](https://formai.tools/benchmarks/formsubstrate/). The picture always shows the newest scores.
<!-- formbench:end -->

## Download

| Platform | Download | Release |
|---|---|---|
| macOS | [Download Substrate for macOS](https://formai.tools/get/formsubstrate/macos) | [Substrate releases](https://github.com/nodemode-dev/formsubstrate/releases) |
| Windows | [Download Substrate for Windows](https://formai.tools/get/formsubstrate/windows) | [Substrate releases](https://github.com/nodemode-dev/formsubstrate/releases) |
| Linux | [Download Substrate for Linux](https://formai.tools/get/formsubstrate/linux) | [Substrate releases](https://github.com/nodemode-dev/formsubstrate/releases) |

All Substrate builds are compiled and signed by [FormCompiler](https://github.com/nodemode-dev/formcompiler), which drafts each release on this repository's own [Releases page](https://github.com/nodemode-dev/formsubstrate/releases); this repo holds the source. What changed in each version is in [CHANGELOG.md](CHANGELOG.md).

## Run it from source

Prefer it in your browser, or want to contribute? Run the web UI straight from this repo.
**Requires:** git, Python 3.13 or later, Node 20.19 or later, and Claude Code (or Codex, Cursor, Antigravity or Grok) for agent sessions.

```sh
git clone git@github.com:nodemode-dev/formsubstrate.git
cd formsubstrate
./formsubstrate_oc_install     # backend venv and frontend packages
./formsubstrate                # engine on 127.0.0.1:5655, web UI at http://localhost:5650
```

`frontend/node_modules/.bin/tauri dev` opens the desktop window instead; `FORMSUBSTRATE_PORT` moves the engine port. On Windows use `formsubstrate_oc_install.bat` and `formsubstrate.bat`. New users can double-click `Install formsubstrate.command` or `Install formsubstrate.bat`. The guide is [`docs/GUIDE.md`](docs/GUIDE.md).

> [!IMPORTANT]
> **Status:** release. Signing and notarization of the desktop app, and the FormCompiler catalogue rows, are still the owner's steps. See [`docs/RELEASE.md`](docs/RELEASE.md).

**Contributing:** fork, branch from `main`, keep changes to source here, and leave packaging and releases to formcompiler. See [`CONTRIBUTING.md`](CONTRIBUTING.md), the [code of conduct](CODE_OF_CONDUCT.md) and [`AGENTS.md`](AGENTS.md). Security problems go through [`SECURITY.md`](SECURITY.md), never a public issue.

## Repository

| Path | What it is |
|---|---|
| `frontend/` | The window: TypeScript, Vite and CodeMirror |
| `backend/` | The FastAPI engine, MCP server, pty-host and presets |
| `src-tauri/` | The Tauri 2 desktop shell |
| `setup/` | Install, boot, doctor and freeze scripts |

## Maintainers

| Maintainer | Role |
|---|---|
| [@nodemode-ai](https://github.com/nodemode-ai) | Owner |
| [@gbarnai](https://github.com/gbarnai) | Co-owner |

Code owners are set in [`.github/CODEOWNERS`](.github/CODEOWNERS).

## License

FormSubstrate is licensed under the GNU General Public License v3.0 ([`LICENSE`](LICENSE), SPDX `GPL-3.0-only`). Copyright (C) 2026 NodeAgentc, Inc. Third-party notices: [`NOTICE.md`](NOTICE.md). Code ported from FormVis (Apache-2.0) and substrata (MIT) keeps its notices there.
