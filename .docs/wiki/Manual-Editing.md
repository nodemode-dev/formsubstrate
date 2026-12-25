# Editing, search and debugging

Part of the [[User-Manual]]. On macOS read Ctrl as Cmd and Alt as Option.

## Files and the editor

- Open files from Files on the left, Go to File (Ctrl+P: part of a name, `name:120` for a line, `>` for commands), File, Open File... (Shift+Ctrl+O) or by dropping a folder on the window.
- Ctrl+S saves, Alt+Ctrl+S saves all, Ctrl+W closes the tab, Alt+Ctrl+Right and Left switch tabs.
- Ctrl+F finds in the file; Ctrl+D adds the next occurrence; Shift+Ctrl+L selects all occurrences; Alt+click adds a cursor; Alt+Shift+drag selects a column; Alt+Z toggles word wrap.
- Fold with the gutter arrow or Shift+Ctrl+[ and Shift+Ctrl+]; Alt+Ctrl+[ and Alt+Ctrl+] fold and unfold all.
- Preferences, Editor: bracket pair colours, auto save (off until you turn it on; never overwrites a file that changed on disk), format on save, font size, tab size, word wrap.

## Language features

TypeScript, JavaScript and Python servers are found on your computer. With a server you get hover, completion, diagnostics, Go to Definition (F12), Find All References (Shift+F12), Rename Symbol (F2) and Format Document (Shift+Alt+F). Go, Show Outline and Show Problems open those lists. Rename Symbol changes every file that uses the symbol; it asks before it writes files that are not open, because undo does not take those back.

**Quick fixes.** A light bulb in the gutter, Ctrl+., or right-click, Quick Fix... lists the server's fixes; Source Action... and Organize Imports (Alt+Shift+O) appear when offered. A fix is one undo in each open file; a fix that changes files you do not have open writes them on disk.

**Other languages.** Preferences, Language Servers, Custom servers adds a preset (rust-analyzer, or the JSON, HTML, CSS or YAML server) or any program you name. Substrate never installs a server; it shows the install line for you to run. Project and custom servers start only in a trusted workspace. Go, Restart Language Servers if one stops.

## Search, palette and previews

- **Find in Files** (Shift+Ctrl+F): plain text or regular expressions (with or without ripgrep). Type a replacement and Replace all to see every file with a checkbox and its diff before anything is written; `$1`, `${name}` and `$&` take matched groups. Files with unsaved changes are left out.
- **Command palette** (Shift+Ctrl+P or Ctrl+K): type a command; `@` jumps to a symbol in the file (Alt+Ctrl+O), `#` finds a symbol in the workspace (Ctrl+T), `/` searches the text of every file.
- **Previews:** Markdown, images, media and HTML open in a preview. An SVG opens as a picture; Open as Text in its tab opens the source. Shift+Ctrl+V toggles the Markdown preview; View, Open Preview to the Side shows it beside the source.
- **File Graph** (Alt+Shift+G): how your files link to each other; filter by folder or type, click a node to open the file.

## Run and Debug

Run and Debug on the left (Shift+Ctrl+D) debugs Python and Node.js. F5 starts or continues, Shift+F5 stops, F10, F11 and Shift+F11 step, F9 or a gutter click toggles a breakpoint. Right-click the breakpoint gutter for a conditional breakpoint, a hit count or a logpoint. Watch re-evaluates expressions at every stop. The picker offers Current File and the configurations in `.formsubstrate/launch.json` (or `.vscode/launch.json` when that does not exist); the gear writes a starter file. Python needs debugpy in the project's environment; Node.js needs js-debug, which you download yourself and set in Preferences, Language Servers, Run and Debug. Launch files are read only in a trusted workspace.

## Tasks

Run, Run Task... lists your project's tasks (from `.formsubstrate/tasks.json`, or `.vscode/tasks.json`, plus `package.json` scripts as `npm: <name>`). Run Build Task (Shift+Ctrl+B) runs the build task. A task runs in its own terminal tab; Run, Stop Task sends Ctrl+C, then ends it. Problem matchers (`$tsc`, `$eslint-stylish`, `$python` or your own pattern) put errors in the Problems list. Run, Configure Tasks opens or creates the task file. Tasks run only in a trusted workspace.

## New Form App

File, New Form App makes a new Form family app from templates (Python backend, Rust core or CLI, the shared frontend and desktop shell), and adds formslot's plugin when formslot is installed.
