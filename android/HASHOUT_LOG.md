# HASHOUT log · android

## v0.29.0 · the Android shell (Tue Dec 15 2026, Eastern)

Copied from FormPath's `android/` (itself FormPDF's frame) and renamed: package and application id `ai.nodemode.formsubstrate`, application class `FormsubstrateApp`, theme `Theme.Formsubstrate` on the black background with Substrate's accent, launcher icons resized from `src-tauri/icons/icon.png`. Versions as contract C5: AGP 8.13.2, Kotlin 2.2.21, Chaquopy 17.2.0 with Python 3.13, Gradle 8.14.3, minSdk 34, targetSdk and compileSdk 35, arm64-v8a only.

`Termux.kt`, `EngineProvider.kt` and `SecretKey.kt` are the sprint's shared files with only the package line changed. The manifest declares no permission of its own; the engine provider is exported and answers only callers signed with the same key. `Engine.kt` calls `EngineProvider.clear()` when the start fails and when the engine's thread ends, and then forgets the finished start, so a stopped engine is started again instead of being reused.

The engine is `backend/formsubstrate_android.py`. It sets the data folder to `files/FormSubstrate`, makes `files/Projects` for the person's folders, picks a free loopback port, and puts a fresh window key in `FORMSUBSTRATE_WINDOW_TOKEN` before the engine is imported (the guard reads it once at import). The key is kept for the process, so a second start after a stop reuses it. The shell injects it as `window.__FORMSUBSTRATE_WINDOW_KEY` for the engine's origin only.

View and Send: `Files.bringIn` takes `content:` addresses only, refuses a type outside the manifest's text list, keeps a plain file ending from the given name (letters and digits, at most 10) or derives one from the type, and stops at 32 MB, removing the partial copy. Files land in `Projects/Inbox`, so opening the Projects folder shows them.

Nothing goes into `jniLibs`: Substrate runs no separate program on Android, so `useLegacyPackaging` stays false and `extractNativeLibs` is not set.

`gradlew help` and the APK build were not run in the sprint workspace; formcompiler builds the first APK.

## v0.29.1 · the Chaquopy runtime's second source (Wed Dec 16 2026, Eastern)

The family's Android builds all fetch the same Chaquopy runtime zip at once, and Maven Central answered some of them with 429 Too Many Requests and once with 404, so their wheel step stopped. `setup/android_wheels.py :: target` now tries Maven Central three times, then Google's mirror of Maven Central, which serves the identical file, and refuses any download whose SHA-256 is not `TARGET_SHA256`, the pin for Chaquopy 3.13.16-0.

## v0.29.1 · packaging in the build venv (Wed Dec 16 2026, Eastern)

The notices step runs `setup/notices_android.py` with the staged venv's Python, and `setup/notices_python.py` reads requirement markers with `packaging`, falling back to pip's vendored copy. form.ext and FormPublisher, which have no fallback, stopped there with "No module named 'packaging'", so `setup/build_android` step 2 now installs `packaging==26.4` beside `maturin==1.16.0` here too and the notices no longer lean on pip's internals.

## v0.31.0 · start, saving, waking and the web view (Fri Dec 25 2026, Eastern)

The app did not start (issue 32): two modules imported packages that are not in `requirements_android.txt` (see `backend/HASHOUT_LOG.md`). The rest of this entry is the shell's own share.

`Engine.kt`: only a good start is kept. A failed one used to stay for the life of the process, so opening the app again showed the same fault. The wait for the engine's end has a thread of its own (`waiter`): on the one worker thread it blocked every later call, and `windowScript()` would never have answered. `windowScript()` is asked for each new WebView and added before `loadUrl`; it puts the window's kept settings back.

`MainActivity.kt`, the bridge:

- `save` answers the name Android gave the file, and '' when the person cancels or the copy fails; on a failure the shell shows its own toast, so the window stays silent on ''. The type handed to the save sheet follows the file name. The `mime` argument is not used there on purpose: Android adds a second ending when the type does not match the one in the name (`a.ts` as `text/plain`).
- `saveFolder` opens the folder sheet and answers `{"files", "of", "name"}`. Links in a folder are counted and not followed, so a folder with links answers fewer files than `of`.
- `share` copies a project file to the outbox first, because `file_paths.xml` now names the outbox alone and no longer all of `Projects`.
- `Files.within` wanted a path below `Projects`. The picker lets a person open `Projects` itself, so `insideFolder` takes the folder too.

`form-resume` is sent in onResume; the WebView is resumed in onStart and paused in onStop. A touch or pen screen that also lists itself as a mouse no longer counts as one: such a tablet got the desktop layout. The start-failure screen scrolls, its text can be selected, and it has Try again. A download that no part of the window handles shows a toast instead of nothing.

`AndroidManifest.xml` opts out of the usage statistics Google's WebView can send (`android.webkit.WebView.MetricsOptOut`). Nothing about a person's use leaves the device unless they turn it on; keep the line.

Traps: Maven Central answered 429 for the Chaquopy plugin, so `./gradlew` did not resolve it in this workspace; the Kotlin was compiled with an init script outside the repository that points at Google's mirror. Two failed starts and a good one in the same Python process were tried on a desktop, not Try again after the 90 second limit, when the first engine thread may still be alive.

Left open: no APK was built and nothing ran on a device or emulator. If the engine stops while the window is open, the window is not opened again until the activity is made anew. Text sent without a file (Send from a browser) is ignored without a word. `strings.xml` is English only.

## v0.31.2 · the engine answers its own window only (Tue Dec 29 2026, Eastern)

Every app on a device can reach 127.0.0.1. `OwnWindowOnly` in `backend/formsubstrate_android.py` wraps the whole app, so whatever is under `/api/`, the editor's and the debugger's sockets too, needs the window key, and a route added later has it. The desktop engine is untouched. `/mcp` keeps its bearer token, and `/api/hooks/` its signature.

`MainActivity.kt` sets the key as a cookie (HttpOnly, SameSite=Strict) before it loads the page. Here the cookie counts for changes too, not only for reads as in the other Form apps: the window sends the key's header only on the routes that ask for it (`require_window`), and those go on asking for it.

Run: the engine started through `formsubstrate_android.start` on Linux, asked with and without the key, and the built window in Chrome with the cookie; the 409 answers for git, runs and tasks are the ones Android gets anyway. No APK was built and no device was tried.
