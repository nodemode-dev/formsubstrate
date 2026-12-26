# Substrate on Android

Substrate runs on Android 14 or later on 64-bit Arm. It is the same window and engine as on a computer, as an editor and a client for API agents; terminals, sessions, git and language servers need a desktop computer. Part of the [[User-Manual]].

## Installing

Download formsubstrate-<version>-android-arm64.apk from the Substrate release and open it; Android may ask you to allow installs from your browser or file manager. A newer APK installs over the one before.

## Layouts and touch

A wide window with a mouse gets the desktop layout, a tablet the same at touch sizes, and a phone one column. The full menu row stays on each and scrolls sideways when narrow. Tap where you would click; with a hardware keyboard the shortcuts work.

## What works

The editor, the file tree, search, previews, the file graph and Studio, Cogentics with API agents and every provider, and the Console with its Providers page.

## What needs a desktop computer

Terminals, agent sessions in worktrees, agent programs started by Substrate, git, tasks, graph runs, language servers, the debugger and the Claude Code connection. Substrate says so where they would appear.

## Files

- Text and code files open from other apps (View and Send): they are copied into the app's Projects/Inbox folder, at most 32 MB each.
- Your folders live in the app's own storage, and Save writes there.
- File, Save a Copy puts the open file anywhere Android's save sheet offers. It is also in the menu of a tab and in the file tree, where it takes a folder or, from the empty space, the whole workspace.
- The folder picker opens in Projects, and one tap opens a folder.

## If Substrate does not start

The screen says why and has Try again. The text can be selected, so you can copy it into a report. Your theme, language and layout are kept when the app is closed or restarted.

## Agents through Termux

The dock lists your providers, Ollama by its address (on another computer or in Termux), and Claude Code, Codex, OpenCode and Grok Build when Termux has them, each started inside Termux. To set it up:

1. Install Termux and, inside it, the agent you want.
2. Give Substrate Termux's Run commands permission.
3. In Termux, set `allow-external-apps=true` in `~/.termux/termux.properties`.

Without these the dock shows the setup steps.

## Keys

Provider keys are sealed with a key the Android Keystore protects. If the Keystore cannot unwrap it, Substrate does not start and says why.
