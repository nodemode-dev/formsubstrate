import subprocess

BASE = ["core.fsmonitor=false"]
QUERY = ["config", "--show-scope", "--name-only", "--get-regexp", r"^(filter\..+\.(clean|smudge|process)|gpg(\..+)?\.program)$"]
REPO_SCOPES = ("local", "worktree")
LOOKUP_TIMEOUT = 5


def query_argv(git: str) -> list[str]:
    return [git, *flags(BASE), *QUERY]


def flags(configs: list[str]) -> list[str]:
    return [word for entry in configs for word in ("-c", entry)]


def overrides(listing: str) -> list[str]:
    found: list[str] = []
    for line in listing.splitlines():
        scope, _, name = line.partition("\t")
        if scope not in REPO_SCOPES or not name:
            continue
        if name.startswith("filter."):
            driver = name[len("filter."):].rsplit(".", 1)[0]
            entries = [f"filter.{driver}.{key}=" for key in ("clean", "smudge", "process")] + [f"filter.{driver}.required=false"]
        else:
            entries = [f"{name}="]
        found += [entry for entry in entries if entry not in found]
    return found


def repo_configs(git: str, root: str, env: dict | None = None) -> list[str]:
    try:
        done = subprocess.run(query_argv(git), cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=LOOKUP_TIMEOUT, check=False)
    except (OSError, subprocess.SubprocessError):
        return list(BASE)
    return [*BASE, *overrides(done.stdout)]
