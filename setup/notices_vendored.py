"""Licence texts kept in the repository for components whose published package carries no licence file. Each lives in
setup/licence_texts/<kind>/<name>-<version>/ with the original file names and a SOURCE.txt that says where the texts
came from: the upstream repository at a named commit, or the SPDX standard text when none exists upstream."""

import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTS = os.path.join(HERE, "licence_texts")
SOURCE = "SOURCE.txt"
FILE_URL = re.compile(r"^\s+(\S+): (https?://\S+)$")
RECONSTRUCTED = "reconstructed"


def folder(kind: str, name: str, version: str, root: str = TEXTS) -> str:
    return os.path.join(root, kind, f"{name}-{version}")


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def _source_line(text: str, relative: str) -> str:
    """One line naming where the texts came from, with the URL of every file."""
    lines = text.splitlines()
    urls = [f"{m.group(1)} {m.group(2)}" for m in map(FILE_URL.match, lines) if m]
    first = lines[0].strip() if lines else ""
    if first.lower().startswith(RECONSTRUCTED):
        origin = f"none exists upstream either, so the text below is {first}"
    else:
        origin = "the texts below are its upstream licence files"
    return f"{origin} ({relative}): " + "; ".join(urls) if urls else f"{origin} ({relative})"


def lookup(kind: str, name: str, version: str, root: str = TEXTS) -> tuple[list[tuple[str, str]], str] | None:
    """The kept licence files and their source line, or None when the repository keeps none for this component."""
    path = folder(kind, name, version, root)
    source = os.path.join(path, SOURCE)
    if not os.path.isfile(source):
        return None
    names = sorted(n for n in os.listdir(path) if n != SOURCE and os.path.isfile(os.path.join(path, n)))
    if not names:
        return None
    relative = os.path.relpath(source, os.path.dirname(HERE)).replace(os.sep, "/")
    return [(n, _read(os.path.join(path, n))) for n in names], _source_line(_read(source), relative)
