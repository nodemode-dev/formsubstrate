# Development workflow

Read `CLAUDE.md`, `AGENTS.md` and `CONTRIBUTING.md` at the repository root first. For changing the code, the `formsubstrate-harness` skill in `.claude/skills/` routes the work.

## Conventions

1. **Surgical edits.** Hand-made edits, one region per change; no sed, scripts, patches or codemods on tracked files.
2. **Zero DOM flash.** Render once, then patch in place.
3. **Tokens and icons.** Colours and z-index from tokens; icons are inline `currentColor` SVG; no icon libraries.
4. **Text.** No emoji; no em dash in Markdown (use the interpunct).
5. **No comments in code.** The reasons live in the HASHOUT logs.
6. **Versions** are `v*.*.*` with dots, bumped together at every version site (see [[Releasing]]).
7. **Licences.** Substrate is GPL-3.0-only. Code ported from FormVis (Apache-2.0) and substrata (MIT) keeps its notices in `NOTICE.md`; every new dependency gets a `NOTICE.md` row and keeps `python setup/notices.py --check` passing.
8. **Languages.** A new visible string gets a row in every language table; `./formsubstrate i18n` must pass.
9. **Commits** carry no co-author or attribution trailer. nodemode-ai's own work is committed as `nodemode-ai <mackin@nodemode.ai>`; a contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email, and nobody else's commits are re-authored, re-signed, squashed or rebased.

## HASHOUT logs

Each area keeps a living log beside its code: `backend/HASHOUT_LOG.md`, `frontend/HASHOUT_LOG.md`, `src-tauri/HASHOUT_LOG.md`, `android/HASHOUT_LOG.md`, and folder logs such as `backend/app/core/HASHOUT_LOG.md`, `backend/app/services/runs/HASHOUT_LOG.md`, `frontend/src/ui/editor/HASHOUT_LOG.md` and `frontend/src/ui/review/HASHOUT_LOG.md`. Read the one for the code you change and write your decision there in the same change.

## What CI checks

`.github/workflows/ci.yml`:

| Job | What it checks |
| --- | --- |
| `frontend` | `npm ci`, `npm run build` (type check and build), `./formsubstrate i18n` |
| `engine` | install `backend/requirements.txt`, `formsubstrate_engine.py --selfcheck`, `./formsubstrate agents sync --check`, `python setup/notices.py --check`, byte-compile, `bash -n` on every shell script |
| `android-start` | `setup/android_start_check`: the engine starts twice with only Android's packages, and no core route answers 500 |
| `shell` | `cargo check --locked` for the desktop shell on macOS and Windows, with stand-ins for the window and the engine |

There is no automated test suite in the repository. `.github/workflows/wiki.yml` publishes `.docs/wiki/` (see [[Home]]).

## Branches and pull requests

Work happens on a branch from main and lands through a pull request merged with a merge commit; `fpush` signs, opens and merges it. The branch model is in `.docs/BRANCHING.md`.
