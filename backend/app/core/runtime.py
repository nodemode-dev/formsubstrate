import json
import logging
import os
import socket
import sys
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path

from app.core import startup

LOG_NAME = "formsubstrate-engine.log"
LOCK_NAME = "engine.lock"
STEADY_NAME = "window-port.txt"
LOG_BYTES = 1_048_576
LOG_KEEP = 3
STARTED = time.time()
_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"
_LOGGERS = ("formsubstrate", "uvicorn", "uvicorn.error", "uvicorn.access")

AlreadyRunning = startup.Busy


def apply_switches(argv: list[str]) -> list[str]:
    rest: list[str] = []
    items = list(argv)
    valued = {"--user-data-dir": "FORMSUBSTRATE_DATA_DIR", "--port": "FORMSUBSTRATE_PORT", "--log-level": "FORMSUBSTRATE_LOG_LEVEL", "--open": "FORMSUBSTRATE_OPEN"}
    flags = {"--portable": ("FORMSUBSTRATE_PORTABLE", "1")}
    i = 0
    while i < len(items):
        arg = items[i]
        name, eq, value = arg.partition("=")
        if name in valued:
            if not eq:
                i += 1
                value = items[i] if i < len(items) else ""
            if value:
                os.environ[valued[name]] = value
        elif arg in flags:
            os.environ[flags[arg][0]] = flags[arg][1]
        else:
            rest.append(arg)
        i += 1
    return rest


def switches() -> dict:
    return {
        "portable": os.environ.get("FORMSUBSTRATE_PORTABLE") == "1",
        "logLevel": os.environ.get("FORMSUBSTRATE_LOG_LEVEL", "INFO").upper(),
    }


def log_path(data: Path) -> Path:
    folder = data / "Logs"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / LOG_NAME


def start_logging(data: Path) -> Path:
    stop_logging()
    path = log_path(data)
    try:
        size = int(os.environ.get("FORMSUBSTRATE_LOG_BYTES", "") or LOG_BYTES)
    except ValueError:
        size = LOG_BYTES
    level = getattr(logging, os.environ.get("FORMSUBSTRATE_LOG_LEVEL", "INFO").upper(), logging.INFO)
    handler = RotatingFileHandler(path, maxBytes=max(size, 1024), backupCount=LOG_KEEP, encoding="utf-8")
    handler.setFormatter(logging.Formatter(_FORMAT))
    handler.set_name("formsubstrate-file")
    for name in _LOGGERS:
        log = logging.getLogger(name)
        log.addHandler(handler)
        if name == "formsubstrate" or log.level == logging.NOTSET or log.level > level:
            log.setLevel(level)
    logging.getLogger("formsubstrate").info("engine started, pid %s, data folder %s", os.getpid(), data)
    return path


def stop_logging() -> None:
    for name in _LOGGERS:
        log = logging.getLogger(name)
        for handler in list(log.handlers):
            if handler.get_name() == "formsubstrate-file":
                log.removeHandler(handler)
                handler.close()


def log_tail(data: Path, lines: int = 200) -> str:
    path = log_path(data)
    try:
        with path.open("rb") as f:
            f.seek(0, os.SEEK_END)
            end = f.tell()
            f.seek(max(0, end - 262_144))
            text = f.read().decode("utf-8", "replace")
    except OSError:
        return ""
    return "\n".join(text.splitlines()[-max(1, min(lines, 5000)):])


def _free(port: int) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        if port and sys.platform != "win32":
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        probe.bind(("127.0.0.1", port))
        return probe.getsockname()[1]


def steady_port(data: Path) -> int:
    """The port of the last start when it is free, else a new free one, kept for the next start."""
    kept = data / STEADY_NAME
    try:
        port = int(kept.read_text(encoding="utf-8"))
        if 1024 <= port <= 65535:
            return _free(port)
    except (OSError, ValueError):
        pass
    port = _free(0)
    try:
        kept.write_text(str(port), encoding="utf-8")
    except OSError:
        pass
    return port


def _alive(pid: int) -> bool:
    return startup.alive(pid)


def claim(data: Path) -> Path:
    lock, replaced = startup.claim(data, startup.shell_pid())
    if replaced:
        logging.getLogger("formsubstrate").warning("an engine left running without its app was stopped (process %s)", replaced)
    return lock


def release(data: Path) -> None:
    for owned in (data / LOCK_NAME, data / "engine.port"):
        try:
            if int(json.loads(owned.read_text()).get("pid", 0)) == os.getpid():
                owned.unlink()
        except (OSError, ValueError, AttributeError):
            pass
