from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlsplit

OPENCODE_LEGACY = "https://opencode.ai/zen/v1"
OPENCODE_MODELS = "https://opencode.ai/inference/v1/models"
OPENCODE_MESSAGES = "https://opencode.ai/inference/anthropic/v1/messages"
PLAIN_ID = re.compile(r"^[a-z0-9-]{1,40}$")
LOOPBACK = re.compile(r"^http://(127\.0\.0\.1|localhost|\[::1\])(:\d+)?(/|$)")


@dataclass(frozen=True)
class Preset:
    id: str
    name: str
    base_url: str
    local: bool = False


PRESETS = (
    Preset("opencode-zen", "OpenCode", "https://opencode.ai/inference/openai/v1"),
    Preset("opencode-go", "OpenCode Go", "https://opencode.ai/zen/go/v1"),
    Preset("anthropic", "Anthropic", "https://api.anthropic.com/v1"),
    Preset("openai", "OpenAI", "https://api.openai.com/v1"),
    Preset("xai", "xAI", "https://api.x.ai/v1"),
    Preset("google", "Google", "https://generativelanguage.googleapis.com/v1beta/openai"),
    Preset("openrouter", "OpenRouter", "https://openrouter.ai/api/v1"),
    Preset("ollama", "Ollama", "http://127.0.0.1:11434/v1", True),
    Preset("lmstudio", "LM Studio", "http://127.0.0.1:1234/v1", True),
)


def preset(pid: str) -> Preset | None:
    return next((p for p in PRESETS if p.id == pid), None)


def key_ref(pid: str) -> str:
    return f"provider:{pid}"


def _entry(p: Preset) -> dict:
    return {"id": p.id, "kind": "preset", "name": p.name, "base_url": p.base_url, "model": "", "key_ref": key_ref(p.id)}


def editable(row: dict) -> bool:
    known = preset(row["id"])
    return row["kind"] == "custom" or bool(known and known.local)


def allowed(base: str, row: dict) -> bool:
    return base.startswith("https://") or (editable(row) and base.startswith("http://"))


def normalised(raw: object) -> dict:
    """Every preset once with its own address (a local preset keeps the address given, OpenCode keeps a stored /zen/v1),
    custom entries kept, unknown and repeated ids dropped, and an active id that exists."""
    data = raw if isinstance(raw, dict) else {}
    seen: set[str] = set()
    out: list[dict] = []
    for row in data.get("list") or []:
        if not isinstance(row, dict):
            continue
        pid = str(row.get("id") or "")
        known = preset(pid)
        if pid in seen or not PLAIN_ID.match(pid) or (not known and row.get("kind") != "custom"):
            continue
        seen.add(pid)
        base = str(row.get("base_url") or "").strip().rstrip("/")
        item = {"id": pid, "kind": "custom", "name": str(row.get("name") or "").strip()[:80] or "My provider", "base_url": base,
                "model": str(row.get("model") or "").strip()[:200], "key_ref": key_ref(pid)}
        if known:
            item["kind"], item["name"] = "preset", known.name
            if not base or not (known.local or (pid == "opencode-zen" and base == OPENCODE_LEGACY)):
                item["base_url"] = known.base_url
        out.append(item)
    out.extend(_entry(p) for p in PRESETS if p.id not in seen)
    order = {p.id: i for i, p in enumerate(PRESETS)}
    out.sort(key=lambda r: order.get(r["id"], len(order)))
    active = str(data.get("active") or "")
    return {"active": active if any(r["id"] == active for r in out) else PRESETS[0].id, "list": out}


def find(data: dict, pid: str | None = None) -> dict | None:
    want = pid or data.get("active")
    return next((r for r in data["list"] if r["id"] == want), None)


def new_custom_id(data: dict) -> str:
    n = 1
    while any(r["id"] == f"custom-{n}" for r in data["list"]):
        n += 1
    return f"custom-{n}"


def from_address(data: dict, base: str) -> dict | None:
    """The entry a legacy single address belongs to: a preset with that address (a local one on any loopback name)."""
    clean = base.strip().rstrip("/")
    port = urlsplit(clean).port if LOOPBACK.match(clean) else None
    for row in data["list"]:
        known = preset(row["id"])
        if known and (clean == known.base_url or (known.local and port is not None and port == urlsplit(known.base_url).port)):
            return row
    return None


def says_anthropic(entry: dict) -> bool:
    api = entry.get("api")
    if entry.get("recommended_api") == "messages" or (isinstance(api, dict) and "messages" in api):
        return True
    return any("anthropic" in str(entry.get(k) or "").lower() for k in ("owned_by", "provider", "type", "format"))


def wire(row: dict, model: str, messages_models: set[str]) -> str:
    """Which API answers this model: Anthropic's Messages for Anthropic; for OpenCode, Responses for gpt- models and
    Messages for models its list marks Anthropic-compatible; chat completions for everything else."""
    if row["id"] == "anthropic":
        return "messages"
    if row["id"] != "opencode-zen":
        return "chat"
    if model.startswith("gpt-"):
        return "responses"
    return "messages" if model in messages_models else "chat"


def address(row: dict, path: str) -> str:
    base = row["base_url"]
    if row["id"] == "opencode-zen" and base != OPENCODE_LEGACY:
        if path == "/models":
            return OPENCODE_MODELS
        if path == "/messages":
            return OPENCODE_MESSAGES
    return base + path


def headers(row: dict, path: str, key: str | None) -> dict:
    out = {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "formsubstrate"}
    anthropic = row["id"] == "anthropic" or path == "/messages"
    if anthropic:
        out["anthropic-version"] = "2023-06-01"
    if key:
        if anthropic:
            out["x-api-key"] = key
        if row["id"] != "anthropic":
            out["Authorization"] = f"Bearer {key}"
    return out
