import hashlib
import json
import re
import sys
from pathlib import Path

USAGE = "usage: agents.py sync [--check] [--root DIR]"
REFERENCE = Path(".claude") / "skills" / "formsubstrate-harness" / "references" / "tools.md"
MANIFEST = Path("agents") / "manifest.json"
DOCK = {
    "present": True,
    "positions": ["bottom"],
    "tabs": ["shell", "claude", "codex", "cursor", "antigravity", "grok", "opencode", "ollama"],
}
LOOKUP = Path("backend") / "app" / "services" / "agent_lookup.py"
LOOKUP_HASHES = {"1.1.0": "313fcd40541199c920314516026a0b225aeb4915e9a5dc26bf51d1ba05f1da8e",
                 "1.2.0": "83cce4f6826747d70ade7f0340e69602187ca27b8e386e0f913ac06b5bfd911b"}   # the family's record (FormVis setup/agents.py): the SHA-256 of the shared finder at the version this repository carries


def lookup_problem(root: Path) -> str | None:
    """Why the shared finder is not the recorded copy, or None when it is. It changes only as a whole new version."""
    shown = LOOKUP.as_posix()
    try:
        raw = (root / LOOKUP).read_bytes()
    except OSError:
        return f"{shown} is missing (the family's shared finder for agent programs)"
    said = re.search(rb'^VERSION = "([^"\r\n]+)"\r?$', raw, re.M)
    version = said.group(1).decode("ascii", "replace") if said else "unknown"
    if LOOKUP_HASHES.get(version) != hashlib.sha256(raw).hexdigest():
        return f"{shown} does not match the hash recorded for version {version}; copy the family's file unchanged and record its hash here"
    return None


def tools(root: Path) -> list[dict]:
    sys.path.insert(0, str(root / "backend"))
    from app.services.mcp_tools import TOOLS

    return TOOLS


def hints(annotations: dict) -> str:
    return ", ".join(f"`{key}` {json.dumps(value)}" for key, value in annotations.items() if key != "title") or "none"


def reference(items: list[dict]) -> str:
    out = [
        "# Substrate MCP tools",
        "",
        "Generated from `TOOLS` in `backend/app/services/mcp_tools.py` by `./formsubstrate agents sync`; do not edit by hand. `./formsubstrate agents sync --check` fails when this file and `TOOLS` differ.",
        "",
        "## Contents",
        "",
    ]
    out += [f"- `{tool['name']}`: {tool['title']}" for tool in items]
    out.append("")
    for tool in items:
        out += [
            f"## {tool['name']}",
            "",
            f"Title: {tool['title']}",
            "",
            tool["description"],
            "",
            f"Annotations: {hints(tool.get('annotations', {}))}",
            "",
            "Input schema:",
            "",
            "```json",
            json.dumps(tool["inputSchema"], indent=2, ensure_ascii=False),
            "```",
            "",
        ]
    return "\n".join(out)


def launch_line(root: Path) -> dict | None:
    sys.path.insert(0, str(root / "backend"))
    import engine_start

    entry = (root / "backend" / "formsubstrate_engine.py").read_text(encoding="utf-8")
    freeze = (root / "setup" / "freeze_backend").read_text(encoding="utf-8")
    program = re.search(r"--onedir --name (\S+-engine)\b", freeze)
    answers = re.search(r'engine_start\.prepare\(\["--mcp"\]\)', entry) and '"--mcp" in sys.argv' in entry
    return {"binary": program.group(1), "args": list(engine_start.MCP_WORDS[0])} if program and answers else None


def skill_entries(root: Path) -> list[dict]:
    found = []
    for folder in sorted(p for p in (root / ".claude" / "skills").iterdir() if (p / "SKILL.md").is_file()):
        subs = folder / "sub-skills"
        names = sorted(p.name for p in subs.iterdir() if (p / "SUB-SKILL.md").is_file()) if subs.is_dir() else []
        found.append({"name": folder.name, "sub_skills": names})
    return found


def manifest(root: Path) -> str:
    items = tools(root)
    launch = launch_line(root)
    body = {
        "format": "form-agent-manifest",
        "version": 1,
        "app": "formsubstrate",
        "mcp": {
            "tools": [tool["name"] for tool in items],
            "read_only": [tool["name"] for tool in items if tool["annotations"].get("readOnlyHint")],
            "approval_gated": [],
            "transports": ["stdio", "http"],
            **({"launch": launch} if launch else {}),
        },
        "skills": skill_entries(root),
        "dock": DOCK,
        "extensions": None,
    }
    return json.dumps(body, indent=2) + "\n"


def sync_manifest(root: Path, check: bool) -> int:
    target, want, shown = root / MANIFEST, manifest(root), MANIFEST.as_posix()
    if target.is_file() and target.read_text(encoding="utf-8") == want:
        print(f"[formsubstrate] agents: {shown} is in step")
        return 0
    if check:
        print(f"[formsubstrate] agents: {shown} is out of step with the code; run ./formsubstrate agents sync and commit the result", file=sys.stderr)
        return 1
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(want, encoding="utf-8", newline="\n")
    print(f"[formsubstrate] agents: wrote {shown}")
    return 0


def sync(root: Path, check: bool) -> int:
    target = root / REFERENCE
    want = reference(tools(root))
    have = target.read_text(encoding="utf-8") if target.is_file() else None
    shown = REFERENCE.as_posix()
    if check:
        problem = lookup_problem(root)
        if problem:
            print(f"[formsubstrate] agents: {problem}", file=sys.stderr)
            return 1
        if have == want:
            print(f"[formsubstrate] agents: {shown} matches TOOLS")
            return 0
        print(f"[formsubstrate] agents: {shown} differs from TOOLS in backend/app/services/mcp_tools.py; run ./formsubstrate agents sync and commit the result", file=sys.stderr)
        return 1
    if have == want:
        print(f"[formsubstrate] agents: {shown} already matches TOOLS")
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(want, encoding="utf-8", newline="\n")
    print(f"[formsubstrate] agents: wrote {shown}")
    return 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] != "sync":
        print(USAGE, file=sys.stderr)
        return 2
    rest = argv[1:]
    root = Path(__file__).resolve().parent.parent
    check = False
    while rest:
        arg = rest.pop(0)
        if arg == "--check":
            check = True
        elif arg == "--root" and rest:
            root = Path(rest.pop(0)).resolve()
        else:
            print(f"[formsubstrate] agents: unknown argument {arg}\n{USAGE}", file=sys.stderr)
            return 2
    return max(sync(root, check), sync_manifest(root, check))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
