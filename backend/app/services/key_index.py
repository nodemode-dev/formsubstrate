import json
import os
import tempfile
import threading

from app.core import config, form_secrets

FILE_NAME = "keys.json"
ADOPTED = ".adopted"

_held: dict[tuple[str, str], str] = {}
_lock = threading.RLock()


def _path():
    return config.data_dir() / FILE_NAME


def _at(name: str) -> tuple[str, str]:
    return str(config.data_dir()), name


def _read() -> dict:
    try:
        data = json.loads(_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _write(data: dict) -> None:
    fd, temp = tempfile.mkstemp(dir=_path().parent, prefix=".keys-", suffix=".tmp")
    try:
        os.chmod(temp, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle)
        os.replace(temp, _path())
    except BaseException:
        os.unlink(temp)
        raise


def note(name: str, value: str) -> None:
    with _lock:
        _held[_at(name)] = value
        data = _read()
        wanted = {"last4": value[-4:] if len(value) >= 8 and not value.startswith("{") else ""}
        if data.get(name) != wanted:
            _write({**data, name: wanted})


def _drop(name: str) -> None:
    _held.pop(_at(name), None)
    data = _read()
    if data.pop(name, None) is not None:
        _write(data)


def adopt(store: form_secrets.Store) -> None:
    with _lock:
        data = _read()
        if data.get(ADOPTED) is not True:
            _write({**{name: {"last4": ""} for name in store.names()}, **data, ADOPTED: True})


def put(store: form_secrets.Store, name: str, value: str) -> None:
    with _lock:
        store.set(name, value)
        note(name, value)


def get(store: form_secrets.Store, name: str) -> str | None:
    with _lock:
        held = _held.get(_at(name))
        if held is not None:
            return held
        value = store.get(name)
        if value:
            note(name, value)
        else:
            _drop(name)
        return value


def delete(store: form_secrets.Store, name: str) -> None:
    with _lock:
        store.delete(name)
        _drop(name)


def names(store: form_secrets.Store) -> list[str]:
    adopt(store)
    return sorted(name for name, entry in _read().items() if isinstance(entry, dict))


def last4(name: str) -> str:
    entry = _read().get(name)
    return str(entry.get("last4", "")) if isinstance(entry, dict) else ""
