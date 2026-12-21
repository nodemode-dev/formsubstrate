import json
import os
import urllib.parse
from typing import Any, Awaitable, Callable, Optional

import httpx

from app.core import config
from app.services import key_index, providers, secret_store

LEGACY_KEY = "cogentics-api-key"
LEGACY_DEFAULT = {"provider": "openrouter", "model": "openrouter/auto"}
NAMED = ("openrouter", "ollama", "lmstudio")
NO_KEY = ("ollama", "lmstudio")
MODEL_MAX = 200
KEY_MAX = 4096
MAX_TOKENS = 8192
OnDelta = Callable[[str], Awaitable[None]]


class LLMNotConfigured(Exception):
    pass


class ProviderRefused(Exception):
    def __init__(self, status: int, detail: str) -> None:
        super().__init__(detail)
        self.status = status
        self.detail = detail


def _file():
    return config.data_dir() / "cogentics-provider.json"


def _read() -> dict:
    try:
        raw = json.loads(_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return raw if isinstance(raw, dict) else {}


def _write(data: dict) -> None:
    target = _file()
    temp = target.with_name(target.name + ".tmp")
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=1)
    os.replace(temp, target)


def migrated(raw: dict) -> tuple[dict, Optional[str]]:
    if isinstance(raw.get("providers"), dict):
        return {"providers": providers.normalised(raw["providers"])}, None
    data = providers.normalised({})
    if not raw:
        return {"providers": data}, None
    old = str(raw.get("provider") or "")
    base = str(raw.get("base_url") or "").strip().rstrip("/")
    model = str(raw.get("model") or "").strip()[:MODEL_MAX]
    row = providers.find(data, old) if old in NAMED else (providers.from_address(data, base) if base else None)
    if row is None and base:
        row = {"id": providers.new_custom_id(data), "kind": "custom", "name": "My provider", "base_url": base, "model": "", "key_ref": ""}
        row["key_ref"] = providers.key_ref(row["id"])
        data["list"].append(row)
    if row is None:
        return {"providers": data}, None
    if base and providers.editable(row):
        row["base_url"] = base
    row["model"] = model
    data["active"] = row["id"]
    return {"providers": data}, row["id"]


def open_keys() -> list[str]:
    raw = _read()
    legacy = secret_store.get(LEGACY_KEY)
    if not raw and legacy:
        raw = dict(LEGACY_DEFAULT)
    data, moved = migrated(raw)
    notes: list[str] = []
    if legacy and moved:
        if not secret_store.get(providers.key_ref(moved)):
            secret_store.put(providers.key_ref(moved), legacy)
        secret_store.delete(LEGACY_KEY)
        notes.append(f"the model key moved to the {moved} provider")
    if data != raw:
        _write(data)
        notes.append("the model provider setting is in the providers shape")
    return notes


def _check_address(base_url: str, row: dict) -> str:
    base = base_url.strip().rstrip("/")
    parsed = urllib.parse.urlparse(base)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ProviderRefused(422, "the address must be an http:// or https:// address, such as http://127.0.0.1:11434/v1 for Ollama")
    if not providers.allowed(base, row):
        raise ProviderRefused(422, f"{row['name']}'s address must start with https://")
    return base


class Client:
    def __init__(self) -> None:
        self._data: Optional[dict] = None
        self._messages_models: dict[str, set[str]] = {}

    def _load(self) -> dict:
        if self._data is None:
            self._data = migrated(_read())[0]
        return self._data

    def _save(self) -> None:
        self._data = migrated(self._load())[0]
        _write(self._data)

    def _row(self, pid: Optional[str] = None) -> dict:
        row = providers.find(self._load()["providers"], pid)
        if row is None:
            raise ProviderRefused(404, f"there is no provider called {pid}")
        return row

    @property
    def provider(self) -> str:
        return self._row()["id"]

    @property
    def kind(self) -> str:
        return self._row()["kind"]

    @property
    def base_url(self) -> str:
        return self._row()["base_url"]

    @property
    def model(self) -> str:
        return self._row()["model"]

    @property
    def api_key(self) -> Optional[str]:
        return secret_store.get(self._row()["key_ref"])

    def _has_key(self, row: dict) -> bool:
        return row["key_ref"] in secret_store.names()

    @property
    def configured(self) -> bool:
        row = self._row()
        if not row["base_url"] or not row["model"]:
            return False
        if row["id"] in NO_KEY or row["kind"] == "custom":
            return True
        try:
            return self._has_key(row)
        except secret_store.StoreError:
            return True

    def apply(self, *, provider: str = "", base_url: str = "", model: str = "", api_key: str = "", name: str = "") -> None:
        row = self._row(provider or None)
        model = model.strip()
        if len(model) > MODEL_MAX:
            raise ProviderRefused(422, "the model name is too long")
        if base_url.strip() and providers.editable(row):
            row["base_url"] = _check_address(base_url, row)
        if name.strip() and row["kind"] == "custom":
            row["name"] = name.strip()[:80]
        row["model"] = model
        self._keep_key(row, api_key)
        self._load()["providers"]["active"] = row["id"]
        self._save()

    def add_custom(self, *, name: str, base_url: str, model: str = "", api_key: str = "") -> None:
        data = self._load()["providers"]
        pid = providers.new_custom_id(data)
        row = {"id": pid, "kind": "custom", "name": name.strip()[:80] or "My provider", "base_url": "", "model": model.strip()[:MODEL_MAX], "key_ref": providers.key_ref(pid)}
        row["base_url"] = _check_address(base_url, row)
        self._keep_key(row, api_key)
        data["list"].append(row)
        data["active"] = pid
        self._save()

    def remove(self, pid: str) -> None:
        row = self._row(pid)
        if row["kind"] != "custom":
            raise ProviderRefused(422, f"{row['name']} is one of the presets and stays in the list")
        secret_store.delete(row["key_ref"])
        data = self._load()["providers"]
        data["list"] = [r for r in data["list"] if r["id"] != pid]
        self._save()

    def _keep_key(self, row: dict, api_key: str) -> None:
        key = api_key.strip()
        if not key:
            return
        if len(key) > KEY_MAX or any(ch.isspace() for ch in key):
            raise ProviderRefused(422, "that does not look like an API key")
        secret_store.put(row["key_ref"], key)

    def forget_key(self) -> None:
        secret_store.delete(self._row()["key_ref"])

    def snapshot(self) -> dict:
        active = self._row()
        problem = ""
        rows = []
        try:
            held = set(secret_store.names())
            store = secret_store.where()["backend"]
        except secret_store.StoreError as error:
            held, store, problem = set(), "", str(error)
        for row in self._load()["providers"]["list"]:
            rows.append({k: row[k] for k in ("id", "kind", "name", "base_url", "model")} | {"has_key": row["key_ref"] in held, "editable": providers.editable(row)})
        return {"provider": active["id"], "name": active["name"], "kind": active["kind"], "base_url": active["base_url"], "model": active["model"],
                "last4": key_index.last4(active["key_ref"]) if active["key_ref"] in held else "", "configured": self.configured, "has_key": active["key_ref"] in held, "key_error": problem, "store": store, "list": rows}

    def snapshot_row(self, pid: str) -> dict:
        return dict(self._row(pid))

    def address(self, path: str) -> str:
        return providers.address(self._row(), path)

    def headers(self, path: str = "/chat/completions") -> dict:
        row = self._row()
        h = providers.headers(row, path, self.api_key)
        if row["id"] == "openrouter":
            h["HTTP-Referer"] = "http://localhost:5650"
            h["X-Title"] = "Substrate"
        return h

    async def models(self) -> list[str]:
        row = self._row()
        async with httpx.AsyncClient(timeout=10) as client:
            res = await client.get(self.address("/models"), headers=self.headers("/models"))
        res.raise_for_status()
        body = res.json()
        data = body.get("data") or body.get("models") or []
        items = [m for m in data if isinstance(m, dict) and (m.get("id") or m.get("name"))] if isinstance(data, list) else []
        ids = [str(m.get("id") or m.get("name")).removeprefix("models/") for m in items]
        self._messages_models[row["base_url"]] = {i for i, m in zip(ids, items) if row["id"] == "anthropic" or providers.says_anthropic(m)}
        return sorted(dict.fromkeys(ids))[:500]

    async def test_connection(self) -> dict:
        row = self._row()
        if not row["base_url"]:
            return {"ok": False, "detail": "no address set for this provider"}
        try:
            return {"ok": True, "models": await self.models()}
        except secret_store.StoreError as error:
            return {"ok": False, "detail": f"the key store cannot be read: {error}"}
        except httpx.HTTPStatusError as error:
            return {"ok": False, "detail": f"HTTP {error.response.status_code}"}
        except (httpx.HTTPError, ValueError) as error:
            return {"ok": False, "detail": str(error)}

    async def _wire(self) -> str:
        row = self._row()
        if row["id"] == "opencode-zen" and row["base_url"] not in self._messages_models and not row["model"].startswith("gpt-"):
            try:
                await self.models()
            except (httpx.HTTPError, ValueError):
                self._messages_models[row["base_url"]] = set()
        return providers.wire(row, row["model"], self._messages_models.get(row["base_url"], set()))

    def _payload(self, messages: list[dict], tools: Optional[list[dict]], temperature: float,
                 stream: bool, model: Optional[str]) -> dict:
        payload: dict[str, Any] = {"model": model or self.model, "messages": messages, "temperature": temperature}
        if tools:
            payload["tools"] = tools
        if stream:
            payload["stream"] = True
            if self.provider == "openrouter":
                payload["stream_options"] = {"include_usage": True}
        return payload

    async def _other(self, way: str, messages: list[dict], tools: Optional[list[dict]], temperature: float, model: Optional[str]) -> dict[str, Any]:
        served = model or self.model
        if way == "messages":
            system, conv = _to_anthropic(messages)
            body: dict[str, Any] = {"model": served, "max_tokens": MAX_TOKENS, "temperature": min(1.0, temperature), "messages": conv}
            if system:
                body["system"] = system
            if tools:
                body["tools"] = [{"name": t["function"]["name"], "description": t["function"].get("description", ""), "input_schema": t["function"].get("parameters") or {"type": "object"}} for t in tools]
            path = "/messages"
        else:
            system, conv = _to_responses(messages)
            body = {"model": served, "input": conv, "max_output_tokens": MAX_TOKENS}
            if system:
                body["instructions"] = system
            if tools:
                body["tools"] = [{"type": "function", "name": t["function"]["name"], "description": t["function"].get("description", ""), "parameters": t["function"].get("parameters") or {"type": "object"}} for t in tools]
            path = "/responses"
        async with httpx.AsyncClient(timeout=180) as client:
            res = await client.post(self.address(path), headers=self.headers(path), json=body)
            res.raise_for_status()
            data = res.json()
        used = data.get("usage") or {}
        msg: dict[str, Any] = {"role": "assistant", "content": None}
        calls: list[dict] = []
        if way == "messages":
            blocks = data.get("content") or []
            msg["content"] = "".join(str(b.get("text") or "") for b in blocks if b.get("type") == "text") or None
            calls = [{"id": str(b.get("id") or f"call_{i}"), "type": "function", "function": {"name": str(b.get("name") or ""), "arguments": json.dumps(b.get("input") or {})}}
                     for i, b in enumerate(blocks) if b.get("type") == "tool_use"]
        else:
            items = data.get("output") or []
            msg["content"] = "".join(str(c.get("text") or "") for it in items if it.get("type") == "message" for c in it.get("content") or [] if c.get("type") == "output_text") or None
            calls = [{"id": str(it.get("call_id") or it.get("id") or f"call_{i}"), "type": "function", "function": {"name": str(it.get("name") or ""), "arguments": str(it.get("arguments") or "{}")}}
                     for i, it in enumerate(items) if it.get("type") == "function_call"]
        if calls:
            msg["tool_calls"] = calls
        msg["_usage"] = {"prompt_tokens": int(used.get("input_tokens") or 0), "completion_tokens": int(used.get("output_tokens") or 0)}
        msg["_model"] = data.get("model") or served
        return msg

    async def chat(self, messages: list[dict], tools: Optional[list[dict]] = None,
                   temperature: float = 0.3, model: Optional[str] = None) -> dict[str, Any]:
        if not self.configured:
            raise LLMNotConfigured("configure a model provider")
        way = await self._wire()
        if way != "chat":
            return await self._other(way, messages, tools, temperature, model)
        async with httpx.AsyncClient(timeout=120) as client:
            res = await client.post(self.address("/chat/completions"), headers=self.headers(),
                                    json=self._payload(messages, tools, temperature, False, model))
            res.raise_for_status()
            data = res.json()
        msg = data["choices"][0]["message"]
        if isinstance(msg, dict):
            msg["_usage"] = data.get("usage") or {}
            msg["_model"] = data.get("model") or (model or self.model)
        return msg

    async def stream_chat(self, messages: list[dict], tools: Optional[list[dict]] = None,
                          temperature: float = 0.3, on_delta: Optional[OnDelta] = None,
                          model: Optional[str] = None) -> dict[str, Any]:
        if not self.configured:
            raise LLMNotConfigured("configure a model provider")
        way = await self._wire()
        if way != "chat":
            msg = await self._other(way, messages, tools, temperature, model)
            if msg.get("content") and on_delta:
                await on_delta(msg["content"])
            return msg
        parts: list[str] = []
        calls: dict[int, dict] = {}
        usage: dict = {}
        served = model or self.model
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream("POST", self.address("/chat/completions"), headers=self.headers(),
                                     json=self._payload(messages, tools, temperature, True, model)) as res:
                res.raise_for_status()
                if "text/event-stream" not in res.headers.get("content-type", ""):
                    data = json.loads(await res.aread())
                    msg = data["choices"][0]["message"]
                    if msg.get("content") and on_delta:
                        await on_delta(msg["content"])
                    msg["_usage"] = data.get("usage") or {}
                    msg["_model"] = data.get("model") or served
                    return msg
                async for raw in res.aiter_lines():
                    line = raw.strip()
                    if not line.startswith("data:"):
                        continue
                    line = line[5:].strip()
                    if line == "[DONE]":
                        break
                    try:
                        chunk = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if chunk.get("usage"):
                        usage = chunk["usage"]
                    if chunk.get("model"):
                        served = chunk["model"]
                    text = _delta(chunk, calls)
                    if text:
                        parts.append(text)
                        if on_delta:
                            await on_delta(text)
        msg: dict[str, Any] = {"role": "assistant", "content": "".join(parts) or None}
        if calls:
            msg["tool_calls"] = [calls[i] for i in sorted(calls)]
        msg["_usage"] = usage
        msg["_model"] = served
        return msg


def _text(content) -> str:
    if isinstance(content, str):
        return content
    return "\n".join(str(p.get("text") or "") for p in content or [] if isinstance(p, dict) and p.get("type") == "text")


def _to_anthropic(messages: list) -> tuple[str, list]:
    system, out = [], []
    for m in messages:
        role, content = m.get("role"), m.get("content")
        if role == "system":
            system.append(_text(content))
            continue
        if role == "tool":
            block = {"type": "tool_result", "tool_use_id": str(m.get("tool_call_id") or ""), "content": _text(content)}
            if out and out[-1]["role"] == "user" and isinstance(out[-1]["content"], list) and all(b.get("type") == "tool_result" for b in out[-1]["content"]):
                out[-1]["content"].append(block)
            else:
                out.append({"role": "user", "content": [block]})
            continue
        blocks: list = []
        text = _text(content)
        if text:
            blocks.append({"type": "text", "text": text})
        for call in m.get("tool_calls") or []:
            fn = call.get("function") or {}
            try:
                args = json.loads(fn.get("arguments") or "{}")
            except ValueError:
                args = {}
            blocks.append({"type": "tool_use", "id": str(call.get("id") or ""), "name": str(fn.get("name") or ""), "input": args if isinstance(args, dict) else {}})
        out.append({"role": "assistant" if role == "assistant" else "user", "content": blocks or [{"type": "text", "text": ""}]})
    return "\n\n".join(s for s in system if s), out


def _to_responses(messages: list) -> tuple[str, list]:
    system, out = [], []
    for m in messages:
        role, content = m.get("role"), m.get("content")
        if role == "system":
            system.append(_text(content))
        elif role == "tool":
            out.append({"type": "function_call_output", "call_id": str(m.get("tool_call_id") or ""), "output": _text(content)})
        elif role == "assistant":
            if content:
                out.append({"role": "assistant", "content": _text(content)})
            for call in m.get("tool_calls") or []:
                fn = call.get("function") or {}
                out.append({"type": "function_call", "call_id": str(call.get("id") or ""), "name": str(fn.get("name") or ""), "arguments": str(fn.get("arguments") or "{}")})
        else:
            out.append({"role": "user", "content": [{"type": "input_text", "text": _text(content)}]})
    return "\n\n".join(s for s in system if s), out


def _delta(chunk: dict, calls: dict):
    choices = chunk.get("choices") or []
    if not choices:
        return None
    delta = choices[0].get("delta") or {}
    for tc in delta.get("tool_calls") or []:
        cur = calls.setdefault(tc.get("index", 0), {"id": "", "type": "function", "function": {"name": "", "arguments": ""}})
        if tc.get("id"):
            cur["id"] = tc["id"]
        fn = tc.get("function") or {}
        if fn.get("name"):
            cur["function"]["name"] = fn["name"]
        if fn.get("arguments"):
            cur["function"]["arguments"] += fn["arguments"]
    return delta.get("content")


client = Client()
