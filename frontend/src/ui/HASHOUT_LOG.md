# HASHOUT_LOG · frontend/src/ui (pickers, trust, Home) · formsubstrate

Current build version: v0.25.1
Last updated: 2026-11-22

### frontend/src/ui/path-picker.ts · pickPath, PathPicker

- refers-to: frontend/src/ui/path-picker.ts :: pickPath, PathPicker; frontend/src/styles/path-picker.css; backend/app/routers/workspace.py :: browse
- kind: rationale
- logged: v0.8.0 · 2026-10-30

The desktop app uses the Tauri dialog plugin (capability `dialog:allow-open` is already granted). The browser build has no native dialog, so an in-window dialog lists directories through the engine and never runs anything. The first listing is fetched before the dialog opens, so it never paints empty; later folder changes keep the old rows until the new ones arrive and patch them by path. The list box has a fixed height and the status line a fixed height, so errors and long paths do not move anything. Keys: arrows, Home, End, PageUp, PageDown move; Enter or ArrowRight enters a folder or chooses a file; Backspace or ArrowLeft goes up; letters jump by prefix (the buffer clears after 700 ms and on any other key). The typed path field is built hidden and shown only when the preference "Allow typing absolute paths" is on.

### frontend/src/ui/open-folder.ts · openFileAt

- refers-to: frontend/src/ui/open-folder.ts :: openFileAt, setFileOpener
- kind: rationale
- logged: v0.8.0 · 2026-10-30

The engine reads files only inside the workspace, so there are no loose file tabs. This follows the old substrata: a file inside the open workspace opens in place; a file outside it makes its folder the workspace (asked first when another workspace is open) and then opens the file.

### frontend/src/io/trust.ts · setTrusted

- refers-to: frontend/src/io/trust.ts :: isTrusted, setTrusted, trustQuery; frontend/src/ui/trust-banner.ts :: TrustBanner; frontend/src/io/lsp.ts :: lspSocketUrl; frontend/src/io/debug.ts :: DapConnection
- kind: rationale
- logged: v0.8.0 · 2026-10-30

The engine runs workspace-local language servers and the workspace venv python only when the socket URL carries `trust=1`. The window adds it only for a workspace whose path is in the `trustedWorkspaces` preference. A banner asks once per path when the engine reports `localTools` for it; both answers are remembered (`trustAsked`), so Not now does not ask again. Revoking is in Preferences, Workspace, and the File menu command Trust This Workspace toggles it. A change restarts the language servers through `lsp-restart` so the new socket URL is used. The banner is fixed above the page at the temp layer and hidden by attribute, so showing it moves no layout.

### frontend/src/ui/home.ts · Home

- refers-to: frontend/src/ui/home.ts :: Home, TILES; frontend/src/ui/home-files.ts :: HomeFiles; frontend/src/styles/home.css
- kind: rationale
- logged: v0.8.0 · 2026-10-30

The formvis Home skeleton, class names and tokens are unchanged. The content is for building Form family apps: Open folder, Open file, Clone, New Form app and New Claude session in the Create list; a hero for opening a repository; a Quick actions grid (Claude session, Claude terminal, New Form app, Review changes, Start formslot, Language servers) in place of the size tiles; recent workspaces with git branch and changed count; sessions. The typed path row sits in the hero from the start with `visibility: hidden` and `inert` while the preference is off, so turning the preference on moves nothing.

### frontend/src/styles/shell.css · .cv-doc-tabs .cv-brand

- refers-to: frontend/src/styles/shell.css :: .cv-doc-tabs .cv-brand; frontend/src/styles/workbench.css :: .cv-wb
- kind: rationale
- logged: v0.8.0 · 2026-10-30

The Home button's section and the activity rail both take their width from `--cv-rail-w`. The rail has a 1px right border, so the button section carries the same border (transparent) and its icon centres on the same x as the rail icons.

### frontend/src/ui/new-app-dialog.ts · CloneDialog, NewAppDialog

- refers-to: frontend/src/ui/new-app-dialog.ts :: CloneDialog, NewAppDialog, followCloneJob, PathField; frontend/src/io/create.ts :: create; frontend/src/styles/new-app.css; frontend/src/app.ts :: clone-repo, new-form-app
- kind: rationale
- logged: v0.10.0 · 2026-10-30

Both dialogs are built once, on first use, and only patched afterwards: the folder pick is a read-only field plus a Browse button over `pickPath('folder')` (the Tauri dialog in the desktop app, the path picker in the browser build). The progress bar, the status line and the hint line always occupy their space (the line has a minimum height for two lines), the buttons only toggle `disabled` and their label, so opening, typing, picking and running move nothing. The dialog frame takes the glass tokens (`--glass-*`) as the menus do. Clone: the folder name follows the address until the person types one; Stop cancels the engine job, the dialog stays until the job reports; the job also shows in the status bar jobs list while it runs, and finishing opens the folder through `openFolderAt`, which asks about unsaved files first. New app: the port field starts at the engine's suggested free block and follows the destination until the person types a port; every edit is checked by the engine after 300 ms. Home needed no change: its Create buttons and tiles read the command's `enabled` state, so registering the two commands (instead of `soon`) enabled them in place, and the File menu and palette entries follow. `io/create.ts` has its own copy of the window-token plumbing of `io/formslot.ts` (`owner` is not exported from there); fold the two when formslot.ts is next open for editing.

### frontend/src/ui/new-app-dialog.ts · busy handling

- refers-to: frontend/src/ui/new-app-dialog.ts :: CloneDialog.close, CloneDialog.sync, CloneDialog.run, NewAppDialog.sync, NewAppDialog.send, followCloneJob, escapeWhenAdrift
- kind: rationale
- logged: v0.10.0 · 2026-10-30

Disabling the focused field dropped focus to the page body, where the scrim's Escape handler never hears keys. Entering busy now moves focus to Stop (Clone) or Cancel (New app) before the fields are disabled, leaving busy puts it back on the address or name field, and a document-level Escape listener covers the case where focus is outside every scrim. The Browse label has its own class; before, the label was written into the 14px icon span and the icon vanished. Closing a running clone asks "Stop cloning?"; on yes the job is cancelled, the dialog closes and the outcome is toasted without opening the workspace. A New app request cannot be stopped, so closing only dismisses: the toast reports the result and the workspace is not opened. A poll error in followCloneJob is retried with doubling back-off up to four times (a 404 ends at once); after that the job stays in the jobs list labelled as connection lost, and its Stop button cancels and removes it. The port field refills the suggested block after a destination change unless a valid port was typed, and partial input of one to three digits shows no error and no port range.

### frontend/src/ui/new-session.ts · permission mode select, prefs agentPermissionMode

- refers-to: frontend/src/ui/new-session.ts :: NewSessionDialog; frontend/src/ui/prefs.ts :: agentPermissionMode, PERMISSION_MODES; frontend/src/ui/settings.ts :: Agents section
- kind: rationale
- logged: v0.10.0 · 2026-10-30

The New Agent Session dialog has a Permission mode select (Accept edits, Ask, Plan only) and a note that is always laid out at a fixed height; for an interactive session both are dimmed and the note says interactive sessions ask in the terminal, so choosing a mode causes no layout shift. The default comes from Preferences, Agents, Headless permission mode (`agentPermissionMode`, default `acceptEdits`). bypassPermissions is not offered anywhere. Settings also listens for `subform:open-settings` (detail.section) so a panel can open Preferences at a section, and dispatches `subform:identity-changed` after the identity is saved.

### frontend/src/ui/status-formslot.ts · FormslotStatusItem.paint

- refers-to: frontend/src/ui/status-formslot.ts :: FormslotStatusItem
- kind: rationale
- logged: v0.10.0 · 2026-10-30

When formslot is installed, a workspace is open and `workspaceCorpus` is null, the tooltip now says the workspace is not indexed and no gates run there (the PreToolUse hook fails open). The status item reads the workspace from the `workspace` store singleton, so it needs no change to status.ts.

### frontend/src/ui/terminal-dock.ts · TerminalDock (gates event handler)

- refers-to: frontend/src/ui/terminal-dock.ts :: TerminalDock, scheduleGates, paintGate, answerGate
- kind: rationale
- logged: v0.13.0 · 2026-10-30

The gate banner was repainted only inside the animation frame queued by `scheduleGates`, so for up to one frame after a `gates` event the banner could still show the previous gate id and a click in that window answered the wrong (already closed) gate. The `gates` handler now calls `paintGate` synchronously (it patches text, hidden flags and disabled state in place, so no node is rebuilt) and still queues `scheduleGates` for the tab badges; `answerGate` reads `this.gateId` set by that paint. The `sessions` event keeps the queued path because it only changes tab state.

### frontend/src/ui/settings.ts, prefs.ts · "Check for updates at start" removed

- refers-to: frontend/src/ui/settings.ts :: Settings (General, Updates); frontend/src/ui/prefs.ts
- kind: removed-code
- logged: v0.18.0 · 2026-11-22

Preferences showed a switch "Check for updates at start" on General (group Startup) and again on Updates. It was stored under `formsubstrate.updateAtStart` in local storage and nothing read it: Substrate has no updater, and updates come through FormPortal (the owner's decision). Removed: the two `toggleRow` rows `updatesGeneral` and `updatesPanel`, the Startup group on General, their three lines in `sync`, and from `prefs.ts` the key `UPDATE_KEY`, `updateAtStart()` (`localStorage.getItem(UPDATE_KEY) !== '0'`) and `setUpdateAtStart(on)`. The Updates page keeps the version row and now says "Updates come through FormPortal." A stored `formsubstrate.updateAtStart` value is left where it is and never read.

### frontend/src/ui/settings.ts · Anthropic API key row reads the index status

- refers-to: frontend/src/ui/settings.ts :: Settings.keyState, refreshRemote, paintKey, storeKey, dropKey; frontend/src/io/secrets.ts :: SecretStatus, secretStatus, saveSecret, secretStatusText
- kind: rationale
- logged: v0.19.0 · 2026-11-22

`GET /api/secrets/{name}` now returns `{present: boolean | null, state: 'saved' | 'absent' | 'unknown', store: 'keychain' | 'file' | null}` from the engine's index, with no keychain read, and `PUT` returns the same status after saving (see `backend/app/services/HASHOUT_LOG.md`, secret_store entry of v0.19.0). `io/secrets.ts` replaces `hasSecret(name): Promise<boolean>` (`r.present === true`) with `secretStatus`, makes `saveSecret` return the status, and adds `secretStatusText`, shared with Welcome. The key row keeps `keyState: SecretStatus | null` in place of `keyPresent: boolean | null`. Status text: the store-aware text, and for unknown "Not checked yet. Save the key again or remove it to settle this."; Remove is enabled for saved and unknown (removing an absent key is harmless and settles the state), disabled for absent, null or busy. After Save the row shows the store the engine reports; after Remove it is absent. The note under the row now says the key may be kept in a user-only file where there is no keychain, and that opening the page does not touch the keychain. The 503 note "The system keychain is not available." stays for the engine's 503 on a refusing keychain, which a status read no longer returns. Removed: `this.keyPresent = await hasSecret(API_KEY_SECRET);`, `t(this.keyPresent ? 'Saved in the system keychain' : 'Not set')`, `off(remove, this.keyPresent !== true || this.keyBusy);`, `this.keyPresent = true;` and `this.keyPresent = false;`. Text only changes in place, so the row does not reflow beyond the length of the status line.

### frontend/src/ui/inspector/index.ts · NodeInspector.paintRun visit options patched by key

- refers-to: frontend/src/ui/inspector/index.ts :: NodeInspector.paintRun (visitSel); frontend/src/ui/dom.ts :: patchList
- kind: removed-code
- logged: v0.20.0 · 2026-11-22

The Run tab's visit select was rebuilt whenever the number of visits changed: `this.visitSel.replaceChildren(...visits.map((v, i) => new Option(\`${t('Visit')} ${v.n}\`, String(i))));` followed by `this.visitSel.value = String(this.selectedVisit);`. Its options are now patched with `patchList`, keyed by the visit index: a new visit adds one option at the end, a shorter run removes the extra ones, and every kept option has its label rewritten in place only when the text differs. The select element, its focus and the enhanced dropdown button beside it stay; the value is written only when it differs from the chosen visit. The choice of the newest visit when the count changes is kept as before.

### frontend/src/ui/settings.ts · Preferences checked against the FormVis node-wire dialog

- refers-to: frontend/src/ui/settings.ts :: SettingsDialog (constructor, add, markSection, scrollToSection, foldSection, queueSpy, drawWire); frontend/src/styles/dialogs.css :: .cv-prefs-*
- kind: rationale
- logged: v0.20.0 · 2026-11-22

Compared line by line with FormVis `app-dialogs.ts` (the constructor's rail, wire and port, and `showSection` to `drawWire`) and `dialogs.css` (`.cv-prefs-rail` to `.cv-prefs-port::after`): the class names, the constants (rail key, 700 ms spy mute, 12 px scroll pad, 24 px spy edge, 10 px wire radius, the 0.45 trunk, the `H -7` end), the order of open (mark, open, scroll, wire) and the rules match, with the FormVis literals replaced by the tokens of the same value. Nothing was changed. The key and every other setting live in a Preferences card: the Anthropic API key in Agents, the identity in Git and Identity, the formslot folder in formslot. Buttons elsewhere that need one open Preferences at that card through `formsubstrate:open-settings` with `detail.section` (Source Control at Git and Identity, the Home formslot card at formslot, and from v0.20.0 Welcome at Agents). Checked under a 4x CPU and slow network in headless Chrome: after each tab choice and each scroll position the wire starts on the chosen tab's right edge at its middle and ends on the port, and no layout shift is recorded.

### frontend/src/styles/workbench.css, shell.css · group chips and card rows from the FormVis recipe

- refers-to: frontend/src/styles/workbench.css :: .cv-wb-side-head, .cv-wb-side-title, .cv-wb-right-head, .cv-wb-right-title; frontend/src/styles/shell.css :: .cv-list-row
- kind: removed-code
- logged: v0.20.0 · 2026-11-22

Logged here because this worker could not write the styles log. The side and right panel heads were small uppercase muted labels (`color: var(--text-muted); font-size: var(--fs-11); font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase;`). They now follow FormVis `panels.css` (the group header as a dark strip, the panel's name as a raised chip): the head takes `--group-head`, and the title is a chip with a `--line-3` hairline, `--radius-md` and `--surface-raised`, at the same head height, so nothing below moves; an empty title is hidden by visibility, keeping its space. List rows (the command palette) were flat (`border-radius: var(--radius-sm)`, selected `background: var(--accent-color-dim)`); they are now rounded cards on the layer-row recipe: `--radius-md`, a hairline on hover and, when selected, the gradient from `--surface-raised` to `--accent-glow` with an `--accent-line` hairline, drawn as an inset shadow so the row keeps its size. Checked and already matching FormVis: document tabs with rounded tops and the raised active tab, the dialog recipe (blurred scrim, `--radius-2xl` of 14 px, the white primary button), the numeric field and the slider (`.cv-num`, `.cv-slider-ctl`, the Preferences range recipe), and the segmented bar in `review.css`, which is FormVis `shell.css`'s hairline version. Left out on purpose, as an editor differs: no tool rail and no dot grid (there is no canvas; the activity rail is the editor's), the options row stays as it is, the file tree and search rows stay dense flat rows like an editor's, and there is no row splitter because the side and right columns show one panel at a time and never stack groups.

### frontend/src/ui/dom.ts · revealApp sends the page's background; frontend/index.html · the icon link

- refers-to: frontend/src/ui/dom.ts :: revealApp; frontend/index.html :: head; src-tauri/src/reveal.rs :: app_ready
- kind: rationale
- logged: v0.20.0 · 2026-11-22

`revealApp` called `invoke('app_ready')` with nothing. It now reads the body's computed background and sends it as `bg` (three numbers, or null when it cannot be read), as FormDeck's page does, and the shell sets the main window's own background to it before showing the window. With a light theme the window behind the page was the dark default until the page covered it; now the two match from the first shown frame. `index.html` gains `<link rel="icon" type="image/png" href="/icon.png">`: the browser asked for `/favicon.ico` on every load and logged a 404. Type-checked; not seen in the desktop app.

### frontend/src/ui/terminal-dock.ts, frontend/src/styles/terminal.css · a family exception: Substrate keeps its own terminal dock

- refers-to: frontend/src/ui/terminal-dock.ts :: TerminalDock; frontend/src/styles/terminal.css; backend/app/routers/terminal.py; backend/formsubstrate_ptyhost.py
- kind: warning-context
- logged: v0.20.0 · 2026-11-22

The family's shared terminal panel is FormVis's `frontend/src/dock/` (version 2.2.1, fifteen files whose SHA-256 values are in its `MANIFEST.json`), copied byte for byte with everything app-specific in an adapter. Substrate does not take it, by the owner's decision of 22 November (handoff question Q4): it keeps its own terminals and sessions, recorded as a family exception beside formAT's. The reason is what the dock would have to carry for an editor: terminals that outlive an engine restart through the pty-host (`formsubstrate_ptyhost.py`), a Claude Code tab per session bound to that session, and the gate cards (FormSlot's gate type) that hold an agent until the person answers. Substrate does take the family's finder for agent programs (`backend/app/services/agent_lookup.py`, 1.1.0 since v0.25.4, unchanged; see `backend/app/core/HASHOUT_LOG.md`, v0.18.0), so its terminals and the dock find the same programs the same way. No file of `frontend/src/dock/` is in this repository, so there is nothing to keep in step with the manifest; if Substrate takes the dock later, the copy must match the manifest and this entry is closed. The dock's look (tokens, tab chips, the accent line) is still the family's: `terminal.css` reads only tokens.

### frontend/src/ui/settings.ts · SettingsDialog.mcpCard, the MCP clients card in Agents

- refers-to: frontend/src/ui/settings.ts :: mcpCard, mcpConfig, paintMcp, forgetMcpToken, copyMcp, loadMcp, addMcp, removeMcp, refreshRemote; frontend/src/io/mcp-clients.ts :: listMcpClients, addMcpClient, removeMcpClient
- kind: rationale
- logged: v0.21.0 · 2026-11-22

Owner decision Q8. The card is built once in the constructor and only patched: a keyed list of approved clients (name, then added and last used in the `.cv-prefs-keycombo` slot, and Remove, which confirms through `confirmAction`), a name field with Add client, a status line, a read-only token field, a format pick (JSON for Claude Code and Cursor, TOML for Codex), a read-only snippet and Copy token and Copy config. Requests go through `owner` with the window key in `io/mcp-clients.ts`.

The token is shown once. It lives only in `mcpShown` and fills the token field and the snippet, both always laid out (the snippet carries `<token>` until then), so nothing moves when it appears. It is dropped when the card leaves the Preferences pages' viewport (an `IntersectionObserver` with the pages as root, which also fires when the dialog closes), when the dialog opens again, before another client is added and when its own client is removed. The snippet's command is `formsubstrate-engine` with `--mcp` when the page runs inside the Tauri shell and `./formsubstrate` with `mcp` otherwise; the note under the card names both.

Zero shift: the empty state is a `.cv-prefs-keyrow` the same height as a client row (its hidden button, `style="visibility: hidden"`, keeps the height), and exactly one of it and the list is shown, so the first add and the last remove do not move the card; a second client adds one row. The status line holds a no-break space when empty so it keeps its line height. The snippet borrows `cv-st-ta` from `studio.css` (fixed 108 px, code font); a prefs class in `dialogs.css` would be cleaner. Measured in headless Chrome under 4x CPU throttling against a live engine with a made-up data folder: no `layout-shift` entry and no change in the positions of the token field, snippet and status line on add and on remove.

New English keys, not yet in the 29 tables: listed in the v0.21.0 worker report.

The empty row's placeholder button first hid itself with an inline `style="visibility: hidden"`. It now carries the class `is-spacer`, with the rule `.cv-prefs-keyrow .cv-btn.is-spacer { visibility: hidden; }` in `dialogs.css`, as the rest of the window keeps space with classes (`.is-idle` in `formslot.css` and `lsp.css`). Same computed style, same box; the window has no inline style in `settings.ts`. The snippet uses the textarea recipe `cv-st-ta` from `studio.css` (token padding and line height); a Preferences-specific class can replace it if the two ever need to differ.

### frontend/src/ui/settings.ts · SettingsDialog Editor card (Saving group, bracket colours); frontend/src/ui/prefs.ts · editor saving and bracket prefs

- refers-to: frontend/src/ui/settings.ts :: SettingsDialog constructor (editorAutoSave, editorAutoSaveDelay, editorFormatOnSave, editorBrackets, pickEditor), SettingsDialog.sync; frontend/src/ui/prefs.ts :: Prefs, DEFAULT_PREFS, loadPrefs, AUTO_SAVE_DELAYS, EDITOR_PREFS_EVENT
- kind: rationale
- logged: v0.22.0 · 2026-11-22

Four prefs were added with defaults: `editorAutoSave` false, `editorAutoSaveDelay` 1000 (only 500, 1000, 2000, 5000 or 10000 ms load; anything else falls back to 1000), `editorFormatOnSave` false, `editorBracketColors` true (VS Code has bracket pair colouring on by default). The Editor card keeps its Text group and gains "Bracket pair colours" there, plus a Saving group with Auto save, Auto save delay (a select, enhanced by the window's dropdown) and Format on save, with one note. The rows use the card's existing `toggleRow` and `selectRow` and English labels that the page translator renders, like every other row in the card.

The new rows do not go through `ctx.onPrefs`, because that callback lives in `app.ts` and only forwards font size, tab size and word wrap to `EditorHost.setOptions`. Instead `pickEditor` saves through the same `change()` and then dispatches `EDITOR_PREFS_EVENT` on the document; `EditorHost` listens for it and rereads the prefs, so the settings apply at once to open editors (bracket colours through a Compartment reconfigure, saving behaviour as host state) and `app.ts` was not touched. Rows only toggle checkboxes or a select value; measured in headless Chrome at 4x CPU throttling, opening Preferences, switching each of the four settings and closing gave no layout-shift entry.

### frontend/src/ui/commands.ts · Command.verbatim; frontend/src/ui/menu.ts · PopupMenu.refresh; frontend/src/ui/status.ts · the branch item

- refers-to: frontend/src/ui/commands.ts :: Command; frontend/src/ui/menu.ts :: PopupMenu.refresh; frontend/src/ui/status.ts :: StatusBar constructor (cv-st-branch); frontend/src/extensions/git/index.ts :: activate (keydown on cv-st-branch); frontend/src/extensions/git/refs.ts :: GitRefs.dyn
- kind: rationale
- logged: v0.23.0 · 2026-11-22

A menu row passed every label through `t()`, which is right for command names and wrong for names the person chose: the branch menu's Switch to Branch and Delete Branch rows are branch names, and a branch called `Fetch` or `Pull` would have shown in the interface language. A command with `verbatim: true` keeps its label as written; `GitRefs.dyn` sets it on every branch row. Nothing else sets it, so every other menu reads as before.

The status bar's branch item opened the branch menu on a click but was a plain span, so a keyboard could not reach it and a screen reader did not announce it. It now has `role="button"`, `tabindex="0"` and `aria-haspopup="menu"`, Enter and Space open the menu as a click does, and the pointer shows it can be pressed. The span stays a span so the status bar's spacing and type are unchanged.

### frontend/src/ui/tabs.ts · Tabs (context menu, tab-history)

- refers-to: frontend/src/ui/tabs.ts :: Tabs constructor, menu, menuCommands, menuPath; frontend/src/extensions/git/index.ts :: OPEN_HISTORY listener
- kind: rationale
- logged: v0.23.0 · 2026-11-22

The editor tabs had no context menu. They now have one standalone `PopupMenu` on a private `Commands`, built once, with a single entry, Open File History, shown only for a file tab (a doc whose id is its path; diff, review, graph and preview tabs have other ids) while a workspace is open; on other tabs the browser menu is suppressed and nothing opens. The entry sends `formsubstrate:open-history` ({path, session: null}) on `window`, so this shell module does not import the git extension. Escape closes it, as in the Files panel.

### frontend/src/ui/settings.ts · lspCard, paintLsp, loadLsp, lspWrite, addLspPreset, saveLsp, removeLsp, openLspForm, closeLspForm, lspFields
- refers-to: frontend/src/ui/settings.ts :: SettingsDialog.lspList, lspNone, lspPresets, lspForm, lspLabel, lspProgram, lspArgs, lspExts, lspLang, lspOptions, lspSave, lspCancel, lspNew, lspStatus, lspCard, lspFields, openLspForm, closeLspForm, paintLsp, loadLsp, lspWrite, addLspPreset, saveLsp, removeLsp, refreshRemote; frontend/src/styles/lsp.css :: .cv-prefs-lsp-row, .cv-prefs-lsp-head, .cv-prefs-lsp-name, .cv-prefs-lsp-sub, .cv-prefs-lsp-form, .cv-prefs-lsp-presets, .cv-lsp-custom-row, .cv-lsp-custom-trust
- kind: rationale
- logged: v0.24.0 · 2026-11-22

Preferences > Language Servers gains a Custom servers card in the Preferences recipe, read on every open with the other remote state. Rows are keyed by id and patched in place (label, Edit, Remove; extensions, language id and command; the install line under a server that was not found). One button per preset adds it at once and is disabled while its extensions are taken; Add custom server and Edit open one form below (Label, Program, Arguments separated by spaces, File extensions separated by spaces or commas with the dot added when missing, Language id, initializationOptions as JSON, parsed before sending). Remove asks with `confirmAction`. The engine's refusal shows in the status line as "The server was not saved: <detail>". Arguments split on whitespace, so an argument with a space cannot be entered from this form; the engine accepts it. Styles in `lsp.css` use tokens only.

Ran in headless Chrome (CPU 4x): add the rust-analyzer preset, edit its label to "Rust", remove it through the confirmation, add it again; cumulative layout shift outside input 0.0000 over the whole run (boot, Preferences, add, edit, remove, re-add, opening main.rs, trusting, hover, definition, completion), no console errors.

### frontend/src/ui/settings.ts · debugCard, loadDebug, saveDebug, paintDebug (Run and Debug card)
- refers-to: frontend/src/ui/settings.ts :: SettingsDialog.debugCard, paintDebug, loadDebug, saveDebug, dbgPath, dbgFound, dbgNode, dbgStatus; frontend/src/io/debug.ts :: debugSettings, saveDebugSettings, debugAdapters
- kind: rationale
- logged: v0.24.0 · 2026-11-22

A Run and Debug card in the Language Servers section, after Custom servers, in the same recipe: one field for the js-debug folder (or its `dapDebugServer.js`), Save, two value rows (the server file that was found, the `node` that was found with its version), a status line and the install note. An empty field means "look in the usual places". A saved path that holds no `dapDebugServer.js` is kept and the status says so, and the found row then shows what the known places gave, if anything. Checked in headless Chrome: a wrong path showed the status and Not found, the right one showed Saved and the server path; layout shift 0, no console errors.

### frontend/src/ui/tasks.ts · installTasks, TaskPicker

- refers-to: frontend/src/ui/tasks.ts :: TasksDeps, TaskPicker, installTasks (apply, poll, watch, start, stop, configure, listing, build, ask); frontend/src/io/tasks.ts; frontend/src/app.ts :: installTasks call, the Run menu; frontend/src/ui/workspace-store.ts :: upsertJob, finishJob; frontend/src/ui/editor/lsp.ts :: setExternal; frontend/src/ui/terminal-dock.ts :: reveal
- kind: rationale
- logged: v0.25.0 · 2026-11-22

Four commands replace the two `soon` placeholders in `app.ts`: `run-task` (Run Task..., the picker), `run-build-task` (Run Build Task, Shift+Mod+B, which moved here from `run-task`), `run-stop` (Stop Task, enabled only while a task runs) and `tasks-configure` (Configure Tasks). Run Build Task runs the one task marked as the default build task, or the only build task when there is exactly one, and otherwise opens the picker limited to build tasks. Stop Task stops the task when one runs and asks which when several do.

The picker is the command palette's recipe on purpose: a `Dialog` with a search field over `.cv-palette-box` and `.cv-palette-list`, whose height is fixed by the existing rule, rows from a pool that only grows (unused rows are hidden, never removed), so nothing moves when the tasks arrive after the dialog is already open. The list carries `data-no-i18n` because labels and command lines are the person's own text and the page translator would otherwise translate a task called `build`; the words around them (`running`, `build task`, `default build task`, `test task`) are translated here before they are joined. A task that failed the engine's check is listed greyed out with the engine's sentence. When the window's own record says the workspace is not trusted the engine is not asked at all and the picker says the workspace must be trusted. When the engine answers `file: .vscode/tasks.json` the line under the list says so.

A running task is a job in the workspace store (`task:<label>`, shown as `Task: <label>`), so the status bar's existing busy item shows it in its reserved width and the jobs list gives it a Stop; no status-bar markup was added. While any task runs the window polls `GET /api/tasks/state` every 0.7 s and stops polling when none does; one read at start and on a workspace change picks up tasks that were already running before a reload. Problems go into the Problems list through `lsp.setExternal('tasks', ...)` only when `seq` moved. When a task this window started ends, a notice says finished or failed with the exit code and the number of problems, with a Show Problems action; a stopped task says nothing. Before the first run or listing the window's trust is told to the engine with `syncTrust()`, the same call the language servers use.

Checked in headless Chrome, CPU slowed 4 times, against a live engine: untrusted picker text, Shift+Ctrl+B ran `npm run build`, the Problems list showed the TS2322 row with source `build` and clicking it opened `src/a.ts`, a long task showed in the busy item and Stop Task ended its process, Configure Tasks opened and (with no file) created the starter. Layout shift outside input: 0 in every phase; no console errors beyond the harness's own refused requests.

### frontend/src/ui/keys-page.ts · KeysPage; frontend/src/ui/commands.ts · adopt, remember, resetKey, add, overrides

- refers-to: frontend/src/ui/keys-page.ts :: KeysPage (sync, fill, beginCapture, endCapture, onKey, onPointer, take, write, resetEvery, ready); frontend/src/ui/commands.ts :: Commands.saved, add, adopt, remember, resetKey, resetKeys, overrides, setKeys; frontend/src/io/keybindings.ts :: adoptSavedKeys, commitKeys, keysLoaded, KEYS_EVENT; frontend/src/ui/settings.ts :: keysPage, the Keys section; frontend/src/app.ts :: keysReady, the KEYS_EVENT listener; frontend/src/ui/menu.ts :: PopupMenu.refresh
- kind: rationale
- logged: v0.25.0 · 2026-11-22

Preferences > Keys is now `KeysPage`, a file of its own so `settings.ts` changed in three places only (the import, the section's content and one line in `sync`). It lists every command, not only those that have a shortcut, so a command without one can be given one. Each row has Change, Remove and Reset; the three controls are always in the row and are disabled when they do not apply, and filtering hides rows instead of removing them, so a row never changes size. The line that carries the prompt and the refusals has a fixed two-line height for the same reason.

Change: the row shows `...` and a capture-phase `keydown` listener on the document takes the next key, stopping it before the dialog's own handler, so Escape cancels the capture and does not close Preferences. Modifier keys alone are waited through. A combination must hold Ctrl or Cmd or Alt, or be a function key: a bare letter would be swallowed by the window's key handler in every text field. A pointer press anywhere else cancels. If the combination belongs to another command a confirm names that command and asks before taking it; taking it removes it from the other command, which then shows as changed. The new combination replaces the command's first shortcut and keeps any further ones. Remove leaves the command with none, Reset puts the default back (taking it back from a command that had been given it), Reset All asks first and clears everything. After a change, focus goes to the row's Change button (or the search field after Reset All), because the button that was pressed may now be disabled and a disabled focused button would leave Escape with nowhere to go.

Storage: `commitKeys` saves `commands.overrides()`, the differences from the defaults, through `PUT /api/keybindings`, one request after another so a slow save cannot land after a newer one. `overrides()` also carries saved entries for commands that are not registered right now (an extension that is off), so saving does not forget them. `Commands.add` applies a saved entry to a command that is registered later, and drops a default key from a late command when a saved entry gave that key to someone else. `adopt` is the load: back to defaults, then the saved entries in file order through `setKeys`.

Load order: `adoptSavedKeys` is started right after the commands are registered and awaited in `startApp` just before the native menus are built and before the document `keydown` listener is added, so no key press is handled with stale bindings. It is not awaited earlier because the lines between create constants (`status`, `home`, `menus`) that callbacks would find uninitialised. The wait is 8 s at most. It was 1.5 s at first, and one run under a slowed CPU then lost the key presses that followed a click on Change; the likely cause, not proven, is that the abort timer ran before the answer was read, which left the page loading again while the keys arrived. Two changes followed: the longer wait, and the page no longer awaits anything before it starts a capture once a load has succeeded. The failure was seen once: five repeats of the sequence before the two changes passed, and so did both full runs after them. If the engine is not there the window starts with the defaults and tries again every 3 s; until a load has succeeded the page refuses changes ("Shortcuts cannot be changed while the engine is offline."), because saving then would overwrite the file with this session's changes only.

Following a change at once: `commitKeys` and a late load dispatch `formsubstrate:keys-changed`; `app.ts` answers with `syncChrome()` (button tooltips) and a rebuild of the native menu, whose accelerators are set at build time. The in-window menus needed one line: `PopupMenu.setItems` returns early when the item list is unchanged, so the shortcut text was the one from the first build; `refresh()`, which runs on every open, now sets it. The palette and the title-bar search read the shortcut when they render.

What cannot be changed here, and the page's note says so: CodeMirror's own keymap (folding, the keys inside the find panel, indenting, extra cursors). Those are not commands. Nothing checks a new shortcut against them; the window's handler runs only when CodeMirror left the event alone, so a clash there means the editor's binding wins while the editor has focus.

Checked in headless Chrome, CPU slowed 4 times: Toggle Side Bar rebound to Ctrl+Alt+Y, the View menu and (for Preferences) the title-bar tooltip showed the new text without a reload, after a reload the new key worked and Ctrl+B did nothing, a bare key was refused, Escape cancelled with Preferences still open, the conflict dialog named Toggle Terminal, Remove wrote `[]`, Reset and Reset All restored the defaults and emptied the file. Layout shift outside input: 0.

### frontend/src/ui/new-session.ts · agent picker; frontend/src/ui/settings.ts · agentsCard, formnetCard

- refers-to: frontend/src/ui/new-session.ts :: AGENT_NOTES, AGENT_MODE_NOTES, NewSessionDialog.agentRows, agentValue, paintAgents, sync, send; frontend/src/ui/settings.ts :: agentsCard, paintAgents, loadAgents, saveAgentPath, formnetCard, paintFormnet, loadFormnet, saveFormnet
- kind: rationale
- logged: v0.25.0 · 2026-11-22

New Session has an Agent field: four fixed radio rows (Claude Code, Codex, Cursor, Antigravity), each one line high with the found path and version, or "Not found. Install it with:" and the install line; a program that is not found is disabled and cannot be picked. The rows and the two note lines exist from construction with reserved heights, so the list arriving from `GET /api/agents` only changes text (the dialog stayed 620 px high through every state). Until the list is known only Claude Code can be picked, as before. The note under the rows says what the picked program gets (MCP servers, gate cards). The permission select hides the modes the program has no documented equivalent for and moves to the first one it has; the note under it says what the mode means for that program. Program names and paths are not translated (`data-no-i18n`).

Preferences, Agents starts with "Agent programs": per program a head, a "Found at" line (one line, ellipsis, full text in the title) and a "Program path" field that is saved on change through the window-key route; the engine's refusal is shown in the status line under the rows. Preferences, Terminal has a FormNET group: the switch, the certificate path field, the proxy line (address and whether it answers), the certificate line (the file found, or where it was looked for) and a three-line status that says which of the five states applies. The Claude Code group, the key and the MCP clients below are unchanged.

Headless Chrome, CPU slowed 4x, live engine with stand-ins: layout shift outside input 0 on load, opening New Session and the list arriving, switching mode, picking each program, starting a Codex session from the window (its row read "Codex interactive"), with one program missing, opening Preferences, the Agents and Terminal pages, saving and clearing a path, flipping the switch and a refused certificate path. No script errors; the only console lines were the browser's own "Failed to load resource" for the three 400 answers that were asked for on purpose.

### frontend/src/ui/ide-link.ts · installIdeLink, ProposalTab
- refers-to: frontend/src/ui/ide-link.ts :: installIdeLink, ProposalTab, liveView, IdeLinkDeps; frontend/src/ui/review/views.ts :: Views, ViewDoc; frontend/src/styles/review.css :: .cv-diff, .cv-diff-pane.is-measuring; frontend/src/app.ts :: boot
- kind: rationale
- logged: v0.25.0 · 2026-11-22
The window half of the Claude Code IDE connection. It posts the open editor tabs, the active file, dirty flags and the main selection to `POST /api/ide/state`, debounced 200 ms and only when the JSON differs from the last post; triggers are the store's workspace, docs and active events and the document's `selectionchange` while focus is in the editor. The selection is read with `EditorView.findFromDOM` on the workbench editor, so `editor.ts` needed no hook; positions are 0-based lines and UTF-16 columns, as VS Code sends them. Only file tabs are reported (`id === path` and not a view).

It listens on `GET /api/ide/events`: `open-file` opens the path through the same function the file tree uses, selects `startText` to `endText` and answers with the line count; `save` saves through the editor host; `diff` opens a `ProposalTab` and `diff-close` withdraws one. The existing `DiffTab` loads both sides from git, so a proposal (text that exists nowhere on disk) gets its own small `ViewDoc` that reuses the diff view's classes and the unified merge view, read-only, with Accept and Reject in the bar. Saving the tab (Mod+S) accepts, closing the tab rejects, as in VS Code. The pane starts with `is-measuring` and shows after CodeMirror's first measure, the same way `DiffTab.settle` does; without it headless Chrome at 4x throttling recorded a layout shift of 0.00008 when the tab opened, with it none.

`app.ts` loads this file with one dynamic import after the editor exists, so it adds nothing to the boot bundle. The command `ide-mention` sends the selection's lines as an `at_mentioned` notification.

### frontend/src/ui/settings.ts · ideToggle, paintIde, loadIde, saveIde (Claude Code in the editor); frontend/src/io/agents.ts · ideLink

- refers-to: frontend/src/ui/settings.ts :: SettingsDialog (ideToggle, ideStatus, paintIde, loadIde, saveIde); frontend/src/io/agents.ts :: ideLink, IdeLinkStatus
- kind: rationale
- logged: v0.25.0 · 2026-11-22

Preferences > Agents gains a "Claude Code in the editor" group with one switch, "Connect Claude Code to this window", read from `GET /api/ide/settings` and written with the window key through `PUT /api/ide/settings`. The status line under it has reserved height (the FormNET status class) and says one of: off; on and starting when a folder is open; on and waiting; on and connected. The note says plainly that the connection follows what Claude Code documents for its VS Code extension and has not been tried with every version of Claude Code.

### frontend/src/ui/notices.ts · noticesBlock; frontend/src/ui/settings.ts · Updates
- refers-to: frontend/src/ui/notices.ts :: noticesText, noticesBlock; frontend/src/ui/settings.ts :: content.Updates; frontend/src/styles/dialogs.css :: .cv-prefs-notices, .cv-prefs-notices-text; frontend/src/ui/i18n/more/*.ts
- kind: rationale
- logged: v0.25.4 · 2026-11-29

Preferences, Updates has a "Third-party notices" group under Version: an Open button and a note that THIRD-PARTY-NOTICES.txt beside the app holds the same text. The file is about a megabyte, so it is fetched from `GET /api/notices` only when Open is pressed, once, into a `pre` that was hidden until then (no layout change on opening Preferences). Loading and failure reuse the existing "Loading" and "Engine offline" strings; the two new strings have entries in all 27 tables without a parent.

### frontend/src/ui/menu.ts · PopupMenu.openUnder, openBeside, MenuBar.open (bar menus stay under the bar)

- refers-to: frontend/src/ui/menu.ts :: MENU_SHARE, MENU_PAD, menuCap, PopupMenu.floor, PopupMenu.openUnder, PopupMenu.openBeside, MenuBar.open
- kind: removed-code
- logged: v0.26.0 · 2026-11-30

FORM-MENU-OVERLAP-FIX (guide 1.2.0, section 3), ported from FormVis 2.8.3. The bar opened its menus with `openAt`, the right-click routine: when a menu did not fit below the button it was flipped above the point and clamped to 4 px from the window top, so a long File or View menu covered the menu bar. The stylesheet cap `calc(100vh - 8px)` is taller than the room under the bar, so it did not stop that. Submenus were clamped to the window top the same way.

`MenuBar.open` now calls `openUnder`: the top is the button's bottom plus 4 px and nothing moves it up; the inline `max-height` is `menuCap(top)`, the smaller of 75% of the window and the room down to 4 px above the bottom, set while the card is `visibility: hidden` and before it is measured, so it never paints at another size; the rest scrolls. `floor` keeps that top, and `openBeside` reads it from `root()`, caps a submenu with the same `menuCap(floor)` and never places it above the floor. The window `resize` listener in `MenuBar` already closes the open menu, so the cap follows the window height. Removed:

```ts
    b.menu.openAt(r.left, r.bottom + 4);
```

```ts
    this.panel.scrollTop = 0;
    const w = this.panel.offsetWidth, h = this.panel.offsetHeight, pad = 4;
    const right = row.right - 2, left = row.left - w + 2;
    const x = right + w <= window.innerWidth - pad ? right : Math.max(pad, left);
    const y = Math.max(pad, Math.min(row.top - pad, window.innerHeight - h - pad));
```

### frontend/src/ui/menu.ts · PopupMenu.list, showMore; frontend/src/styles/shell.css · .cv-menu-list, .cv-menu-more (the more-below hint)

- refers-to: frontend/src/ui/menu.ts :: PopupMenu constructor, list, setItems, items, showSub, openAt, openUnder, openBeside, showMore; frontend/src/styles/shell.css :: @property --menu-more, .cv-menu:not([hidden]), .cv-menu-list, .cv-menu-more, .has-more, .no-fade
- kind: removed-code
- logged: v0.26.0 · 2026-11-30

FORM-MENU-OVERLAP-FIX rule 8 and section 3a, from FormVis 2.8.4. A menu cut off by the cap showed nothing to say rows remain below. The card no longer scrolls: it holds `.cv-menu-list`, which scrolls and carries the rows, and `.cv-menu-more`, the pill. The fade is a `mask-image` on the list, so the rows fade into the card's own glass; a gradient over the rows would show as a band on the glass, and a mask on the card would fade its border and shadow too. `max-height` stays on the card. `--menu-more` is a registered `@property` so the mask can animate: out in 160 ms at the last row (the base rule), back in over 490 ms (the `has-more` rule, because the transition of the state being entered runs). `showMore(true)` runs just before `visibility` is cleared in every open, with `no-fade` set and a style read before it is taken off, so a long menu paints its first frame with the hint already shown and a menu that fits shows nothing. The list's `scroll` updates it, and `setItems` updates it when rows change while the menu is open (the branch menu's rows arrive after it opens). `scroll-padding-block-end` keeps a focused row out of the fade. The pill uses the glass tokens the card already uses, `--glass-bg` and `--glass-border`. Every reader of the rows or of the scroll position was in this file (`items`, `subTop`, the scroll listener); nothing outside it reads the card's children. Removed:

```ts
    this.panel = el<HTMLElement>('<div class="cv-menu" role="menu" hidden></div>');
    this.panel.addEventListener('scroll', () => { if (this.panel.scrollTop !== this.subTop) this.closeSub(); }, { passive: true });
```

The other removed lines read `this.panel` where they now read `this.list`: `this.panel.replaceChildren()`, three `this.panel.appendChild(...)` in `setItems`, `Array.from(this.panel.children)` in `items`, `this.subTop = this.panel.scrollTop` in `showSub`, and `this.panel.scrollTop = 0` in `openAt`, `openUnder` and `openBeside`.

### frontend/src/ui/menu.ts · barFloor, PopupMenu.openAt (right-click and other menus opened at a point)

- refers-to: frontend/src/ui/menu.ts :: barFloor, PopupMenu.openAt; callers: frontend/src/ui/studio/context-menu.ts :: CtxMenu.show; frontend/src/ui/tabs.ts :: Tabs; frontend/src/ui/terminal-dock.ts :: TerminalDock; frontend/src/ui/editor/code-actions.ts :: ChoiceMenu.open, contextHandler; frontend/src/ui/editor/breakpoints.ts :: showMenu; frontend/src/extensions/files/index.ts; frontend/src/extensions/git/history.ts; frontend/src/extensions/git/refs.ts :: GitRefs.openMenu, the push-tag menu
- kind: removed-code
- logged: v0.26.0 · 2026-11-30

FORM-MENU-OVERLAP-FIX rule 5 and section 3b, from FormVis 2.8.4. `openAt` still clamped a menu to 4 px from the window top, with only the stylesheet's `calc(100vh - 8px)` as a cap, so a long right-click menu could sit over the menu bar and the title. It keeps its pointer-corner placement (below and right of the point, flipped above or left when there is no room) and changes in three ways: its floor is `barFloor()`, the `.cv-menubar` bottom plus 4 px, or 4 px when the bar has no height (hidden under `.has-native-menus` for the macOS system menu); the inline `max-height` is `menuCap(floor)`, set while hidden and before measuring; and the top is never above the floor. The floor also turns on the hint (`showMore(true)` before the menu shows) and reaches its submenus through `root()`. The studio canvas's `CtxMenu` (`ui/studio/context-menu.ts`), which the guide lists as a separate context menu, opens through this same `PopupMenu.openAt`, as do every other point-anchored menu listed above, so all of them take the change with no edit of their own. Removed:

```ts
    const top = Math.max(4, Math.min(fitsBelow ? y : y - h, window.innerHeight - h - 4));
```

### frontend/src/io/agents.ts · AGENT_PROGRAMS, AGENT_MODES, INTERACTIVE_ONLY; frontend/src/ui/new-session.ts · sync; frontend/src/ui/terminal-dock.ts · patchTabs; frontend/src/app.ts · terminal-new-* commands

- refers-to: frontend/src/io/agents.ts :: AgentProgram, AGENT_PROGRAMS, AGENT_MODES, INTERACTIVE_ONLY; frontend/src/io/terminals.ts :: TerminalKind; frontend/src/ui/new-session.ts :: AGENT_NOTES, AGENT_MODE_NOTES, sync; frontend/src/ui/terminal-dock.ts :: patchTabs; frontend/src/styles/terminal.css :: .ft-dock-tab; frontend/src/app.ts :: terminal-new-codex, terminal-new-cursor, terminal-new-antigravity, terminal-new-grok
- kind: rationale
- logged: v0.27.0 · 2026-12-11

Grok is the fifth program. New Session and Preferences, Agents read `AGENT_PROGRAMS`, so each gains a Grok row with no other change. Grok has no headless sessions (the engine's `CAPS`), so `INTERACTIVE_ONLY` disables the Headless option of the Mode select while Grok is picked and sets Mode back to Interactive; the permission-mode row is already off for interactive sessions, so nothing else moves. The Terminal menu gains a plain tab for each of the four other programs (New Codex, Cursor, Antigravity and Grok Terminal), each a `TerminalKind` of its own; a tab of any agent kind takes the agent icon in the accent colour that the Claude Code tab had (`.ft-dock-tab:not(.is-shell)`), so no new style rule per program is needed. The new strings live in the `extra/` tables, the third part the loader and the parity check already read.

### frontend/src/ui/terminal-dock.ts · newItems, firstKind, install, ready, afterInstall, noteExit; frontend/src/io/agents.ts · install, found, list (fresh)

- refers-to: frontend/src/ui/terminal-dock.ts :: OTHER_AGENTS, agentItem, newItems, firstKind, create, install, ready, afterInstall, noteExit; frontend/src/io/agents.ts :: agents.install, agents.found, agents.list; frontend/src/app.ts :: agent-install-claude, agent-install-codex, agent-install-cursor, agent-install-antigravity, agent-install-grok
- kind: rationale
- logged: v0.27.0 · 2026-12-11

Substrate keeps its own terminal dock (the family exception above), so the shared dock 2.3.x changes are made here by hand. Claude Code first: a dock that opens with no tab starts Claude Code when the finder found it, and the shell otherwise (`firstKind`, which asks the engine once if the list is not cached yet). The + menu is built each time it opens (`newItems`): Claude Code, then the shell, then Codex, Cursor, Antigravity and Grok, and a program that was not found appears as Install <Program> in its place. The same five Install commands are in the Agents menu and the palette. `install` opens the tab the engine made (`POST /api/agents/install`) and remembers its id; when that tab ends, `afterInstall` asks the engine to look again (`fresh`) and opens the program in a new tab, or says in a toast that it was not found and what to do. A Grok tab that ends with an error shows once per window how Grok signs in (a SuperGrok or X Premium+ plan, or an xAI API key), since that is the usual reason. `create` and `install` share `ready`, which is the old opening code moved, so nothing else about opening changed.

### frontend/src/ui/desktop-entry.ts; frontend/src/ui/settings.ts · menuEntry, paintMenuEntry; frontend/src/app.ts · startApp

- refers-to: frontend/src/ui/desktop-entry.ts :: desktopEntryStatus, setDesktopEntry, announceDesktopEntry; frontend/src/ui/settings.ts :: menuEntry, paintMenuEntry, open, sync; frontend/src/app.ts :: startApp
- kind: rationale
- logged: v0.27.0 · 2026-12-11

After the window is shown, `announceDesktopEntry` asks the shell for `desktop_entry_status` once; only when the outcome is `added` (the first start of an AppImage) does it show one notice through the app's own toast, with a Remove action that calls `desktop_entry_set(false)`. No other outcome says anything, and outside the desktop app nothing is asked. Preferences, Interface, Window gains the switch Add to the applications menu (AppImage); it stays hidden, and takes no space, unless the status says the app runs from an AppImage, and the Window group is shown for it even on systems where its other two rows are hidden. The switch label goes through `t()` and is set again on a language change, because `toggleRow` shows its label as given.

### frontend/src/ui/themes.ts · THEMES, DEFAULT_THEME, accentInk, applyTheme, themeSwatchesHtml; frontend/index.html (theme boot); frontend/src/styles/tokens.css · --text-on-accent, :root[data-oled]; frontend/src/ui/prefs.ts · themeDark default

- refers-to: frontend/src/ui/themes.ts :: ThemeProfile.hidden, THEMES, DEFAULT_THEME, accentInk, applyTheme, themeSwatchesHtml; frontend/index.html :: DEFAULT_THEME, KEPT, KEPT_THEME, AUTO_DARK, LIGHT, OLED, PROFILES, --accent-contrast; frontend/src/styles/tokens.css :: --text-on-accent, :root[data-oled]; frontend/src/ui/settings.ts :: pair; frontend/src/ui/prefs.ts :: DEFAULT_PREFS.themeDark; src-tauri/src/reveal.rs :: BACKGROUND
- kind: rationale
- logged: v0.27.0 · 2026-12-11

The family's theme set, fitted to Substrate. Substrate offered 30 themes: 16 of them are in the family set and 14 are its own (Substrata, 90s, Duck, the four Pro themes, Classic, Solarized Dark, Adwaita Light and Dark, Breeze Dark, Soft Light and Dark). All 14 own themes stay; the family set fills the picker to exactly 26: FORM-DARK, Studio Dark, NodeMode Dark, Light, GitHub Dark, Midnight Blue, Sand, AMOLED Black, and the four new light themes Paper, Mist, Sage and Blossom. Thirteen of the 26 are light. The family's dark themes that no longer fit (Forest, Ember, Violet Haze, Slate, Mono Ink, Deep Ocean, Rose Noir, Terminal Green, High Contrast) keep their entries with `hidden`, so a person who has one saved keeps it applied and sees its swatch, and nobody else is offered it; the same holds for the Dark theme select of Follow system appearance. Graphite, Dusk, Fjord, Aurora and Cocoa from the family set are not added.

Defaults for new users: FORM-DARK (true black) and Substrate's hue `#a077e0`, which was already its accent. Saved choices are read exactly as before and the storage generation (`appearance` 4) is unchanged, so nothing resets. A person who has used Substrate before and never picked a theme was on Studio Dark by default; the boot script pins that once (`nodemode.formsubstrate.theme-kept`, only when the older first-run marker exists), so their window does not change. Anything that chose a default dark theme now chooses FORM-DARK: Follow system appearance's dark theme default and the boot script's `AUTO_DARK`. The shell's window background and the page's first-paint background are black to match.

Text on the accent: `accentInk` (the family's contrast rule) picks black or white for the accent and `applyTheme` and the boot script set it as `--accent-contrast` (`--accent-ink` was already Substrate's accent-tinted text colour). `--text-on-accent`, which every filled-accent element with text uses (primary buttons, the selected Preferences tab), now reads it; with `#a077e0` that is black. AMOLED Black takes the family's values, and under `data-oled` (FORM-DARK and AMOLED Black) the raised surfaces, fields and group heads are the background, `#000000`, as the panels already were.

### frontend/src/ui/home.ts · Home (side panel header); frontend/src/styles/home.css · .cv-home-brand, .cv-home-brand-text

- refers-to: frontend/src/ui/home.ts :: Home.el; frontend/src/styles/home.css :: .cv-home-brand, .cv-home-brand-text, .cv-home-brand-text span; frontend/src/app.ts :: AboutDialog
- kind: rationale
- logged: v0.27.0 · 2026-12-11

Home's side panel header is the family's (FormDeck's `fd-home-brand`): the app's own mark (`brandMark`, 26 px), the name Substrate and "by nodemode.ai". The by-line sits under the name rather than beside it: beside it, it was cut to "by nodemod..." in the 232 px panel at 100%. It is marked `translate="no"` and `data-no-i18n`, so the page translator leaves it alone. The old tagline "Form family code editor" is gone, and with it its entry in every language table. About already shows the version, read from the engine's `__version__` through `/api/system/status`; it is unchanged.

### frontend/src/ui/panels/controls.ts · labelText; frontend/src/ui/settings.ts · valueRow, optionLabel

- refers-to: frontend/src/ui/panels/controls.ts :: labelText, sliderRow, selectRow, checkRow, toggleRow, colorRow, numberRow; frontend/src/ui/settings.ts :: valueRow, optionLabel, SettingsDialog constructor (scale, scaleCustom, menuEntry, netProxy, netFound, slotFound, agentsCard)
- kind: removed-code
- logged: v0.27.1 · 2026-12-11

The row helpers wrote their label with `setText(q(root, 'span'), label)`, so a label in Preferences was English in every language unless the caller wrapped it in t(), and the three that did (Interface size, Custom size (%), Add to the applications menu (AppImage)) each needed their own onLanguage repaint. Each helper now calls labelText, which sets `t(label)` and repaints on a language change, the way grp, nt and fieldRow already did; sliderRow also repaints its two aria-labels. valueRow does the same when it has a label. Callers pass English. Removed from the constructor: `t()` around those three labels and around Proxy, Certificate and Found at, and the repaints `setText(q(this.scale.el, 'span'), t('Interface size'));`, `setText(q(this.scaleCustom.el, 'span'), t('Custom size (%)'));` and `onLanguage(() => setText(q(this.menuEntry.el, 'span'), t('Add to the applications menu (AppImage)')));`, which would otherwise have translated a translated label.

Select choices are still built in English by selectRow, so the theme names, language names and model ids are never keys. optionLabel translates one choice by value and repaints it; it is called for the interface text sizes, the auto save delays, the headless permission modes and "Choose when starting". It takes one choice at a time because the check follows a parameter to its call sites but not through a loop over a parameter.

### frontend/src/ui/caption-buttons.ts; native-menu.ts · markNativeMenus; app.ts · desktop-titlebar; index.html (boot script)

- refers-to: frontend/src/ui/caption-buttons.ts (whole file); frontend/src/ui/native-menu.ts :: wantsNativeMenus, markNativeMenus, NativeMenus.build; frontend/src/app.ts :: useDesktopTitleBar, commands (desktop-titlebar); frontend/src/ui/settings.ts :: titleBar; frontend/index.html (boot script); frontend/src/styles/shell.css :: .cv-resize-edge
- kind: rationale
- logged: v0.29.0 · 2026-12-15

Contract C4. The custom title bar used to be opt-in and was switched on after load with `setDecorations`, which flashed the system frame; the window is now built frameless in Rust and the page only reads `window.__FORMSUBSTRATE_TITLEBAR`. The boot script adds `has-caption-buttons` (Linux and Windows, own titlebar) or `has-native-menus` (macOS) before the first paint, so neither the padding nor the menu row changes after the window shows. On macOS `CaptionButtons` puts no box and no edges in the page at all. Custom Title Bar and Menus in Window are gone; their stored `formsubstrate.customTitleBar` and `formsubstrate.menusInWindow` values are left in local storage and never read. Use the Desktop's Titlebar is Linux only and calls `titlebar_set`, which saves the choice for the next window and sets the frame now; the caption buttons follow through `sync`. The resize edges take their layer from `--z-frame` and are hidden while maximised.

### frontend/src/io/android.ts; ui/android-dock.ts; styles/android.css; app.ts · DESKTOP_ONLY, takeIncoming; terminal-dock.ts · newItems, toggle

- refers-to: frontend/src/io/android.ts (whole file); frontend/src/ui/android-dock.ts (whole file); frontend/src/styles/android.css (whole file); frontend/src/io/window-token.ts :: fetchToken; frontend/src/app.ts :: DESKTOP_ONLY, commands.blocked, takeIncoming; frontend/src/ui/terminal-dock.ts :: newItems, toggle
- kind: rationale
- logged: v0.29.0 · 2026-12-15

Contract C5 in the window. The form factor comes from `window.__FORM_PLATFORM__`, which the shell injects at document start and repaints on a `form-platform` event; the boot script and `applyPlatform` set `data-os` and `data-form`, and `android.css` keys every change on them, so a desktop build is untouched. On a phone the side and right panels lie over the editor instead of taking columns (the workbench writes `--wb-side-w` inline, so the grid columns are overridden instead). The window key comes from `window.__FORMSUBSTRATE_WINDOW_KEY` first. Commands that need a desktop (terminals, agent programs and sessions, git, the debugger, language servers, tasks, graph runs, formslot, Clone repo, New Form app) are greyed through `commands.blocked` with Not available on Android, and the engine refuses the same routes. On Android the dock opens the Agents pane instead of a shell: the Termux bridge's answer is shown with keyed rows (`patchList`), the two setup steps and Termux's notes go through `t()` by their English text, and Providers and Use Ollama for API Agents are the same commands the desktop dock offers. Files handed over by other apps open in their folder (`Projects/Inbox`) when the workspace does not contain them.

### frontend/src/extensions/console/pane.ts · Providers page; page.ts; app.ts · openProviders, useOllama; terminal-dock.ts · OpenCode, Ollama

- refers-to: frontend/src/extensions/console/pane.ts :: loadProvider, fillProvider, saveProvider, testProvider, removeProvider; frontend/src/extensions/console/page.ts; frontend/src/io/cogentics.ts :: ProviderInfo, ProviderRow; frontend/src/io/agents.ts :: DockProgram, DOCK_PROGRAMS; frontend/src/ui/terminal-dock.ts :: OTHER_AGENTS, ollamaItems
- kind: rationale
- logged: v0.29.0 · 2026-12-15

The Providers page keeps its form and gains the list: the select's options are kept in place by id (added before the last option, renamed, removed), the last option is Custom OpenAI compatible, which shows the Name row and adds a row on Apply. The address is read-only for presets that are not local. Test connection saves first, then fills the model field's datalist with the answer. `page.ts` carries a wanted page across the lazy import of the pane, so Providers... can open the Console on that page. The dock's plus menu adds OpenCode, Ollama (a tab when the program is found, Use Ollama for API Agents when only a server answers, Install otherwise) and Providers...; the five session programs stay as they were, and AGENT_PROGRAMS names Grok as Grok Build.

### frontend/src/ui/side-panel.ts · sideSeam, mountSidePanel; themes.ts · OFFERED_THEMES; settings.ts · pressOpeners; titlebar-tools.ts
- refers-to: frontend/src/ui/side-panel.ts; frontend/src/ui/home.ts :: Home; frontend/src/styles/home.css; frontend/src/ui/themes.ts :: FAMILY_THEMES, OWN_THEMES, OFFERED_THEMES; frontend/index.html :: PROFILES; frontend/src/ui/settings.ts :: Settings; frontend/src/styles/dialogs.css; frontend/src/ui/i18n/extra
- kind: feat
- logged: v0.30.0 · 2026-12-21

Home's side panel had a fixed 232 px. It now has the family's edge: drag from 180 to 420, under 120 it hides, a tab brings it back, a double-click or Enter resets it, the arrow keys move it, and both width and state are kept. The theme picker offers the family's 26 first and in the family's order, five of them new and nine that were held back before, then Substrate's 14 own looks under More looks; `hidden` left the theme table with that. The gear is the last title bar button, every opener carries `data-prefs-open` so `aria-expanded` follows the window, Mod+comma closes Preferences too, the tabs take the arrow keys, and under 900 px they are icons. The agent dock has no tour, so nothing was added for one.

### frontend/src/ui/menu.ts · PopupMenu.setItems, separators
- refers-to: frontend/src/ui/menu.ts :: PopupMenu.setItems
- kind: fix
- logged: v0.30.0 · 2026-12-21

A command that is not registered yet leaves its row out, so the View menu drew two lines on top of each other where the Markdown preview rows were missing. A separator is now left out when the menu is empty so far or ends in one.

### frontend/src/ui/browser-menu.ts; frontend/src/main.ts; preview/media-tab.ts · MediaTab.build; public/splash.html
- refers-to: frontend/src/ui/browser-menu.ts (whole file); frontend/src/main.ts :: hideBrowserMenu; frontend/src/ui/preview/media-tab.ts :: MediaTab.build; frontend/public/splash.html :: contextmenu listener
- kind: fix
- logged: v0.30.1 · 2026-12-23

The window is a web page, so a right-click opened the browser's menu (Back, Refresh, Save as, Print) wherever no menu of ours answered. `browser-menu.ts` is the family's shared file, the same in every app. It listens on `document` in the bubble phase, so Substrate's own menus run first. The browser's menu stays only where text is typed: `closest("input")` alone would also keep it on sliders, checkboxes and colour swatches, so those input types are left out by name. The terminal is kept because xterm moves its text box under the pointer, so the menu there is Cut, Copy, Paste. Android is skipped: a long press selects text there and no browser menu exists. A frame is a page of its own, so the PDF preview's frame gets the same listener on every load; the web view's own PDF viewer inside that frame cannot be reached from the window and keeps its menu. The splash has no module of ours and carries one line of its own.

### frontend/src/ui/typing.ts; menu.ts; dropdown.ts; number-fields.ts; dialogs.ts; editor/code-actions.ts · Android's keyboard
- refers-to: frontend/src/ui/typing.ts (whole file); frontend/src/ui/menu.ts; frontend/src/ui/dropdown.ts; frontend/src/ui/number-fields.ts; frontend/src/ui/dialogs.ts; frontend/src/ui/editor/code-actions.ts; frontend/src/main.ts :: followKeyboard
- kind: fix
- logged: v0.31.0 · 2026-12-25

On Android the on-screen keyboard makes the window shorter, and everything that closed on resize closed under the finger. On Android a change of height alone now places menus, lists and the number slider again; a change of width still closes them. `followKeyboard` scrolls the focused field into view, or in the code editor the line with the caret, and does it twice, a frame apart, because the find panel takes its height one frame late. A dialog that was moved goes to the middle while a field in it is typed in and then back to its place. On a computer nothing changes.

### frontend/src/ui/finger-seams.ts; graph/graph-view.ts; studio/canvas.ts; panels/controls.ts · reach of a finger
- refers-to: frontend/src/ui/finger-seams.ts (whole file); frontend/src/ui/typing.ts :: reach, slop; frontend/src/ui/graph/graph-view.ts; frontend/src/ui/studio/canvas.ts; frontend/src/ui/panels/controls.ts
- kind: decision
- logged: v0.31.0 · 2026-12-25

A finger reaches 22 px, by `pointerType` and not by the form factor, because a tablet can have a mouse; the mouse keeps its reach. The nearest handle wins. A drag that starts beside a panel seam moves the seam, while a tap or a scroll there still goes to what is under it. Sliding a number from its label needs 10 px with a finger, so scrolling the page from a label no longer changes the number.

### frontend/src/app.ts · files handed over by Android
- refers-to: frontend/src/app.ts :: takeIncoming
- kind: fix
- logged: v0.31.0 · 2026-12-25

A file opened from another app was asked for by its absolute path, which the engine answers with 403. It now opens relative to the workspace, and Home gives way. On a phone the side panel closes when a file opens, because it covered the editor.

Left open: on a phone an open side or right panel covers the code editor by design. The status bar's position text sits about 5 px above its neighbours on every system, because `styles/studio.css` has a `.cv-st-hint` of its own with a bottom margin. Graph and Studio have no pinch zoom.
