from __future__ import annotations

import json
import os
import sys
from pathlib import Path

PREFS_FILE = "preferences.json"
STATE_FILE = "installed.json"
CHANNELS = ("stable", "beta", "nightly")
DEPTH = 4


def _home() -> Path:
    return Path(os.environ.get("HOME") or os.environ.get("USERPROFILE") or Path.home())


def _moved_root(old: Path, new: Path) -> Path:
    old_folder = old.is_dir() and not old.is_symlink()
    if new.is_dir() and not new.is_symlink() and old_folder:
        try:
            empty = not any(new.iterdir())
        except OSError:
            empty = False
        if empty:
            return old
    if os.path.lexists(new):
        return new
    if old_folder or (old.is_symlink() and old.is_dir()):
        return old
    return new


def portal_root() -> Path:
    env = os.environ.get("FORMPORTAL_ROOT", "").strip()
    if env:
        return Path(env)
    if sys.platform == "darwin":
        support = _home() / "Library" / "Application Support"
        return _moved_root(support / "dev.formai.portal", support / "studio.formai.portal")
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA")
        return (Path(base) if base else _home() / "AppData" / "Local") / "FormPortal"
    base = os.environ.get("XDG_DATA_HOME")
    return (Path(base) if base else _home() / ".local" / "share") / "formportal"


def _read(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _chosen(value: object) -> Path | None:
    return Path(value) if isinstance(value, str) and value.strip() else None


def apps_folder(product: str, root: Path | None = None) -> Path:
    base = root or portal_root()
    prefs = _read(base / PREFS_FILE)
    folders = prefs.get("app_folders")
    own = _chosen(folders.get(product)) if isinstance(folders, dict) else None
    return own or _chosen(prefs.get("apps_folder")) or base / "apps"


def install_path(product: str, channel: str = "stable", root: Path | None = None) -> Path | None:
    state = _read((root or portal_root()) / STATE_FILE)
    for install in state.get("installs") or []:
        if isinstance(install, dict) and install.get("product") == product and install.get("channel") == channel:
            current = install.get("current")
            path = current.get("path") if isinstance(current, dict) else None
            return Path(path) if isinstance(path, str) and path else None
    return None


def is_portal_install(product: str, path: Path, root: Path | None = None) -> bool:
    folder = apps_folder(product, root) / product
    try:
        return path.resolve().is_relative_to(folder.resolve())
    except OSError:
        return path.is_relative_to(folder)


def _runs(path: Path) -> bool:
    return path.is_file() and (os.name == "nt" or os.access(path, os.X_OK))


def program(product: str, names: tuple[str, ...], root: Path | None = None) -> Path | None:
    wanted = {n.lower() for n in names} | {f"{n.lower()}.exe" for n in names}
    for channel in CHANNELS:
        found = install_path(product, channel, root)
        if found is None:
            continue
        if found.name.lower() in wanted and _runs(found):
            return found
        if sys.platform == "darwin" and found.suffix == ".app" and found.is_dir():
            return found
        if not found.is_dir():
            continue
        start = len(found.parts)
        for here, folders, files in os.walk(found):
            if len(Path(here).parts) - start >= DEPTH:
                folders[:] = []
            if sys.platform == "darwin":
                bundle = next((Path(here) / f for f in sorted(folders) if f.lower() in {f"{n.lower()}.app" for n in names}), None)
                if bundle is not None:
                    return bundle
            for name in sorted(files):
                if name.lower() in wanted and _runs(Path(here) / name):
                    return Path(here) / name
    return None


def cli(product: str, names: tuple[str, ...], root: Path | None = None) -> str | None:
    found = program(product, names, root)
    if found is None:
        return None
    if found.suffix == ".app" and found.is_dir():
        inside = found / "Contents" / "MacOS"
        for name in names:
            if _runs(inside / name):
                return str(inside / name)
        return None
    return str(found)
