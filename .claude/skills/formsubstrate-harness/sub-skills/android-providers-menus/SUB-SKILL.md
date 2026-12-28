---
name: android-providers-menus
description: Change Substrate's Android build, its language model providers, the agent dock entries for OpenCode and Ollama, the key store, the titlebar and menus on each system, or the FormPortal apps folder lookup. Use for android/, setup/build_android, backend/formsubstrate_android.py, providers.py and the Console's Providers page, form_secrets.py, titlebar.rs and caption-buttons.ts, and formportal_paths.py.
---

# android-providers-menus

Since v0.29.0 these parts follow the Form suite contracts. Keep their shapes when you change them.

## Android

- `android/` is FormPDF's Kotlin and Chaquopy shell with Substrate's names (`ai.nodemode.formsubstrate`, minSdk 34, arm64-v8a). `setup/build_android [version]` writes `release-dist/formsubstrate-[version]-android-arm64.apk`; `setup/android_wheels.py` builds pydantic-core, `setup/notices_android.py` writes the APK's notices.
- `Termux.kt`, `EngineProvider.kt` and `SecretKey.kt` are shared family files: copy new versions unchanged except the package line. No manifest permission of its own; `EngineProvider.clear()` on stop, failed start and when the engine's thread ends.
- `backend/formsubstrate_android.py` starts the engine on its last loopback port when that is free (`runtime.steady_port`), data in `files/FormSubstrate`, the person's folders in `files/Projects`, and puts the window key in `FORMSUBSTRATE_WINDOW_TOKEN` before the engine is imported. The shell injects `window.__FORMSUBSTRATE_WINDOW_KEY` and `window.__FORM_PLATFORM__` for the engine's origin only.
- `config.is_android()` gates the engine: terminals, sessions, tasks, graph runs, the Claude Code connection and agent installs answer 409 through `local_guard.desktop_only`. The window greys the same commands with Not available on Android (`DESKTOP_ONLY` in `app.ts`).
- The window reads the form factor before the first paint (`data-os`, `data-form` on the root): touch sizes on tablet and phone, one column on phone with the side panels over the editor, the full menu row on every form factor scrolling sideways (`styles/android.css`).
- The dock on Android opens the Agents pane (`ui/android-dock.ts`): Termux agents found, or the two setup steps, plus Providers and Use Ollama for API Agents.
- View and Send take `content:` addresses only, text types, at most 32 MB, copied into `Projects/Inbox`.
- Imports: a module that `app.main` loads may import at its top only what `backend/requirements_android.txt` lists. After an engine change run `setup/android_start_check` (Python 3.13; CI job `android-start`): it starts the engine twice with Android's packages and limits and fails on a 500.
- Saving out: use `saveBlob`, `saveFile` and `saveFolder` in `io/save-file.ts`, never a download link of your own. Wait for the answer, use the name it gives, say nothing on an empty one. The bridge is `FormsubstrateAndroid.save(token, path, name, mime)` and `saveFolder(token, path)`; bytes made in the window go through `POST /api/android/outbox` first.
- Settings: `localStorage` is kept by `PUT /api/window/store` (`services/window_store.py`), and `window_script()` puts it back at document start. Names that look like a secret are not kept.
- Live links: use `WatchedStream` and `onReturn` in `io/live.ts`; a keepalive must be a message the page can see. The shell sends `form-resume` in onResume.
- Keyboard and fingers: a popup that closes on resize goes through `closeUnlessKeyboard`; hit areas use `reach` and `slop` (`ui/typing.ts`).

## Providers and keys

- `services/providers.py` holds the nine presets and the endpoint choice (OpenCode `gpt-` models on `/responses`, Anthropic-compatible ones and Anthropic on `/messages`, the rest on `/chat/completions`). `services/cogentics/llm.py` keeps the setting in `cogentics-provider.json` under `providers` and moves the single provider of earlier versions over at start (`open_keys`).
- Every key goes through `services/secret_store.py`, a thin layer over the shared `core/form_secrets.py` (copy it unchanged). Keychain first; without one an AES-GCM sealed 0600 file with its key in the user config folder; on Android the Keystore-wrapped data key. A `StoreError` is reported, never read as no key.

## Agent dock

- OpenCode and Ollama are registered at run time in `agent_programs.py` (`agent_lookup.register`); never edit the hash-locked `agent_lookup.py`. Grok is shown as Grok Build. They are dock programs (`LISTED`), not session programs (`ORDER`). An Ollama tab runs `ollama run [model]` with `OLLAMA_HOST` from the Ollama provider.

## Titlebar and menus

- Linux and Windows: the main window is built with `decorations(false)` in Rust (`src-tauri/src/titlebar.rs`), unless Linux's Use the Desktop's Titlebar is saved in `titlebar.json`; the page learns which from `window.__FORMSUBSTRATE_TITLEBAR`, and the boot script in `index.html` sets the classes before the first paint. Caption buttons and resize edges live in `ui/caption-buttons.ts`.
- macOS: menus only in the global menu bar (`native-menu.ts`), marked before the first paint. Never draw a menu bar inside a window on macOS.

## FormPortal

- `core/formportal_paths.py` (`portal_root`, `apps_folder`, `install_path`, `cli`) resolves FormPortal's apps folder as FormPortal does; formMCP and formslot are looked for there before the PATH.
