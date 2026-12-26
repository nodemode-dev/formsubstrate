import os
import secrets
import shutil
import sys
import time
from pathlib import Path

BIN_ENV = "FORMSUBSTRATE_BIN_DIR"
SHELL_WAIT = 10.0
NOTES_NAME = "agent-notes"
NOTE_KEEP = 24 * 3600
AGENT_OVERRIDES = {
    "claude": ("FORMSUBSTRATE_CLAUDE_BIN",),
    "codex": ("FORMSUBSTRATE_CODEX_BIN",),
    "cursor": ("FORMSUBSTRATE_CURSOR_BIN",),
    "antigravity": ("FORMSUBSTRATE_ANTIGRAVITY_BIN",),
    "grok": ("FORMSUBSTRATE_GROK_BIN",),
    "opencode": ("FORMSUBSTRATE_OPENCODE_BIN",),
    "ollama": ("FORMSUBSTRATE_OLLAMA_BIN",),
}


def vendor_dirs() -> list[Path]:
    found = []
    raw = os.environ.get(BIN_ENV, "")
    if raw:
        found.append(Path(raw).expanduser())
    bundled = getattr(sys, "_MEIPASS", "")
    if bundled:
        found.append(Path(bundled) / "bin")
    return found


def find_bin(name: str) -> str | None:
    for folder in vendor_dirs():
        for candidate in (folder / name, folder / f"{name}.exe"):
            if candidate.is_file() and os.access(candidate, os.X_OK):
                return str(candidate)
    return shutil.which(name) or shutil.which(name, path=wide_path())


def wide_path() -> str:
    from app.core import config
    from app.services import agent_lookup

    if config.is_android():
        return os.environ.get("PATH", "")
    return agent_lookup.child_env(None, shell_timeout=SHELL_WAIT)["PATH"]


def find_agent(program: str = "claude") -> str | None:
    from app.core import config
    from app.services import agent_programs

    if config.is_android():
        return None
    return agent_programs.locate(program).path


def agent_env(env: dict[str, str], path: str | None = None) -> dict[str, str]:
    from app.services import agent_lookup

    kept = frozenset(key for key in env if key.startswith("CLAUDE"))
    return agent_lookup.child_env(path, base=env, shell_timeout=SHELL_WAIT, keep=kept)


def agent_argv(argv: list[str], env: dict | None = None) -> list[str]:
    from app.services import agent_lookup

    if not agent_lookup.windows():
        return list(argv)
    return windows_argv(argv, env)


def windows_argv(argv: list[str], env: dict | None = None) -> list[str]:
    """How a program is started on Windows, through the family's starter: an npm, pnpm or bun .cmd shim runs as its
    script or program with no cmd.exe; any other .cmd or .bat goes through cmd.exe only with words it passes unchanged,
    and raises agent_lookup.CommandLineRefused otherwise; anything else is started as it is."""
    from app.services import agent_lookup

    return agent_lookup.start_argv([str(word) for word in argv], env, platform="win32")


def note_file(text: str, folder: Path | None = None) -> str:
    prefix = ".formsubstrate-" if folder is not None else ""
    if folder is None:
        from app.core import config

        folder = config.data_dir() / NOTES_NAME
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        now = time.time()
        for old in folder.glob("note-*.txt"):
            try:
                if now - old.stat().st_mtime > NOTE_KEEP:
                    old.unlink()
            except OSError:
                continue
    path = folder / f"{prefix}note-{secrets.token_hex(8)}.txt"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write(text)
    return str(path)


def drop_note(path: str | None) -> None:
    if path:
        try:
            os.unlink(path)
        except OSError:
            return


def with_note(build, note: str, env: dict | None = None, folder: str | None = None) -> tuple[list[str], str | None]:
    """The words that start Claude Code with an appended system note, and the note file to remove when it ends (or None).
    The note goes inline while the start takes it; on Windows, when cmd.exe would refuse or change it, it goes in a
    private file passed with --append-system-prompt-file, and when that path would be refused too, in a private file
    in the working folder passed by its relative name."""
    from app.services import agent_lookup

    try:
        return agent_argv(build(["--append-system-prompt", note]), env), None
    except agent_lookup.CommandLineRefused:
        if not agent_lookup.windows():
            raise
    path = note_file(note)
    try:
        return agent_argv(build(["--append-system-prompt-file", path]), env), path
    except agent_lookup.CommandLineRefused:
        drop_note(path)
        if not folder:
            raise
    path = note_file(note, Path(folder))
    try:
        return agent_argv(build(["--append-system-prompt-file", os.path.basename(path)]), env), path
    except agent_lookup.CommandLineRefused:
        drop_note(path)
        raise


def warm() -> None:
    import threading

    threading.Thread(target=wide_path, name="formsubstrate-path-warm", daemon=True).start()
