# Studio and automation

Part of the [[User-Manual]]. On macOS read Ctrl as Cmd and Alt as Option.

## Studio

View, Studio (Alt+Shift+S) opens a node canvas for agent graphs; View, New Graph makes one. Graphs are saved in `.formsubstrate/graphs` in the project. Drag nodes from the palette and wire them; the canvas works with the keyboard too. The Node tab on the right inspects any node.

## Running a graph

Open the Runs tab on the right, or press Alt+Ctrl+R (Run Graph). Type a task, choose a mode, press Run:

- **Simulator** runs the graph with no model. Safe for checking the shape of a graph.
- **Claude** runs each agent through your `claude` command. Needs Claude Code on this computer and a trusted workspace.

A graph needs a start node. A step set to "Wait for approval before running", or one that needs a decision before a shell command or file write, waits; the Approvals tab shows a card with Approve, and a toast says "Run waiting". When a Claude graph can edit files, it works in its own worktree on a branch `sf/run-<id>`, with the formslot gate; Review run changes opens its changes in the review pane.

## Recipes

A recipe is a graph plus a task template and inputs, run from a form. The Recipes section on the left (or New Recipe...) creates, edits and runs them with the simulator or Claude.

## Triggers

The Triggers section makes four kinds:

- every N seconds (at least 10);
- once after N seconds;
- when files matching a pattern change (for example `src/**`);
- a signed webhook at `/api/hooks/<id>` on the engine, with a secret of 24 or more characters. Callers send the signature, timestamp and nonce headers the webhook dialog shows; bodies over 256 KB are refused. The engine answers this computer only.

Triggers run only while Substrate is open. One that was due while it was closed shows "missed while the app was closed" and does not catch up. If a recipe changed after you made its trigger, confirm it again. Runs started by triggers show in the Automation tab. Claude and tool nodes need a trusted workspace.

## Extensions, plugins and MCP servers

- **Extensions** (left side, or palette: Extensions) has three tabs: Extensions (enable or disable the built-in ones), Plugins and MCP.
- **Plugins** are Python plugins and connectors with their own settings. Bundled ones load at once; those in the project's `.formsubstrate/plugins` wait for trust. Secret settings go to the keychain. Palette: Reload Plugins.
- **MCP** lists the tool servers you connect to Substrate, an HTTP address with headers or a command; headers are kept in the keychain.
- **Collections** (right panel) are searchable knowledge collections of the workspace.
- **Tools** (left side) lists the live tool registry with a call form, and the blocks used by the editor and the Studio palette.
- **Activity** (right panel) is a live feed of tool calls, plugin and MCP changes, collection writes and Studio runs.

## On Android

Studio and the graph work on Android; graph runs need a desktop computer.
