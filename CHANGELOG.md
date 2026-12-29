# Changelog

Versions follow `v*.*.*` with dots. Dates are US Eastern. The newest version is first.

The app was renamed Substrate (family name FormSubstrate, machine name `formsubstrate`) at 0.17.0. The entries below read with the new name throughout; the git history keeps the former one.

## 0.31.2 · 2026-12-29

A small release for Android. On macOS, Windows and Linux nothing changes.

### Changed

- On Android the engine answers only Substrate's own window. Agents still reach it at `/mcp` with their token.

## 0.31.1 · 2026-12-25

A fix release: saving, discarding, rewinding and removing a session no longer lose work, sessions go on where they stopped, and git keeps up with large projects and slow hooks.

### Changed

- When a project's own git settings can start a program, Fetch, Pull, Push, Sign and Push, pushing a tag and applying a stash ask you to trust the workspace first. Settings in your own git configuration are never held back.
- Rename Symbol changes every file of the project that uses the symbol, not only the open ones. It asks before it writes files that are not open, because Undo does not take those back.
- An SVG can be edited as text: its picture tab has Open as Text, and a search hit in it opens the line.
- New Session starts from the current commit unless you type a base, not from the branch that was current when the folder was opened.
- Deleting a folder says that only an empty folder is deleted. Before, it promised to delete everything in it and then refused.

### Fixed

- Saving from a diff tab no longer damages a file that is not UTF-8: its diff is read only. Before, every accented letter in the file was replaced. Unsaved edits in a diff tab also stay when the file changes to something it cannot show.
- A snapshot also holds a file that is ignored but was added by force, and going back to the snapshot brings it back. Before, Rewind and Reject deleted such a file for good.
- Removing a session keeps every commit made in it and names the branches they are on. Before, commits on a detached HEAD went without a word.
- Open files show the new text at once after Discard, Reject, Rewind, a branch switch, Pull or a stash, and keep their undo. Before, they kept the old text, and saving could bring it back.
- A graph run or a channel turn stays in the folder it was started in. Before, it went on in the project you opened next.
- Commit waits until every conflict is resolved, also one from a stash. Before, Commit All could commit the conflict markers.
- A Claude member of a channel answers after it read a large file. Before, its turn ran on for good. A turn cut off by closing Substrate shows as failed after the next start.
- A running session keeps its slot gate and its Substrate tools after Substrate is closed and opened again. Writes made meanwhile are marked Gate skipped.
- Every ended session can be resumed, also Codex, Cursor, Antigravity and Grok, and one that ended asking for a permission can be answered with a comment. A session made with Plan stays read only when it is resumed.
- A session starts in a repository whose checkout takes longer than a minute, and a failed start leaves no folder or branch behind.
- Commit hooks may take up to 15 minutes, and a git command that is stopped no longer leaves the repository locked.
- One empty git repository inside the project no longer blocks snapshots, Discard, Reject and Rewind; Substrate says that it was left out. Discard and Accept work for renamed files.
- Branches and tags with `@`, `+`, `#` or accented letters can be switched to, pushed and deleted. Before, they were listed and then refused.
- Staging, discarding and accepting a file such as `[id].ts` touches only that file, and names that start with a colon work.
- Applying a stash names what is in its way and changes nothing. Before, it could put some files back and still say that nothing was changed.
- On macOS and Windows a file or folder can be renamed to another letter case.

## 0.31.0 · 2026-12-25

Substrate starts on Android again, and files can be saved out of the app there. The Android changes were checked on a computer that imitates Android, not on a phone or tablet.

### Added

- Android: File, Save a Copy puts a file where you choose, with Android's own save sheet. The menu of a tab and the file tree have it too, and from the tree it also takes a folder or the whole workspace.
- Android: when Substrate cannot start, the screen says why, the text can be selected, and Try again starts it anew.
- Android: the two example plugins, the two example skills and the graph examples that were missing from the app.

### Changed

- Android: a finger catches panel edges, graph nodes and Studio's ports from a little beside them, and buttons and fields are larger.
- Android: the folder picker opens in Projects, and one tap opens a folder. The app's private paths are no longer shown there.
- Android: a regular expression search that could run for ever is refused with a reason, and such a search skips lines over 2000 characters.
- Android: the web view's own usage statistics, which Google can collect, are turned off.

### Fixed

- Android: Substrate did not start and showed "No module named 'keyring'". A check now starts the engine with only Android's packages before each build.
- Android: the theme, the language and the layout are kept when the app is closed or restarted.
- Android: Export harness did nothing. It now ends in Android's save sheet, and the notice names the file as you saved it.
- Android: menus and lists no longer close when the keyboard opens, and the field you type in stays in view.
- Android: a file opened from another app opens in the editor instead of being refused.
- Android: searching with a regular expression and Clone Repo no longer end in an error of the engine; Clone Repo says that it needs a desktop computer.
- Cogentics: a channel whose connection had gone silent, for example after the app was in the background, connects again and shows what it missed, in the right order.
- Cogentics: an answer that came late could show up in another channel.

## 0.30.1 · 2026-12-23

A small fix release.

### Fixed

- Right-clicking the window no longer opens the browser's menu (Back, Refresh, Save as, Print). Text fields and the terminal keep Cut, Copy and Paste, and Substrate's own right-click menus work as before. The pages of a PDF preview keep the menu of the built-in PDF viewer.

## 0.30.0 · 2026-12-21

Home's side panel resizes and hides, all 26 Form themes are offered, and every Form app now starts its MCP server with the same words.

### Added

- The edge of Home's side panel: drag it to resize the panel, drag it far left or press its tab to hide the panel, double-click to put it back. The arrow keys work on it, and the width is kept.
- Five more themes: Graphite, Dusk, Fjord, Aurora and Cocoa. Forest, Ember, Violet Haze, Slate, Mono Ink, Deep Ocean, Rose Noir, Terminal Green and High Contrast can be chosen again, and Substrate's own looks follow under More looks.
- `run mcp`: `./formsubstrate run mcp`, and `formsubstrate-engine run mcp` in an installed app, start the MCP server. `mcp` alone still works, and `run mcp --check` prints the server's name, version and number of tools.
- A saved key shows its last four characters in Preferences and in the Console.

### Changed

- An agent can list Substrate's tools while Substrate is closed. A tool that needs the window then says that Substrate is not open.
- The settings button is the last one in the title bar. Ctrl or Cmd with comma closes Preferences as well as opens it, its tabs take the arrow keys, and in a narrow window they shrink to icons.
- Looking at which keys are saved no longer opens the system keychain. A key is read only when it is used.
- The start screen has the family's colours.

### Fixed

- The theme, the panel sizes and moved dialogs are kept between starts of the desktop app.
- On Windows, two ways a start could hang are closed. The engine no longer asks a Windows service (WMI) that may never answer, and nothing it loads or starts can wait on the pipe to its window, which stopped FormWav on one PC. Neither was reported for Substrate. The engine's log says where a slow start hangs.

## 0.29.1 · 2026-12-16

A small fix release.

### Fixed

- The Android app builds again: the build fetches Python's Android runtime from Google's mirror when Maven Central turns it away, and checks it against a pinned fingerprint.
- The Android build installs what its notices step needs instead of relying on pip's own copy.

## 0.29.0 · 2026-12-15

Substrate for Android, every language model provider in the Console, OpenCode and Ollama in the dock, Substrate's own titlebar on Linux and Windows, and keys that are never kept in plain text.

Added

- Substrate for Android 14 and newer (arm64): the same engine and window inside the app, with the desktop layout on a wide window with a mouse, touch sizes on tablets and one column on phones, and the full menu row on each. The editor, search, previews, the graph and Studio, Cogentics with API agents and the Console work there; terminals, agent sessions, git, tasks and graph runs need a desktop computer and say so. Text and code files open from other apps through View and Send.
- On Android the dock lists the providers, Ollama at its address, and Claude Code, Codex, OpenCode and Grok Build when Termux has them, each started inside Termux; without Termux set up, it shows the two steps that set it up.
- Console, Providers offers OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama and LM Studio beside your own OpenAI-compatible entries, each with its own key and its model list. OpenCode's GPT models use its Responses address and its Anthropic models the Messages address. The provider you had set moves over with its key.
- OpenCode and Ollama in the terminal dock, the Terminal and Agents menus, Install and Preferences, Agents. An Ollama tab runs the Ollama provider's model; when only an Ollama server answers, Use Ollama for API Agents makes it the provider.
- On Linux and Windows Substrate draws its own titlebar from the first frame, with the menus, minimise, maximise and close, and resize edges on every side. On Linux, Use the Desktop's Titlebar (Preferences and View) puts the menus in a row under the desktop's titlebar instead.

Changed

- Grok is shown as Grok Build.
- formMCP and formslot are found where FormPortal installed them, in the apps folder chosen in FormPortal, before they are looked for on the PATH.
- On macOS the menus are only in the system menu bar; Menus in Window and Custom Title Bar are gone.

Fixed

- Where a computer has no keychain, keys were kept in a plain file in the data folder; they are now sealed in a file only you can read, with its key kept apart, and the plain file of earlier versions is sealed and removed at the first start. MCP server headers, plugin secrets and webhook secrets now work on computers without a keychain. A key store that cannot be opened is reported instead of being read as empty.

## 0.28.0 · 2026-12-12

Open a folder from the launch, so another app can start Substrate on it.

Added

- Substrate opens the folder named by `FORMSUBSTRATE_OPEN`, or by `--open <folder>` for the desktop engine, when it starts, and adds it to the recent list. FormAT uses this to open a chat's folder in Substrate, and with the Claude Code IDE link on, the chat's Claude Code turns then see the file open in Substrate, the selection and the problems. The path must be absolute and a folder; anything else is ignored and the last workspace reopens as before.

## 0.27.1 · 2026-12-11

Preferences in every language, and headless sessions that end at once.

Fixed

- Preferences showed most of its labels in English in every language ("Sign commits", "Route through FormNET", "Interface text size", "Light theme" and many more), and the interface text sizes, auto save delays and permission modes in its lists too. They are now translated in all 29 languages and follow a language change at once, and `./formsubstrate i18n` counts them, so a missing one fails the check. The 41 new entries are machine translations that native speakers have not reviewed yet.
- A headless session whose agent program ended within milliseconds of starting could stay in Working for good, with its prompt file left under `.formsubstrate/prompts/`. It now ends as Done or Failed like any other run, and the prompt file is removed.

## 0.27.0 · 2026-12-11

Grok as the fifth agent program, one-click installs, safer starts on Windows, the family's 26 themes and interface size, and an applications menu entry for the AppImage.

Added

- Grok (xAI's Grok Build) beside Claude Code, Codex, Cursor and Antigravity: in New Session, Preferences, Agents, and as a terminal tab. A Grok session gets the session's MCP servers through a private `.mcp.json` in its worktree, kept out of git and taken out when Grok stops; Grok runs interactive sessions only.
- The terminal dock and the Terminal menu open a plain tab of Codex, Cursor, Antigravity or Grok, as they did for Claude Code. An empty dock now opens on Claude Code when it is installed, and on your shell otherwise.
- Install buttons: Install Claude Code, Codex, Cursor, Antigravity or Grok (in the dock's + menu in place of a program that is not found, in the Agents menu and in the command palette) runs the maker's own install line in a terminal tab, printed first, only when you click it. When the tab ends, Substrate looks again and opens the program. A Grok tab that fails says how Grok signs in (a SuperGrok or X Premium+ plan, or an xAI API key).
- Themes: the Form family's set, 26 in all with 13 light: Substrate's own 14 plus FORM-DARK, Studio Dark, NodeMode Dark, Light, GitHub Dark, Midnight Blue, Sand, AMOLED Black and the new Paper, Mist, Sage and Blossom. New installs start on FORM-DARK with Substrate's violet `#a077e0`. Your saved theme and accent stay exactly as they are; if you never picked a theme you keep Studio Dark, and you can switch at any time. Forest, Ember, Violet Haze, Slate, Mono Ink, Deep Ocean, Rose Noir, Terminal Green and High Contrast leave the picker but keep working for anyone who has one chosen.
- Interface size in Preferences, Interface: 75, 90, 100, 110, 125 or 150%, or a custom size from 50 to 200%, applied before the window first shows. View has Zoom In, Zoom Out and Actual Size (`Ctrl` or `Cmd` with `+`, `-` and `0`). In the desktop app it is the window's own page zoom, so text stays sharp. A size set with the old Interface scale is carried over once.
- Linux AppImage: Substrate adds itself to your applications menu with its icon on first start, says so once with a Remove button, and Preferences, Interface, Window has Add to the applications menu (AppImage) to turn it off at any time.
- Home's side panel shows the Substrate mark, the name and "by nodemode.ai".

Changed

- The shared agent finder is version 1.2.0 (Grok, Cursor's Windows install line, short names on Windows).
- Text on the accent colour (primary buttons, the selected Preferences tab) is black or white, whichever reads better on your accent.
- AMOLED Black and FORM-DARK are true black on every surface, fields and raised panels included.
- A headless session's prompt, and every message sent to it afterwards, reach the agent on standard input (Claude Code, Codex) or through a private file in the worktree (Cursor, Antigravity), never as a word on the command line.
- Reset Zoom is now Actual Size.

Fixed

- Windows: a Cogentics member's turn, a graph run's agent node, a Claude Code session and a Codex session no longer stop with a command interpreter refusal when Claude Code or Codex is a batch program. The system note goes in a private file, Codex's MCP settings go as words cmd.exe passes unchanged, and paths fall back to short or relative names. Cogentics turns now find Claude Code the way every other start does, including a path set in Preferences.
- Windows: the terminal tab starts PowerShell or cmd.exe when `COMSPEC` is empty or names a missing file.
- Windows: the installer stops a running engine before it replaces or removes files.
- Linux AppImage no longer crashes at start on Wayland desktops; it uses the system's Wayland libraries when present; FORMSUBSTRATE_BUNDLED_WAYLAND=1 keeps the AppImage's own copies; deb, rpm and Flatpak are not affected.
- A Cogentics turn that writes a lot of error output no longer hangs until it times out, and a timed-out turn is cleaned up.

## 0.26.1 · 2026-11-30

A small fix release for Windows. 0.26.0 was never published, so this release also carries everything listed under it.

- Windows: the app builds again. The step that packs the engine stopped with "unrecognized arguments" because the licence notices file and the option after it ran together into one argument.

## 0.26.0 · 2026-11-30

Menus that keep clear of the menu bar, and a sign when a menu has more rows below.

- A menu from the menu bar now always opens just under its name and is at most three quarters of the window tall; the rest scrolls. Before, a long File or View menu in a short window could open at the top of the window, over the menu bar.
- A menu that is cut off shows a soft fade and a small pill with a down arrow at its bottom while more rows remain. Both go when you reach the last row and come back when you scroll up. A menu that fits shows nothing, and with reduced motion turned on the hint appears and goes without a fade.
- Right-click menus (the editor, tabs, files, history, branches, the terminal and the studio canvas) still open at the pointer, but never above the menu bar, never taller than three quarters of the window, and with the same hint.
- A workspace you have not trusted yet: starting an agent session or an editing graph run waits for trust, and Substrate's git commands run none of the repository's own hooks, filter drivers or signature programs, and look into submodules by commit only.
- Windows: agent programs, stdio MCP servers and tasks installed as npm `.cmd` launchers start without `cmd.exe`, so prompts and paths reach them as written; other batch programs refuse arguments `cmd.exe` would change. Stopping a run uses the `taskkill` in the Windows system folder.
- A shell command that an agent run stops on a timeout now also stops the programs it started in the background.
- A second clone into the same folder name is refused at once, and a failed clone only removes the folder it made.
- Preferences, Updates can show the third-party licence notices, which also ship beside the app.

## 0.25.4 · 2026-11-25

The first public version. 0.25.3 was never published: its Mac builds were refused by Apple's notary service, so everything listed under it below is released here.

- macOS: the app can be notarized. Its engine folder is now bundled with no links and without Python's framework folder, and every program inside it is signed before the app is. In 0.25.3 Apple rejected the Python library inside the engine as having an invalid signature, on Apple silicon and on Intel.
- macOS: a frozen engine that cannot start now stops the build with a sentence, before anything is bundled.

## 0.25.3 · 2026-11-25

Starting and stopping, made sturdier before the first public build.

- If Substrate's engine cannot start, the message now appears before any window closes and shows the engine's last lines, including where its log is.
- The Linux packages (`.deb`, `.rpm` and AppImage) find their engine again; since the rename they looked for it in the wrong folder.
- The engine keeps a log from its first line, so a refused or replaced start is recorded.
- Opening the engine program on its own (for example by double-clicking it) now opens Substrate instead of running an engine with no window.
- Logs and guides name repositories instead of folders on a build machine.

## 0.25.2 · 2026-11-22

The community files every Form app carries.

- `CODE_OF_CONDUCT.md`: how people in the project treat each other, and where to report a problem.
- `CONTRIBUTING.md`: how to set up, the checks to run before a pull request, how changes land and how releases are made.
- `SECURITY.md` now follows the family's layout: supported versions, private reporting through the repository's Security tab, and what counts as a security problem, ahead of the description of how Substrate protects your computer.

## 0.25.1 · 2026-11-22

Documents brought up to date; one small fix.

- `SECURITY.md`: how to report a security problem privately, and how Substrate protects your computer (local only, the window key, session and client tokens, workspace trust, where secrets are kept).
- The README says plainly what Substrate is today and what it does not have.
- The user guide, the release notes for maintainers and the parity table were checked against the app and corrected.
- The web search plugin now sends the app's real version in its user agent; it said 0.17.

## 0.25.0 · 2026-11-22

Tasks, your own shortcuts, the family's four agent programs, and FormNET.

- Tasks: Run > Run Task... lists the tasks of `.formsubstrate/tasks.json` (or `.vscode/tasks.json` when there is none) and the scripts of `package.json`. Run Build Task is `Shift+Ctrl+B` (`Shift+Cmd+B` on a Mac), Stop Task ends a task, and Configure Tasks writes a starter file. A task runs in a terminal, only in a workspace you have trusted, and its errors appear in Problems.
- Shortcuts can be changed: Preferences > Keys has Change, Remove, Reset and Reset All, warns when a key belongs to another command, and keeps your changes after a restart.
- Sessions for Codex, Cursor and Antigravity beside Claude Code: New Session offers the programs found on this computer, each in its own worktree. Codex gets the session's MCP servers; Cursor and Antigravity are started plainly. Gate cards need Claude Code. Preferences > Agents shows what was found and takes a path for each program.
- Route through FormNET (Preferences > Terminal, off by default): new terminals and sessions use FormNET's proxy on this computer and trust its certificate, so FormNET can show what they send. If FormNET is not running, terminals start without it.
- Claude Code in the editor (Preferences > Agents, off by default): Claude Code in a Substrate terminal can read Problems, the open files and your selection, and show a change for you to accept or reject. It follows the connection Claude Code documents for VS Code and has not been tried with every version of Claude Code.
- Removing a workspace's trust stops its running tasks.

## 0.24.0 · 2026-11-22

More languages, quick fixes, and a debugger with the features people expect.

- Custom language servers: Preferences > Language Servers > Custom servers takes a program, its arguments and file extensions, with one-click presets for Rust (rust-analyzer), JSON, HTML, CSS and YAML. Substrate shows the install line and never installs a server. A custom server runs only in a workspace you have trusted.
- Quick fixes: a light bulb marks a line with fixes; `Ctrl+.` (`Cmd+.` on a Mac), the editor's new right-click menu and a problem's tooltip list them. Organize Imports is `Alt+Shift+O`. A fix is one undo.
- Debugger: conditional breakpoints, hit counts and logpoints from a right-click in the breakpoint gutter; a Watch list; a launch file (`.formsubstrate/launch.json`, or `.vscode/launch.json` when there is none) with a configuration picker. Breakpoints and watches are remembered per workspace.
- Node.js debugging through Microsoft's js-debug. Substrate does not download it; set its folder in Preferences > Language Servers > Run and Debug.
- Workspace trust for language servers, the debugger and triggers is now kept by the engine, so another program on your computer cannot start a workspace's server or debugger by claiming the workspace is trusted.
- The Format Document shortcut (`Alt+Shift+F`) now works.

## 0.23.0 · 2026-11-22

Routine git work without leaving Substrate.

- Branches: the branch button in Source Control and the branch in the status bar open a menu to create a branch from any start point, switch to a local or remote branch, and delete one. A switch that would overwrite your changes is refused and offers to stash first.
- Fetch and Pull. Pull fast-forwards; when your branch and its upstream have both moved it says so and changes nothing unless you choose Pull with a Merge Commit. A merge that conflicts is undone.
- Stashes: stash changes with or without untracked files, then apply, pop or drop from the Stashes list.
- Tags: create a lightweight or annotated tag and push it.
- Merge conflicts: a conflicted file opens with Accept Current Change, Accept Incoming Change and Accept Both Changes above each conflict. Source Control lists conflicted files under Merge Changes with Accept All Current, Accept All Incoming and Mark Resolved, and Commit finishes the merge.
- File History: from a tab, the Files panel, a Source Control row or the palette, see a file's commits across renames and open the diff of any of them.
- An agent session's worktree stays on its own branch; switch and pull are for your workspace.

## 0.22.0 · 2026-11-22

The everyday editing a code editor is expected to have.

- Go to File: Ctrl+P (Cmd+P on a Mac) finds a workspace file by part of its name. Recent files come first, `name:120` opens at line 120, and `>` switches to commands.
- Replace across files: type a replacement in Search and choose Replace all. Each file is listed with a checkbox and a diff before anything is written; files with unsaved changes in a tab are left out, and open tabs without changes show the new text at once. A file that changed after the preview is refused.
- Regular expression search works without ripgrep installed, in the window and for agents through the MCP search tool. A pattern that would run for ever stops after a few seconds.
- Code folding, auto save (off until you turn it on; it never saves over a file changed on disk) and format on save (through the language server; the file is saved anyway if formatting does not answer).
- Alt+click (Option+click) adds a cursor, Alt+Shift+drag selects a column, and brackets are coloured by depth. All four are in Preferences > Editor.
- About 80 short labels, such as status words in Git, formslot and Cogentics, showed in English in every language; they are now translated.
- A slow language server no longer leaves an error behind while it starts.

## 0.21.0 · 2026-11-22

Substrate's MCP server works from the installed app and for outside clients you approve, and agents can read more of what the window shows.

- Preferences > Agents > MCP clients: add Claude Code, Codex or Cursor running outside Substrate. The token is shown once with a ready config snippet; Substrate keeps only a hash of it. A client can read the open workspace, the session list and session status, graph runs, FormSlot slots and language-server problems; it cannot write, comment, read terminals or answer gates. Remove a client and its token stops at once.
- The installed app's engine takes `--mcp`, so outside clients need no source checkout, and agent sessions of the installed app now get Substrate's own MCP server too.
- Five new read-only tools: `run_list` and `run_status` for graph runs, `gate_notes`, `formslot_slot` for the slots a file belongs to, and `problems` for what language servers report. 14 tools in all, 13 read-only.
- The server follows MCP 2025-11-25 and 2025-06-18. A request naming a protocol version it does not follow gets a clear 400 instead of being served.
- `./formsubstrate agents sync` writes the tool reference agents read, and the check workflow fails when it is out of date.
- A second skill pack, `formsubstrate-use`, helps people and agents use Substrate: sessions, review, gate cards, MCP clients and graph runs.
- The two preset skills say when an agent should use them.

## 0.20.0 · 2026-11-22

Substrate wears the suite's look and speaks the family's 30 languages.

- Studio Dark, the suite's theme, is the default for new installs, and Substrate's accent is purple (`#a077e0`) everywhere. If you were on Substrata without choosing it, you stay on Substrata; a theme you chose is kept. An accent that Substrate had set for you (the old orange or violet) becomes the new purple; one you chose is kept.
- A new AMOLED theme with a pure black background.
- With Auto on, the window opens in the system's light or dark choice from the first frame. With no dark theme chosen, dark is Studio Dark.
- The splash is dark with a purple bar. If the window cannot be built, or the engine does not answer within 90 seconds, a dialog says so instead of leaving the splash up or the app running with no window. A light theme no longer shows a dark frame behind the page as the window appears.
- Side panel heads and lists follow the suite's style: a strip with the panel name as a chip, and rounded rows where the chosen one glows.
- The recipe list in Triggers, the visit list in the Inspector and the model list in Cogentics change in place without flicker.
- Welcome's Preferences button opens Preferences at the API key.
- Every interface language the family ships: English, Spanish (Spain and Mexico), Portuguese (Brazil), French (France and Canada), German, Italian, Dutch, Danish, Finnish, Norwegian, Swedish, Russian, Polish, Czech, Hungarian, Ukrainian, Turkish, Greek, Serbian (Latin), Chinese (Simplified and Traditional), Japanese, Korean, Indonesian, Thai, Vietnamese, Arabic (right to left) and Hindi. Choose one in Preferences > General > Language; the window opens in it from the first frame.
- The skill source chip in Sessions reads workspace or personal.

## 0.19.0 · 2026-11-22

Owner-only changes need the window's key, keys are handled without waking the keychain, and Substrate says what it sends over the network.

- Starting, resuming, stopping and removing a session, every git change (stage, unstage, discard, commit, push, Sign and Push, rewind, snapshots, identity, review comments) and every workspace change (open folder, forget recent, write, new folder, rename, delete) now need the window's key. Before, another program on this computer that knew the engine's address could make them. Reading stays open to this computer.
- Opening Welcome or Preferences no longer reads the keychain, so it raises no keychain prompt. Whether a key is saved comes from a small index that holds names only. The keychain is read when a key is used and written when you save or remove one.
- On a computer with no system keychain, a saved key goes into a file in the data folder that only your user can read. Before, saving answered an error.
- After an upgrade a key may show "Not checked yet" until it is first used, saved again or removed.
- The README and the guide list what Substrate sends over the network and when. It collects no usage data.
- The sample snippet draws its picture locally instead of loading one from the web.
- Failures that were swallowed are now logged where they matter.

## 0.18.1 · 2026-11-22

Release paperwork and checks for the first family build.

- The README's release links open this repository's own Releases page, where FormCompiler drafts each release. Before, they pointed at FormCompiler's releases, which holds none.
- This changelog.
- `docs/RELEASE.md` says what Microsoft and Apple say today: no certificate gives SmartScreen reputation at once, Artifact Signing (formerly Trusted Signing) is the recommended service, and Apple's notarization pages are readable and list what notarization needs.
- The check workflow type-checks the desktop shell on Windows and macOS (`cargo check --locked`).
- Three routes under `/api/presets/graphs` that could never be reached are removed from the runs router. The presets service answers the same addresses as before.

## 0.18.0 · 2026-11-22

Substrate starts once, finds Claude Code wherever a terminal would, and recovers from an engine left running.

- Opened from Finder, the Dock or the Start menu, Substrate finds Claude Code in the usual install folders and on your login shell's PATH. Before, it looked only on the short PATH such a launch gets and reported Claude Code missing. `FORMSUBSTRATE_CLAUDE_BIN` points it at one program.
- Terminals and agent sessions get that same PATH, with the program's own folder first.
- Opening Substrate a second time brings the running window forward. Before, the second start ended with "The Substrate engine failed to start".
- On Windows the engine now leaves when the app is gone, and a start that finds an engine left without its app ends it and carries on.
- The engine starts when it is given no output streams.
- The Web Inspector is in debug builds only.
- The Preferences switch "Check for updates at start" is removed; nothing read it. Updates come through FormPortal.

## 0.17.1 · 2026-11-22

Fixes for the first family build.

- A check workflow (`ci.yml`) builds and type-checks the window, installs the pinned engine on Python 3.13, runs its self check and compile, and checks the shell scripts' syntax.
- The Windows engine freeze passes the skill presets and the recipe presets as two `--add-data` arguments.
- `build_app.bat` stops with a message and exit code 1 when the engine or the window install fails.
- The Windows install from source has its window step, and the engine install prefers the Python on the path.
- The macOS engine installs the same pinned versions as `requirements.txt`.
- The window install runs `npm ci`, so it installs exactly the tracked `package-lock.json`.
- The macOS bundle maps the engine folder once.

## 0.17.0 · 2026-11-21

The app is Substrate.

- The application is Substrate, the family name is FormSubstrate, and every name a program reads is `formsubstrate`: the repository, the launcher, the packages, the bundle id `ai.nodemode.formsubstrate`, `FORMSUBSTRATE_*` variables, data folders, the MCP server and the skills.
- State from the former name is carried over once: the data folder, keychain entries, window storage, workspace folders and snapshot refs.
- Variables and webhook headers under the former name are still accepted, with a notice in the log.
