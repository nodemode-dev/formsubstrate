import json
import logging
import os
import threading
from typing import Optional

from app.core import config, form_secrets
from app.services import key_index

APP_ID = "formsubstrate"
LEGACY_INDEX = "secrets-index.json"
LEGACY_FILE = "secrets-local.json"
CARRIED = ".secrets-carried"
OLD_TRIGGER_SERVICE = "formsubstrate.triggers"

_lock = threading.RLock()


class StoreError(Exception):
    pass


def _read(target) -> object:
    try:
        return json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _write_private(target, data: dict) -> None:
    temp = target.with_name(f".{target.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    try:
        os.unlink(temp)
    except FileNotFoundError:
        pass
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(temp, flags, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(json.dumps(data, sort_keys=True).encode("utf-8"))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, target)
    except BaseException:
        try:
            os.unlink(temp)
        except OSError:
            pass
        raise


def _store() -> form_secrets.Store:
    with _lock:
        try:
            return form_secrets.store()
        except form_secrets.SecretsError:
            if config.is_android():
                raise StoreError("the Android key store was not opened when the engine started") from None
            try:
                return form_secrets.configure(APP_ID, config.data_dir())
            except form_secrets.SecretsError as error:
                raise StoreError(str(error)) from None


def where() -> dict:
    try:
        return _store().where()
    except form_secrets.SecretsError as error:
        raise StoreError(str(error)) from None


def names() -> list[str]:
    try:
        return key_index.names(_store())
    except (form_secrets.SecretsError, OSError) as error:
        raise StoreError(str(error)) from None


def status(name: str) -> dict:
    saved = name in names()
    mode = _store().mode()
    return {"present": saved, "state": "saved" if saved else "absent",
            "store": ("keychain" if mode == "keychain" else "file") if saved else None,
            "last4": key_index.last4(name) if saved else ""}


def get(name: str) -> Optional[str]:
    try:
        return key_index.get(_store(), name)
    except form_secrets.SecretsError as error:
        raise StoreError(str(error)) from None


def put(name: str, value: str) -> str:
    try:
        store = _store()
        key_index.put(store, name, value)
        return "keychain" if store.mode() == "keychain" else "file"
    except form_secrets.SecretsError as error:
        raise StoreError(str(error)) from None


def delete(name: str) -> None:
    try:
        key_index.delete(_store(), name)
    except form_secrets.SecretsError as error:
        raise StoreError(str(error)) from None


def old_trigger_secret(name: str) -> Optional[str]:
    if config.is_android():
        return None
    try:
        import keyring

        value = keyring.get_password(OLD_TRIGGER_SERVICE, name)
    except Exception:
        return None
    if not value:
        return None
    put(name, value)
    try:
        keyring.delete_password(OLD_TRIGGER_SERVICE, name)
    except Exception:
        logging.getLogger("formsubstrate").info("the old keychain entry of a webhook secret was copied and left in place")
    return value


def carry_over() -> list[str]:
    data = config.data_dir()
    marker = data / CARRIED
    notes: list[str] = []
    plain = data / LEGACY_FILE
    index = data / LEGACY_INDEX
    if marker.exists() and not plain.exists():
        return notes
    store = _store()
    raw = _read(plain)
    table = raw.get(APP_ID) if isinstance(raw, dict) else None
    left: dict[str, str] = {}
    for name, value in (table.items() if isinstance(table, dict) else []):
        if not isinstance(name, str) or not isinstance(value, str) or not value:
            continue
        try:
            key_index.note(name, store.migrate_plain(name, value) or value)
        except form_secrets.SecretsError as error:
            left[name] = value
            notes.append(f"the plain key {name!r} could not be sealed and stays where it was: {error}")
    try:
        if left:
            _write_private(plain, {APP_ID: left})
        elif plain.exists():
            os.unlink(plain)
            notes.append("plain keys from earlier versions were sealed and their plain file removed")
    except OSError as error:
        notes.append(f"the plain key file could not be updated: {error.__class__.__name__}")
    listed = _read(index)
    rows = listed.get("secrets") if isinstance(listed, dict) else None
    if store.mode() == "keychain" and isinstance(rows, dict):
        known = set(store.names())
        for name, entry in rows.items():
            if name in known or not isinstance(entry, dict) or entry.get("store") != "keychain":
                continue
            try:
                value = store.get(name)
                if value is not None:
                    key_index.put(store, name, value)
            except form_secrets.SecretsError as error:
                notes.append(f"the keychain entry {name!r} could not be listed: {error}")
    if left:
        return notes
    try:
        if index.exists():
            os.unlink(index)
        marker.write_text("1", encoding="utf-8")
    except OSError:
        logging.getLogger("formsubstrate").warning("the key carry-over marker could not be written; it runs again at the next start", exc_info=True)
    return notes
