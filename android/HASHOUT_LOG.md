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
