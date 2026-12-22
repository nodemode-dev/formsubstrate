# Settings and shortcuts

Part of the [[User-Manual]].

## Preferences

File, Preferences... (Ctrl+,). Pages: General, Interface, Workspace, Editor, Terminal, Agents, Git and Identity, formslot, Language Servers, Keys, Updates. Every label shows in the chosen interface language (29 in all).

| Page | What it holds |
| --- | --- |
| **General** | general behaviour and resetting every preference (your files are kept) |
| **Interface** | theme (the family's 26, then 14 more looks), accent and intensity, Interface size (75 to 150 percent presets, or 50 to 200 custom; View, Zoom In, Zoom Out and Actual Size too), text size, animations; on Linux, Use the Desktop's Titlebar and, for the AppImage, Add to the applications menu |
| **Workspace** | reopen what you had, the typed path field for Open Folder, Trusted workspaces (Revoke), folder names hidden from the file tree |
| **Editor** | font size, tab size, word wrap, bracket pair colours, auto save and its delay (500 ms to 10 s), format on save |
| **Terminal** | font size; Route through FormNET (off by default) with the certificate path and whether the proxy answers |
| **Agents** | Agent programs (where each was found, and a Program path to use instead), the Claude Code model, the default permission mode for headless sessions, an Anthropic API key, Claude Code in the editor, MCP clients |
| **Git and Identity** | author name and email, signing, the SSH signing key path |
| **formslot** | whether the service is used and started for you, and the path to formslot |
| **Language Servers** | which servers were found and install lines for the rest; Custom servers; Run and Debug (the js-debug folder) |
| **Keys** | every command with its shortcut: Change (press the new keys, Escape cancels), Remove, Reset, Reset All. A shortcut needs Ctrl, Cmd or Alt, or a function key; a clash is named and confirmed. Saved in `keybindings.json` in the data folder. The editor's own keys cannot be changed here |
| **Updates** | the version. Updates come through FormPortal |

Keys you save are kept in the system keychain; without one, in a sealed file only you can read (Preferences says "Saved in a file only you can read").

## Default shortcuts

Ctrl is Cmd on macOS and Alt is Option. Change them under Preferences, Keys.

| Action | Keys |
| --- | --- |
| Command palette | Shift+Ctrl+P or Ctrl+K |
| Go to File | Ctrl+P |
| Open Folder, Open File | Ctrl+O, Shift+Ctrl+O |
| Save, Save All, Close Tab | Ctrl+S, Alt+Ctrl+S, Ctrl+W |
| Preferences | Ctrl+, |
| Find, Find in Files | Ctrl+F, Shift+Ctrl+F |
| Add Next Occurrence, Select All Occurrences | Ctrl+D, Shift+Ctrl+L |
| Word Wrap | Alt+Z |
| Fold, Unfold | Shift+Ctrl+[, Shift+Ctrl+] (Option+Cmd+[ and ] on macOS) |
| Fold All, Unfold All | Alt+Ctrl+[, Alt+Ctrl+] |
| Go to Symbol in File, in Workspace | Alt+Ctrl+O, Ctrl+T |
| Next or Previous Tab | Alt+Ctrl+Right or Left |
| Toggle Side Bar, Right Panel, Editor Split | Ctrl+B, Alt+Ctrl+B, Alt+Ctrl+\ |
| Focus Files | Shift+Ctrl+E |
| Toggle Terminal | Ctrl+J |
| Toggle Markdown Preview | Shift+Ctrl+V |
| File Graph, Studio, Run Graph | Alt+Shift+G, Alt+Shift+S, Alt+Ctrl+R |
| New Claude Code Session | Shift+Ctrl+A |
| Answer Existing Slot Prompt | Alt+Ctrl+G |
| Go to Definition, Find All References, Rename Symbol | F12, Shift+F12, F2 |
| Format Document, Quick Fix, Organize Imports | Shift+Alt+F, Ctrl+., Alt+Shift+O |
| Start or Continue Debugging, Stop | F5, Shift+F5 |
| Step Over, Into, Out | F10, F11, Shift+F11 |
| Toggle Breakpoint, Run and Debug | F9, Shift+Ctrl+D |
| Run Build Task | Shift+Ctrl+B |
| Zoom In, Zoom Out, Actual Size | Ctrl+=, Ctrl+-, Ctrl+0 |
| Minimize | Ctrl+M |
| Commit (in the commit box) | Ctrl+Enter |
| Back to the editor from Home | Esc |

Help (F1) is in the menus but not available yet.

## Where data lives

The data folder is, in order: `FORMSUBSTRATE_DATA_DIR` if set; a FormSubstrateData folder beside the app in portable mode; `~/FormSubstrate` if it exists; otherwise the platform's app data folder (`~/Library/Application Support/formsubstrate`, `%APPDATA%\formsubstrate`, `~/.local/share/formsubstrate`). It holds recent workspaces, your identity, triggers, Cogentics settings, a `worktrees` folder (one per session), `keybindings.json`, `engine.port` and the engine log. A project's own graphs, recipes, plugins, tasks and launch files live in its `.formsubstrate` folder.
