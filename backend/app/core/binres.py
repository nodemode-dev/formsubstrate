import os
import shutil
import sys
from pathlib import Path

BIN_ENV = "FORMSUBSTRATE_BIN_DIR"
SHELL_WAIT = 10.0
AGENT_OVERRIDES = {
    "claude": ("FORMSUBSTRATE_CLAUDE_BIN",),
    "codex": ("FORMSUBSTRATE_CODEX_BIN",),
    "cursor": ("FORMSUBSTRATE_CURSOR_BIN",),
    "antigravity": ("FORMSUBSTRATE_ANTIGRAVITY_BIN",),
    "grok": ("FORMSUBSTRATE_GROK_BIN",),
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
    from app.services import agent_lookup

    return agent_lookup.child_env(None, shell_timeout=SHELL_WAIT)["PATH"]


def find_agent(program: str = "claude") -> str | None:
    from app.services import agent_programs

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


def warm() -> None:
    import threading

    threading.Thread(target=wide_path, name="formsubstrate-path-warm", daemon=True).start()
