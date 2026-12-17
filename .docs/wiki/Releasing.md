# Releasing

formcompiler (nodemode-dev/formcompiler) builds, signs and drafts every Substrate release from its registry entry, on this repository's own Releases page. This repository holds the source, the scripts formcompiler runs and the version sites. `docs/RELEASE.md` covers signing and notarization on the owner's Mac.

## Version sites

The last release commit (`chore(release): 0.29.1`) bumped these together, by hand:

| File | What changes |
| --- | --- |
| `backend/app/__init__.py` | `__version__` (the dispatcher's `version` reads it) |
| `frontend/package.json`, `frontend/package-lock.json` | the package version |
| `src-tauri/tauri.conf.json`, `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock` | the shell's version (the Android build reads `src-tauri/tauri.conf.json`) |
| `README.md` | the version badge and the Live status badge |
| `CHANGELOG.md` | the new release's section, dated in US Eastern time |

From this wiki on, `.docs/wiki/Home.md` (the **Current version** line) is a version site too.

## The release

1. Bump every version site in one `chore(release)` commit, last on the branch, with the release's `CHANGELOG.md` section.
2. `fpush` signs the commits, opens the pull request and merges it with a merge commit (never squash) when CI passes.
3. The owner runs `formai-build`, which creates `compile_vX.Y.Z` at main's head (or moves it there) and starts formcompiler's release. Never create or push a `compile_v*` branch by hand.
4. formcompiler builds the desktop targets (the `./build_app` path: window, frozen engine, Tauri bundle), signs them and drafts the release `vX.Y.Z`. Its experimental `android` extra runs `setup/build_android` and attaches the APK when it builds; a failed extra does not fail the release.
5. The owner reviews the draft and publishes it. Updates reach people through FormPortal; Substrate has no updater of its own.

## Third-party notices

`python setup/notices.py` writes `THIRD-PARTY-NOTICES.txt` from the Python lock, the npm packages, the crates and the vendored code (`setup/notices_python.py`, `setup/notices_crates.py`, `setup/notices_vendored.py`); `--check` runs in CI. The bundle carries it beside `LICENSE` and `NOTICE.md`.
