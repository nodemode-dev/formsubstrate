# Substrate for Android

The Android app is FormPDF's frame with Substrate's names: a Kotlin shell (`ai.nodemode.formsubstrate`) that starts the engine's Python with Chaquopy on a free port of 127.0.0.1 and shows the engine's own window in an Android WebView. Android 14 (API 34) and newer, arm64-v8a.

## Build

From the repository root:

```
export ANDROID_SDK_ROOT=/path/to/android-sdk
setup/build_android            # release-dist/formsubstrate-<version>-android-arm64.apk
```

It needs Java 17, the Android SDK, Node 22, Python 3.13 as `python3.13` and Rust with the `aarch64-linux-android` target (pydantic-core is built from source by `setup/android_wheels.py`). The NDK 28.2.13676358 is installed unless `NDK_HOME` names one. Release signing uses `FORMAI_ANDROID_KEYSTORE`, `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` (the older `FORMPDF_ANDROID_*` names still work); without them the debug key signs.

Before the APK is made, the build runs `setup/android_start_check`: it starts the engine twice with only the packages of `backend/requirements_android.txt` and stops the build when a start fails or a route answers 500. CI runs the same check. A module the engine loads at its start may import only what that file lists.

## What runs on Android

- The editor, the file tree, search, previews, the graph, the Studio, Cogentics with API agents and the Console with its Providers page.
- Language model providers: the presets and your own entries, with keys sealed by a data key that the Android Keystore wraps (`SecretKey.kt`). If the Keystore cannot unwrap it, the engine does not start and the app says why; nothing makes a new key.
- The agent dock lists the providers, Ollama by its address (on another computer or in Termux), and the agents Termux reports (`Termux.kt`): Claude Code, Codex, OpenCode and Grok Build, each started in Termux. Without Termux, its Run commands permission or `allow-external-apps=true`, the dock shows those two steps instead.
- Other Form apps signed with the same key find the running engine through `EngineProvider.kt` (authority `ai.nodemode.formsubstrate.engine`).

## What does not run on Android

Terminals, agent programs started by Substrate itself, agent sessions in worktrees, tasks, graph runs, git, language servers, the debugger and the Claude Code connection. They need programs Android does not let an app run, so the engine answers that they need a desktop computer, and the window does not offer them.

## Files from other apps

Text and code files (any `text/*` type, JSON, JavaScript, XML, YAML, TOML, shell and SQL) open through View and Send. Only `content:` addresses are taken, copied into `Projects/Inbox` in the app's storage, at most 32 MB each.

## Saving out of the app

Folders and files live in the app's own storage (`files/Projects`), and Save writes there. File, Save a Copy puts a file where the person chooses with Android's own sheet; the tab menu and the file tree have it too, and there it also takes a folder or the whole workspace. The bridge `window.FormsubstrateAndroid` answers through `__formsubstrateAndroidDone(token, text)`:

- `save(token, path, name, mime)` answers the final name, or '' when cancelled or failed; on a failure the shell shows its own notice.
- `saveFolder(token, path)` answers `{"files", "of", "name"}`, or '' when cancelled.

Both take files inside `Projects` and the app's outbox. Bytes made in the window reach the outbox through `POST /api/android/outbox`.

## Settings and coming back

The engine takes the same port again when it can, and keeps the window's settings in `window-store.json`, so the theme, the language and the layout stay after a restart. When the app comes back to the front the shell sends `form-resume`, and the window checks its live link. The manifest turns off the usage statistics that Android's WebView can send.
