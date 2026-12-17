# Getting started

## Download the app

Most people need none of the tooling below. The README's Download table links the installers for macOS, Windows and Linux on formai.tools. Every build is compiled and signed by formcompiler, which drafts each release on this repository's own Releases page. Updates come through FormPortal; Substrate has no updater of its own.

The Android APK, formsubstrate-<version>-android-arm64.apk, is attached to the release when formcompiler's experimental Android extra builds it. It needs Android 14 or later on 64-bit Arm (`arm64-v8a`). See [[Android]].

For agent sessions you also need git and Claude Code (or Codex, Cursor, Antigravity or Grok Build) on your computer. Substrate never bundles git, an agent program or a language server.

## Requirements to run from source

- git
- Python 3.13 or newer
- Node 20.19 or newer (`frontend/package.json` engines); CI uses Node 22
- Rust, only for the desktop window

`./formsubstrate doctor` (`formsubstrate.bat doctor` on Windows) checks the toolchain, the installs and the ports.

## macOS and Linux

```sh
git clone git@github.com:nodemode-dev/formsubstrate.git
cd formsubstrate
./formsubstrate_oc_install     # backend venv and frontend packages
./formsubstrate                # engine on 127.0.0.1:5655, window at http://localhost:5650
```

- `./formsubstrate backend` and `./formsubstrate frontend` boot one half; `./formsubstrate serve` serves the built window from the engine on 5655.
- `FORMSUBSTRATE_PORT` moves the engine port.
- `frontend/node_modules/.bin/tauri dev` opens the desktop window instead of a browser tab.
- New users can double-click `Install formsubstrate.command` (macOS) instead of typing the install command.

## Windows

Use `formsubstrate_oc_install.bat` (or double-click `Install formsubstrate.bat`), then `formsubstrate.bat`. Every script in `setup/` that has a shell version has a `.bat` beside it, except `setup/build_android`.

## Build

| Goal | Command | Result |
| --- | --- | --- |
| Production window | `npm run build` in `frontend/` | the built window in frontend/dist (type check first) |
| Freeze the engine | `setup/freeze_backend` | a PyInstaller one-folder engine in src-tauri/engine |
| Desktop app, start to finish | `./build_app` (`build_app.bat` on Windows) | the window, the frozen engine and the bundle; `--open`, `--clean`, `--install` (Linux), `--no-install` (macOS). Output goes to `build_app.log` |
| Android APK | `setup/build_android` | see [[Android]] |

macOS builds go under src-tauri/target/release/bundle (`Substrate.app` and a dmg); Linux makes a deb unless `FORMSUBSTRATE_BUNDLES` names others. Without `APPLE_SIGNING_IDENTITY` the Mac app is signed ad hoc; `docs/RELEASE.md` covers signing and notarization. The folders named in plain text above are build output, not committed.

## Other commands

| Command | What it does |
| --- | --- |
| `./formsubstrate i18n` | checks the interface language tables |
| `./formsubstrate mcp` | the stdio MCP server, forwarding to the running engine |
| `./formsubstrate agents sync` | writes the MCP tool reference for agents; `--check` fails if it differs |
| `./formsubstrate clean` | removes build output (`--all` also the venv and node_modules) |
| `./formsubstrate version` | the version and commit |

## Next

Read the [[User-Manual]] to use the app, or [[Architecture]] to change it.
