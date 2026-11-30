import subprocess

from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse

from app.core import binres, config

router = APIRouter()

GIT_PREFIX = "git version "
NOTICES_CAP = 16 * 1024 * 1024


def git_version() -> str | None:
    found = binres.find_bin("git")
    if not found:
        return None
    try:
        result = subprocess.run([found, "--version"], capture_output=True, text=True, timeout=5, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    text = result.stdout.strip()
    if result.returncode != 0 or not text:
        return None
    return text[len(GIT_PREFIX):] if text.startswith(GIT_PREFIX) else text


@router.get("/system/status")
def status() -> dict:
    return {
        "app": config.APP_NAME,
        "version": config.VERSION,
        "engine": "python",
        "data_dir": str(config.data_dir()),
        "git": git_version(),
        "claude": binres.find_agent("claude"),
    }


@router.get("/notices", response_class=PlainTextResponse)
def notices() -> PlainTextResponse:
    """The full licence texts of the third-party software in this build (THIRD-PARTY-NOTICES.txt), as plain text."""
    try:
        with open(config.notices_path(), "r", encoding="utf-8") as handle:
            text = handle.read(NOTICES_CAP + 1)
    except OSError as exc:
        raise HTTPException(404, "the third-party notices are not in this build") from exc
    if len(text) > NOTICES_CAP:
        raise HTTPException(500, "the third-party notices file is larger than expected")
    return PlainTextResponse(text, headers={"Cache-Control": "no-store"})
