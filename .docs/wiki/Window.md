# Window

The window is the TypeScript and Vite program in `frontend/`. It is a workbench: the editor (CodeMirror 6) in the middle, sections on the left (Files, Search, Source Control, Run and Debug, Sessions, Recipes, Triggers, Extensions, Tools, formslot), panels on the right (Slots, Runs, Approvals, Node, Automation, Cogentics, Insight, Collections, Activity), the terminal dock at the bottom, and Home, Studio and the review pane as full views. It owns no workspace state of its own beyond what it shows; it asks the engine and patches what changed.

## Layout

| Path | What lives there |
| --- | --- |
| `frontend/src/main.ts` | applies the Android platform, macOS native menus and the interface size, then `startApp` |
| `frontend/src/app.ts` | the command list, the menus (File, Edit, Selection, View, Go, Run, Terminal, Agents, Git, Window, Help) and the workbench start |
| `frontend/src/ui/workbench.ts`, `frontend/src/ui/panels/` | the layout, sashes and panel areas |
| `frontend/src/ui/editor/` | the editor: languages, LSP bridge, code actions, folding, cursors, breakpoints, merge conflicts, wrap |
| `frontend/src/ui/command-palette.ts`, `frontend/src/ui/palette/` | the command palette, Go to File, symbols |
| `frontend/src/ui/review/` | the review pane: diffs, hunks, provenance badges |
| `frontend/src/ui/studio/`, `frontend/src/ui/graph/` | the Studio canvas and the file graph |
| `frontend/src/ui/preview/` | Markdown, image, media and HTML previews |
| `frontend/src/ui/terminal-dock.ts`, `frontend/src/ui/android-dock.ts` | the terminal dock, and the Android dock |
| `frontend/src/ui/gate-cards.ts` | the formslot gate cards |
| `frontend/src/ui/settings.ts`, `frontend/src/ui/keys-page.ts` | Preferences and the Keys page |
| `frontend/src/ui/i18n/`, `frontend/scripts/i18n-check.mjs` | the language tables and their check |
| `frontend/src/extensions/` | built-in extensions (sessions, git, lsp, debug, search, files, studio, runs, recipes, triggers, cogentics, console, plugins, tools, collections, activity, approvals, welcome and more), registered in `frontend/src/extensions/registry.ts` |
| `frontend/src/engine/` | the window's command and state core |
| `frontend/src/io/` | one client module per engine area, and `frontend/src/io/window-token.ts` |
| `frontend/src/ui/caption-buttons.ts`, `frontend/src/ui/native-menu.ts` | the own title bar on Windows and Linux; the macOS menu bar |
| `frontend/vite.config.ts` | dev server on 5650, proxying to the engine on 5655 (`FORMSUBSTRATE_BACKEND_PORT`) |
| `frontend/HASHOUT_LOG.md` | the window's log; `frontend/src/ui/HASHOUT_LOG.md`, `frontend/src/io/HASHOUT_LOG.md`, `frontend/src/extensions/HASHOUT_LOG.md` and many folder logs sit beside their code |

## How it works

`startApp` builds the command list once; menus, the palette, the Keys page and shortcuts all read it, and changed shortcuts are saved by the engine in `keybindings.json`. Extensions register their sections, panels and commands through `frontend/src/extensions/registry.ts`. The window gets its token from the desktop shell (through a Tauri command) or, in a browser development build, from the engine.

Interface languages: English plus translated tables in `frontend/src/ui/i18n/` (29 languages in all, per the CHANGELOG). `./formsubstrate i18n` fails when a table misses a key; CI runs it.

## The contract

1. Render once and patch in place; no flash or re-render of whole panels.
2. Colours and z-index from tokens; icons are inline `currentColor` SVG from `frontend/src/ui/icons.ts`.
3. A new feature is a command in the one list, so the menus, the palette and the Keys page get it.
4. Owner-only actions send the window token; never ask an agent to perform them.
5. A new visible string gets a key and a row in every language table at once.
6. On Android, features that need a desktop are not offered; check `onAndroid()` from `frontend/src/io/android.ts`.

## Gotchas

- Help (F1) is in the menus but not available yet.
- The editor's own keys (folding, find panel, indenting, extra cursors) cannot be changed on the Keys page.
- Shortcuts cannot be changed while the engine is offline.

## Related

[[Architecture]] · [[Engine]] · [[Desktop-Shell]] · [[User-Manual]]
