# Substrate for Android

The Android app is FormPDF's frame with Substrate's names: a Kotlin shell (`ai.nodemode.formsubstrate`) that starts the engine's Python with Chaquopy on a free port of 127.0.0.1 and shows the engine's own window in an Android WebView. Android 14 (API 34) and newer, arm64-v8a.

## Build

From the repository root:

```
export ANDROID_SDK_ROOT=/path/to/android-sdk
setup/build_android            # release-dist/formsubstrate-<version>-android-arm64.apk
```

It needs Java 17, the Android SDK, Node 22, Python 3.13 as `python3.13` and Rust with the `aarch64-linux-android` target (pydantic-core is built from source by `setup/android_wheels.py`). The NDK 28.2.13676358 is installed unless `NDK_HOME` names one. Release signing uses `FORMAI_ANDROID_KEYSTORE`, `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` (the older `FORMPDF_ANDROID_*` names still work); without them the debug key signs.

## What runs on Android

- The editor, the file tree, search, previews, the graph, the Studio, Cogentics with API agents and the Console with its Providers page.
- Language model providers: the presets and your own entries, with keys sealed by a data key that the Android Keystore wraps (`SecretKey.kt`). If the Keystore cannot unwrap it, the engine does not start and the app says why; nothing makes a new key.
- The agent dock lists the providers, Ollama by its address (on another computer or in Termux), and the agents Termux reports (`Termux.kt`): Claude Code, Codex, OpenCode and Grok Build, each started in Termux. Without Termux, its Run commands permission or `allow-external-apps=true`, the dock shows those two steps instead.
- Other Form apps signed with the same key find the running engine through `EngineProvider.kt` (authority `ai.nodemode.formsubstrate.engine`).

## What does not run on Android

Terminals, agent programs started by Substrate itself, agent sessions in worktrees, tasks, graph runs, git, language servers, the debugger and the Claude Code connection. They need programs Android does not let an app run, so the engine answers that they need a desktop computer, and the window does not offer them.

## Files from other apps

Text and code files (any `text/*` type, JSON, JavaScript, XML, YAML, TOML, shell and SQL) open through View and Send. Only `content:` addresses are taken, copied into `Projects/Inbox` in the app's storage, at most 32 MB each.
