"""The Python side of THIRD-PARTY-NOTICES.txt: which distributions the frozen engine carries on any platform, and their
licence files. A distribution is read from the interpreter running this script, or, when it is not installed here (a
Windows-only or Linux-only package on a Mac), from a wheel in a folder given with --wheels. Wheels are read as zip
files only; nothing in them is run."""

import email.parser
import glob
import hashlib
import importlib.metadata as md
import os
import re
import zipfile

TARGETS = (
    {"sys_platform": "darwin", "platform_system": "Darwin", "os_name": "posix", "platform_machine": "arm64"},
    {"sys_platform": "darwin", "platform_system": "Darwin", "os_name": "posix", "platform_machine": "x86_64"},
    {"sys_platform": "linux", "platform_system": "Linux", "os_name": "posix", "platform_machine": "x86_64"},
    {"sys_platform": "win32", "platform_system": "Windows", "os_name": "nt", "platform_machine": "AMD64"},
)
PYTHON_VERSION = {"python_version": "3.13", "python_full_version": "3.13.0", "implementation_name": "cpython",
                  "platform_python_implementation": "CPython"}
LICENCE_NAME = re.compile(r"^(licen[cs]e|copying|notice|authors|copyright)", re.IGNORECASE)
LICENCE_DIR = re.compile(r"(^|/)licen[cs]es?/", re.IGNORECASE)
CODE_SUFFIXES = (".py", ".pyc", ".pyi", ".so", ".dylib", ".pyd", ".dll", ".exe")
ROOT_LINE = re.compile(r"\s*([A-Za-z0-9._-]+)\s*(\[([A-Za-z0-9._,\s-]+)\])?\s*(==\s*([^\s;#]+))?\s*(;\s*(.+))?$")
REQUIRES_NAME = re.compile(r"\s*([A-Za-z0-9._-]+)\s*(\[([A-Za-z0-9._,\s-]*)\])?")


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


class Dist:
    """One distribution: name, version, metadata, Requires-Dist and its licence files as (path, text)."""

    def __init__(self, name: str, version: str, metadata, requires: list[str], files: list[tuple[str, str]]) -> None:
        self.name, self.version, self.metadata, self.requires, self.files = name, version, metadata, requires, files


def _licence_path(text: str) -> bool:
    base = text.rsplit("/", 1)[-1]
    return not text.endswith(CODE_SUFFIXES) and bool(LICENCE_NAME.match(base) or LICENCE_DIR.search(text))


def _unique(pairs: list[tuple[str, str]]) -> list[tuple[str, str]]:
    seen, picked = set(), []
    for path, body in sorted(pairs):
        digest = hashlib.sha256(body.encode()).hexdigest()
        if digest not in seen:
            seen.add(digest)
            picked.append((path, body))
    return picked


def installed(name: str) -> Dist | None:
    try:
        dist = md.distribution(name)
    except md.PackageNotFoundError:
        return None
    pairs = []
    for path in dist.files or []:
        text = str(path).replace("\\", "/")
        if not _licence_path(text):
            continue
        try:
            pairs.append((text, dist.locate_file(path).read_text(encoding="utf-8", errors="replace")))
        except OSError:
            continue
    return Dist(norm(dist.metadata["Name"]), dist.version, dist.metadata, list(dist.requires or []), _unique(pairs))


def from_wheel(path: str) -> Dist:
    with zipfile.ZipFile(path) as wheel:
        names = wheel.namelist()
        meta_name = next(n for n in names if n.endswith(".dist-info/METADATA") and n.count("/") == 1)
        meta = email.parser.Parser().parsestr(wheel.read(meta_name).decode("utf-8", "replace"))
        pairs = [(n, wheel.read(n).decode("utf-8", "replace")) for n in names if not n.endswith("/") and _licence_path(n)]
    return Dist(norm(meta["Name"]), meta["Version"], meta, list(meta.get_all("Requires-Dist") or []), _unique(pairs))


def wheel_index(folder: str | None) -> dict[str, str]:
    """The newest wheel per distribution name in the folder (by file name)."""
    found: dict[str, str] = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.whl"))) if folder else []:
        found[norm(os.path.basename(path).split("-", 1)[0])] = path
    return found


def roots(repo: str, files: tuple[str, ...]) -> dict[str, tuple[str | None, frozenset[str]]]:
    """Each requirement line's name, its pinned version and the extras it asks for, when its marker holds anywhere."""
    found: dict[str, tuple[str | None, frozenset[str]]] = {}
    for rel in files:
        with open(os.path.join(repo, rel), encoding="utf-8") as handle:
            for line in handle:
                match = ROOT_LINE.match(line.split("#", 1)[0].rstrip())
                if not match or (match.group(7) and not _holds(match.group(7), frozenset())):
                    continue
                extras = frozenset(e.strip().lower() for e in (match.group(3) or "").split(",") if e.strip())
                pin, kept = found.get(norm(match.group(1)), (None, frozenset()))
                found[norm(match.group(1))] = (match.group(5) or pin, kept | extras)
    return found


def _marker(text: str):
    try:
        from packaging.markers import Marker
    except ImportError:
        from pip._vendor.packaging.markers import Marker
    return Marker(text)


def _holds(marker: str, extras: frozenset[str]) -> bool:
    parsed = _marker(marker)
    for extra in extras or {""}:
        if any(parsed.evaluate({**target, **PYTHON_VERSION, "extra": extra}) for target in TARGETS):
            return True
    return False


def wanted(requirement: str, extras: frozenset[str]) -> tuple[str, frozenset[str]] | None:
    """The distribution a Requires-Dist line adds on some platform, with the extras it asks for, or None."""
    match = REQUIRES_NAME.match(requirement.split(";", 1)[0])
    marker = requirement.partition(";")[2].strip()
    if not match or (marker and not _holds(marker, extras)):
        return None
    asked = frozenset(e.strip().lower() for e in (match.group(3) or "").split(",") if e.strip())
    return norm(match.group(1)), asked


def closure(start: dict[str, frozenset[str]], wheels: dict[str, str]) -> tuple[dict[str, Dist], set[str]]:
    """Every distribution reachable from the roots, read installed first and from a wheel second, and the names that
    were found in neither place."""
    found: dict[str, Dist] = {}
    asked: dict[str, frozenset[str]] = {}
    missing: set[str] = set()
    queue = list(start.items())
    while queue:
        name, extras = queue.pop()
        if name in asked and extras <= asked[name]:
            continue
        asked[name] = asked.get(name, frozenset()) | extras
        dist = found.get(name) or installed(name) or (from_wheel(wheels[name]) if name in wheels else None)
        if dist is None:
            missing.add(name)
            continue
        found[name] = dist
        for line in dist.requires:
            dep = wanted(line, asked[name])
            if dep:
                queue.append(dep)
    return found, missing


def licence(dist: Dist) -> str:
    meta = dist.metadata
    for value in (meta.get("License-Expression"), meta.get("License")):
        if value and len(value) < 120 and "\n" not in value.strip():
            return value.strip()
    classifiers = [c.rsplit("::", 1)[-1].strip() for c in meta.get_all("Classifier") or [] if c.startswith("License ::")]
    return ", ".join(classifiers) or "see the licence text"


def source(dist: Dist) -> str:
    meta = dist.metadata
    urls = [u.split(",", 1)[-1].strip() for u in meta.get_all("Project-URL") or []]
    return meta.get("Home-page") or (urls[0] if urls else f"https://pypi.org/project/{meta['Name']}/")
