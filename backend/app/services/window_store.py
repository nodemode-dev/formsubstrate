"""The window's own small settings (theme, language, panel sizes, layout), kept in the data folder for Android.

A WebView keeps them by address, and the engine's port can change between starts, so the app's shell runs script() at
document start: it puts the saved entries back before the page reads them and sends every change to the engine.
"""

import json
import os
import re
import secrets
import threading
from pathlib import Path

from app.core import local_guard
from app.services.mcp_clients import TOKEN_PREFIX

FILE_NAME = "window-store.json"
ROUTE = "/api/window/store"
MAX_BYTES = 8 * 1024 * 1024
MAX_NAME = 200
_SECRET = re.compile(r"token|secret|password|passphrase|credential|api[-_. ]?key", re.IGNORECASE)
_LOCK = threading.Lock()
_LAST = {"page": "", "n": 0}


class StoreProblem(ValueError):
    pass


def _kept(entries: dict) -> dict:
    keys = (local_guard.WINDOW_TOKEN, TOKEN_PREFIX)
    return {
        name: value
        for name, value in entries.items()
        if isinstance(name, str) and isinstance(value, str) and 0 < len(name) <= MAX_NAME
        and not _SECRET.search(name) and not any(key in value for key in keys)
    }


def read(data: Path) -> dict:
    try:
        raw = json.loads((data / FILE_NAME).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return _kept(raw) if isinstance(raw, dict) else {}


def write(data: Path, entries: dict, page: str, n: int) -> bool:
    """Keeps the entries; answers False for a message that arrived after a newer one from the same page."""
    body = json.dumps(_kept(entries), ensure_ascii=False).encode("utf-8", "replace")
    if len(body) > MAX_BYTES:
        raise StoreProblem("The window's settings are larger than 8 MB and were not kept.")
    with _LOCK:
        if page == _LAST["page"] and n <= _LAST["n"]:
            return False
        part = data / (FILE_NAME + ".part")
        fd = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(body)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(part, data / FILE_NAME)
        _LAST.update(page=page, n=n)
    return True


SCRIPT = """(function () {
  var F = __FACTS__;
  if (window.location.origin !== F.origin || window.top !== window) return;
  var s, m;
  try { s = window.localStorage; m = window.sessionStorage; } catch (e) { return; }
  if (!s) return;
  try {
    if (!m || m.getItem('formsubstrate-store-run') !== F.run) {
      var names = Object.keys(F.saved);
      if (names.length) {
        s.clear();
        names.forEach(function (k) { s.setItem(k, F.saved[k]); });
      }
      if (m) m.setItem('formsubstrate-store-run', F.run);
    }
  } catch (e) {}
  var P = Storage.prototype, set = P.setItem, del = P.removeItem, clr = P.clear;
  var send = window.fetch.bind(window), page = Math.random().toString(36).slice(2) + Date.now().toString(36);
  var n = 0, timer = 0, dirty = false, tries = 0;
  function save(last) {
    clearTimeout(timer);
    timer = 0;
    if (!dirty) return;
    var all = {}, i, k;
    for (i = 0; i < s.length; i++) { k = s.key(i); if (k !== null) all[k] = s.getItem(k); }
    var mine = ++n, body = JSON.stringify({ entries: all, page: page, n: mine });
    var small = new Blob([body]).size < 60000;
    send(F.route, { method: 'PUT', headers: { 'Content-Type': 'application/json', '__HEADER__': F.key }, body: body, keepalive: last === true && small })
      .then(function (r) { if (!r.ok) throw r.status; tries = 0; if (mine === n && !timer) dirty = false; })
      .catch(function () { if (++tries < 6 && !timer) timer = setTimeout(save, 1000 * tries); });
  }
  function later(o) { if (o !== s) return; dirty = true; tries = 0; clearTimeout(timer); timer = setTimeout(save, 250); }
  P.setItem = function (k, v) { set.call(this, k, v); later(this); };
  P.removeItem = function (k) { del.call(this, k); later(this); };
  P.clear = function () { clr.call(this); later(this); };
  window.addEventListener('pagehide', function () { save(true); });
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') save(true); });
})();"""


def script(data: Path, origin: str) -> str:
    """The script the shell runs in its main frame at document start. Ask for a new one for each web view."""
    facts = {"origin": origin, "saved": read(data), "run": secrets.token_hex(8), "route": ROUTE, "key": local_guard.WINDOW_TOKEN}
    return SCRIPT.replace("__HEADER__", local_guard.WINDOW_HEADER).replace("__FACTS__", json.dumps(facts, ensure_ascii=True))
