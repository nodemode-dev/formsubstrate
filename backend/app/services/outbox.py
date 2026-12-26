import os
import re
import secrets
import shutil
from collections.abc import AsyncIterator
from pathlib import Path

from app.core import config

MAX_BYTES = 256 * 1024 * 1024
NAME_MAX = 120
UNSAFE = re.compile(r'[\x00-\x1f\x7f/\\:*?"<>|]')


class TooBig(Exception):
    pass


def folder() -> Path:
    return config.data_dir() / "Outbox"


def clear() -> None:
    shutil.rmtree(folder(), ignore_errors=True)


def safe_name(name: str) -> str:
    clean = UNSAFE.sub("_", name).strip()
    if not clean.strip("."):
        return "export"
    stem, ext = os.path.splitext(clean)
    room = NAME_MAX - len(ext.encode("utf-8"))
    if room < 1:
        stem, ext, room = clean, "", NAME_MAX
    return stem.encode("utf-8")[:room].decode("utf-8", "ignore").rstrip() + ext


async def put(name: str, chunks: AsyncIterator[bytes]) -> Path:
    place = folder() / secrets.token_hex(8)
    place.mkdir(parents=True)
    target = place / safe_name(name)
    total = 0
    try:
        with open(target, "wb") as out:
            async for chunk in chunks:
                total += len(chunk)
                if total > MAX_BYTES:
                    raise TooBig
                out.write(chunk)
    except BaseException:
        shutil.rmtree(place, ignore_errors=True)
        raise
    return target
