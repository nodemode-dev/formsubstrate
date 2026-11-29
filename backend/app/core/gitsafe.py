import os
import subprocess

BASE = ["core.fsmonitor=false"]
UNTRUSTED = ["diff.ignoreSubmodules=dirty"]
QUERY = ["config", "--show-scope", "--name-only", "--get-regexp", r"^(filter\..+\.(clean|smudge|process)|gpg(\..+)?\.program|submodule\..+\.ignore)$"]
SUBMODULE_QUERY = ["config", "--name-only", "--get-regexp", r"^submodule\..+\.ignore$"]
GITMODULES = ".gitmodules"
GITMODULES_BLOBS = ":.gitmodules\nHEAD:.gitmodules\n"
REPO_SCOPES = ("local", "worktree")
LOOKUP_TIMEOUT = 5


def query_argv(git: str) -> list[str]:
    return [git, *flags(BASE), *QUERY]


def flags(configs: list[str]) -> list[str]:
    return [word for entry in configs for word in ("-c", entry)]


def config_env(configs: list[str | tuple[str, str]], base: dict | None = None) -> dict[str, str]:
    current = os.environ if base is None else base
    try:
        start = max(0, int(current.get("GIT_CONFIG_COUNT") or 0))
    except ValueError:
        start = 0
    extra: dict[str, str] = {}
    for at, entry in enumerate(configs, start):
        key, value = entry if isinstance(entry, tuple) else _split(entry)
        extra[f"GIT_CONFIG_KEY_{at}"] = key
        extra[f"GIT_CONFIG_VALUE_{at}"] = value
    extra["GIT_CONFIG_COUNT"] = str(start + len(configs))
    return extra


def _split(entry: str) -> tuple[str, str]:
    key, _, value = entry.rpartition("=")
    return key, value


def child_env(configs: list[str | tuple[str, str]], base: dict | None = None) -> dict[str, str]:
    current = dict(os.environ if base is None else base)
    return {**current, **config_env(configs, current)}


def _entries(name: str) -> list[str]:
    if name.startswith("filter."):
        driver = name[len("filter."):].rsplit(".", 1)[0]
        return [f"filter.{driver}.{key}=" for key in ("clean", "smudge", "process")] + [f"filter.{driver}.required=false"]
    if name.startswith("submodule."):
        return [f"{name}=dirty"]
    return [f"{name}="]


def overrides(listing: str, scoped: bool = True) -> list[str]:
    found: list[str] = []
    for line in listing.splitlines():
        scope, _, name = line.partition("\t") if scoped else ("local", "", line)
        if scope not in REPO_SCOPES or not name:
            continue
        found += [entry for entry in _entries(name) if entry not in found]
    return found


def _top(root: str) -> str | None:
    here = os.path.realpath(root)
    while True:
        if os.path.lexists(os.path.join(here, ".git")):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            return None
        here = parent


def _run(argv: list[str], root: str, env: dict | None, given: str | None = None) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(argv, cwd=root, env=env, input=given, stdin=None if given is not None else subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="surrogateescape", timeout=LOOKUP_TIMEOUT, check=False)
    except (OSError, subprocess.SubprocessError):
        return None


def _gitmodules_source(git: str, root: str, env: dict | None) -> list[str] | None:
    top = _top(root)
    if top and os.path.isfile(os.path.join(top, GITMODULES)):
        return ["-f", os.path.join(top, GITMODULES)]
    done = _run([git, *flags(BASE), "cat-file", "--batch-check=%(objectname) %(objecttype)"], root, env, GITMODULES_BLOBS)
    for line in (done.stdout if done else "").splitlines():
        oid, _, kind = line.partition(" ")
        if kind == "blob":
            return [f"--blob={oid}"]
    return None


def repo_configs(git: str, root: str, env: dict | None = None) -> list[str]:
    done = _run(query_argv(git), root, env)
    found = [*BASE, *UNTRUSTED, *overrides(done.stdout if done else "")]
    source = _gitmodules_source(git, root, env)
    if source:
        listed = _run([git, *flags(BASE), "config", *source, *SUBMODULE_QUERY[1:]], root, env)
        found += [entry for entry in overrides(listed.stdout if listed else "", scoped=False) if entry not in found]
    return found
