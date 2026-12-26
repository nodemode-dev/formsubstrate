# Troubleshooting

Real failure modes from the CHANGELOG, `docs/GUIDE.md`, the HASHOUT logs and the scripts, each with its fix.

| Symptom | Cause | Fix |
| --- | --- | --- |
| "The Substrate engine failed to start. Please relaunch the app." | the frozen engine could not start | relaunch; read `Logs/formsubstrate-engine.log` in the data folder. From source: `./formsubstrate doctor`, then `./formsubstrate install` |
| Home shows "Engine offline" | the window cannot reach the engine | start the engine (`./formsubstrate backend`), or relaunch the app |
| a port is in use | 5650 (window) or 5655 (engine) is taken in a source checkout | `./formsubstrate doctor` says which; `FORMSUBSTRATE_PORT=5660 ./formsubstrate` moves the engine. The desktop app picks a free port itself |
| owner-only actions fail with 403 after an engine restart (browser development build) | the window still holds the old window token | reload the window |
| a language server is not found, or "needs trust" | servers are found on your computer, never bundled; project and custom servers start only in a trusted workspace | Go, Language Servers... shows the install lines; trust the workspace (File, Trust This Workspace); then Go, Restart Language Servers |
| New Session makes no worktree | the workspace is not trusted, not a git repository, or has no commit | trust it, `git init` and commit once |
| "formslot is not installed" on Home | formslot is missing or not set up | Install formslot on Home, or set its folder in Preferences, formslot |
| keys show "Saved in a file only you can read" | this computer has no keychain | fine for provider keys (the file is sealed since v0.29.0); on Linux install and unlock GNOME Keyring or KWallet and save the key again to move it there |
| a key shows "Not checked yet" | Substrate no longer reads the keychain just to show a status | save or remove the key once |
| a headless session stayed in Working for good | the agent ended within milliseconds of starting | fixed in v0.27.1 |
| Windows: a session or Cogentics turn stopped with a command interpreter refusal | Claude Code or Codex installed as a batch program | fixed in v0.27.0: the system note goes in a private file |
| Windows: the terminal tab did not open | `COMSPEC` empty or pointing at a missing file | fixed in v0.27.0: PowerShell or cmd.exe is used |
| Windows: an update or uninstall failed on locked files | the engine was still running | fixed in v0.27.0: the installer stops the engine first |
| the Linux AppImage crashed at start on Wayland | the bundled Wayland libraries were too old for the system's EGL | fixed in v0.27.0; `FORMSUBSTRATE_BUNDLED_WAYLAND=1` keeps the bundled copies |
| Preferences showed English labels in other languages | strings were not keys | fixed in v0.27.1; `./formsubstrate i18n` now fails on a missing one |
| the Android build failed fetching Chaquopy's runtime (429 or 404 from Maven Central) | many family builds at once | fixed in v0.29.1: Google's mirror and a pinned fingerprint |
| the Android build stopped at the notices step | the build venv lacked `packaging` | fixed in v0.29.1 |
| on Android: "Substrate could not start its engine: ModuleNotFoundError: No module named 'keyring'" | a part of the engine that Android does not have was loaded at the start | fixed in v0.31.0; install the newer APK over the old one |
| on Android there was no way to save a copy to another folder | the save sheet was not reached from the window | fixed in v0.31.0: File, Save a Copy |
| on Android the theme and language were lost at each start | the engine took a new address each time | fixed in v0.31.0 |
| CI `engine` fails at `agents sync --check` | the tool reference is stale, or `backend/app/services/agent_lookup.py` was edited | run `./formsubstrate agents sync`; restore the shared finder |

## Related

[[Getting-Started]] · [[Engine]] · [[Android]] · [[Manual-Settings-and-Shortcuts]]
