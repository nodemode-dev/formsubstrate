# Android

Substrate for Android (since v0.29.0) is FormPDF's Android frame with Substrate's names: a Kotlin shell (`ai.nodemode.formsubstrate`) that starts the engine's Python with Chaquopy on a free port of 127.0.0.1 and shows the engine's own window in an Android WebView. Android 14 (API 34) or later, arm64-v8a. It is an editor and a client for API agents; everything that needs a separate program (terminals, sessions, git, language servers, the debugger, tasks, graph runs) needs a desktop computer and says so. formcompiler builds it as an experimental extra.

## Layout

| Path | What lives there |
| --- | --- |
| `android/README.md` | the build, what runs and what does not, files from other apps |
| `android/app/src/main/java/ai/nodemode/formsubstrate/MainActivity.kt` | the WebView, the platform object at document start, the file chooser (`ACTION_OPEN_DOCUMENT`), the bridge's `save` (`ACTION_CREATE_DOCUMENT`), `saveFolder` (`ACTION_OPEN_DOCUMENT_TREE`), `share` and Termux calls, `form-resume`, the start-failure screen with Try again |
| `android/app/src/main/java/ai/nodemode/formsubstrate/Engine.kt` | starts Python, unwrapping the data key first; keeps only a good start; asks for the kept-settings script for each WebView |
| `android/app/src/main/java/ai/nodemode/formsubstrate/Files.kt` | View and Send: `content:` addresses only, text types only, copied into `Projects/Inbox`, at most 32 MB; which files may leave, and the copies out |
| `android/app/src/main/java/ai/nodemode/formsubstrate/SecretKey.kt`, `android/app/src/main/java/ai/nodemode/formsubstrate/EngineProvider.kt`, `android/app/src/main/java/ai/nodemode/formsubstrate/Termux.kt` | the family's shared files: the Keystore-wrapped data key, the engine provider for other Form apps signed with the same key, the Termux bridge |
| `backend/formsubstrate_android.py` | the engine's Android start: data in `files/FormSubstrate`, the person's folders in `files/Projects`, a fresh window key, the last port again when it is free, and the real reason when a start fails |
| `backend/app/services/window_store.py`, `backend/app/services/outbox.py` | the window's settings kept across restarts; bytes made in the window on their way to the save sheet |
| `backend/requirements_android.txt` | the package set |
| `setup/build_android`, `setup/android_wheels.py`, `setup/notices_android.py`, `setup/android_start_check` | the build, pydantic-core built from source, the APK's notices, the start check |
| `frontend/src/io/android.ts`, `frontend/src/ui/android-dock.ts` | the platform layout and the Android dock |
| `frontend/src/io/save-file.ts`, `frontend/src/io/live.ts`, `frontend/src/ui/typing.ts`, `frontend/src/ui/finger-seams.ts` | saving out, the live link, the keyboard, the reach of a finger |
| `android/HASHOUT_LOG.md` | the shell's log |

## How the APK is built

```sh
export ANDROID_SDK_ROOT=/path/to/android-sdk
setup/build_android
```

It needs Java 17, the Android SDK, Node 22, Python 3.13 as `python3.13` and Rust with the `aarch64-linux-android` target; it installs NDK 28.2.13676358 unless `NDK_HOME` names one. The version defaults to the one in `src-tauri/tauri.conf.json`. The APK goes to a release-dist folder as formsubstrate-<version>-android-arm64.apk (build output). Release signing uses `FORMAI_ANDROID_KEYSTORE`, `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD`; without them the debug key signs it. Since v0.29.1 `setup/android_wheels.py` fetches Chaquopy's runtime from Maven Central or Google's mirror and checks a pinned fingerprint.

In a release, formcompiler runs `setup/build_android "$FORMCOMPILER_VERSION"` from the `android` extra of its Substrate registry entry (`ubuntu-24.04`, `experimental` true, Python 3.13). Nothing goes into `jniLibs`: Substrate runs no separate program on Android.

## What works and what does not

| Works | Needs a desktop computer |
| --- | --- |
| the editor, the file tree, search, previews, the graph and Studio, Cogentics with API agents and every provider, the Console with its Providers page, text and code files opened from other apps | terminals, agent sessions in worktrees, agent programs started by Substrate, git, tasks, graph runs, language servers, the debugger, the Claude Code connection |

Layouts: the desktop layout on a wide window with a mouse, touch sizes on a tablet, one column on a phone, with the full menu row scrolling sideways when narrow. Keys are sealed with a data key the Android Keystore wraps; if the Keystore cannot unwrap it, the engine does not start and the app says why.

## Files and saving

Files come in through View and Send from other apps, and through the file chooser (`ACTION_OPEN_DOCUMENT`). The person's folders live in the app's own storage (`files/Projects`), and File, Save writes there. Since v0.31.0 File, Save a Copy brings a file out through the save sheet, and from the file tree a folder or the whole workspace through the folder sheet. The harness export ends in the same sheet. `android/README.md` describes the bridge. A project folder on the device cannot be brought in yet, only single files.

## Settings, the live link and privacy

A WebView keeps the window's settings by address, so the engine takes its last port again and also keeps the settings in `window-store.json`; a document start script puts them back before the first paint. When the app returns to the front the shell sends `form-resume`, and the window asks the Cogentics stream for an answer and replaces it when it is silent. The manifest opts out of the WebView's usage statistics.

## Agents through Termux

The dock lists the providers, Ollama by its address (on another computer or in Termux), and Claude Code, Codex, OpenCode and Grok Build when Termux reports them, each started inside Termux. Without Termux, its Run commands permission or `allow-external-apps=true`, the dock shows those setup steps.

## Gotchas

- `gradlew help` and the APK build were not run in the sprint that made the shell; formcompiler built the first APK (android log).
- CI does not build the APK. Its `android-start` job runs `setup/android_start_check`, which imitates Android on Linux: it catches a missing package or a 500, not a fault in the Kotlin or the WebView.
- A module that `app.main` loads may import at its top only what `backend/requirements_android.txt` lists; keyring and websockets there stopped the app in v0.30.1.
- Python on the build machine must be exactly 3.13.

## Related

[[Architecture]] · [[Engine]] · [[Manual-Android]]
