import os
import re
import shutil
from pathlib import Path

BATCH_ENDINGS = (".cmd", ".bat")
SHIM_MAX = 16_384
SHIM_TARGET_RE = re.compile(r'"%(?:~dp0|dp0%)\\([^"%*?<>|]+\.(?:js|cjs|mjs))"\s+%\*', re.IGNORECASE)
CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
ALWAYS_UNSAFE = ('"', "%")
UNQUOTED_UNSAFE = frozenset("&|<>^()!")


class Refused(ValueError):
    pass


def is_batch(program: str) -> bool:
    return program.lower().endswith(BATCH_ENDINGS)


def shim_target(shim: str) -> str | None:
    try:
        with open(shim, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read(SHIM_MAX)
    except OSError:
        return None
    found = SHIM_TARGET_RE.findall(text)
    if len(set(found)) != 1:
        return None
    script = Path(shim).parent / Path(*found[0].replace("\\", "/").split("/"))
    return str(script) if script.is_file() else None


def _node(shim: str, env: dict | None) -> str | None:
    beside = Path(shim).parent / "node.exe"
    if beside.is_file():
        return str(beside)
    path = (env or os.environ).get("PATH")
    return shutil.which("node", path=path) if path is not None else shutil.which("node")


def direct_argv(words: list[str], env: dict | None = None) -> list[str] | None:
    script = shim_target(words[0])
    if not script:
        return None
    node = _node(words[0], env)
    if not node:
        return None
    return [node, script, *words[1:]]


def _quoted(word: str) -> bool:
    return not word or " " in word or "\t" in word


def check_words(words: list[str]) -> None:
    kept = bool(words) and not _quoted(words[0])
    for word in words:
        if CONTROL_RE.search(word):
            raise Refused("a batch program cannot take an argument holding a line break or another control character")
        if any(mark in word for mark in ALWAYS_UNSAFE):
            raise Refused("a batch program cannot take an argument holding a double quote or a percent sign")
        if not (kept and _quoted(word)) and any(ch in UNQUOTED_UNSAFE for ch in word):
            raise Refused("a batch program cannot take an argument holding & | < > ^ ( ) or ! unless the argument holds a space and the program's path does not")


def batch_argv(words: list[str], env: dict | None = None) -> list[str]:
    direct = direct_argv(words, env)
    if direct:
        return direct
    check_words(words)
    comspec = (env or os.environ).get("COMSPEC") or os.environ.get("COMSPEC") or "cmd.exe"
    return [comspec, "/d", "/v:off", "/c", *words]
