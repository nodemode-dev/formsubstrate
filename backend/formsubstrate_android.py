import logging
import os
import secrets
import socket
import threading
import time
from pathlib import Path

START_LIMIT = 90.0
TOKEN_ENV = "FORMSUBSTRATE_WINDOW_TOKEN"
_HELD: dict = {}


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _environment(home: str, dist: str, port: int) -> Path:
    data = Path(home) / "FormSubstrate"
    projects = Path(home) / "Projects"
    projects.mkdir(parents=True, exist_ok=True)
    os.environ["HOME"] = home
    os.environ["FORMSUBSTRATE_DATA_DIR"] = str(data)
    os.environ["FORMSUBSTRATE_PORT"] = str(port)
    os.environ["FORMSUBSTRATE_PLATFORM"] = "android"
    os.environ["FORMSUBSTRATE_DESKTOP"] = "1"
    os.environ["FORMSUBSTRATE_CORS_ORIGINS"] = f"http://127.0.0.1:{port}"
    if dist and os.path.isfile(os.path.join(dist, "index.html")):
        os.environ["FORMSUBSTRATE_DIST"] = dist
    return data


class _Reasons(logging.Handler):
    def __init__(self) -> None:
        super().__init__(logging.ERROR)
        self.said: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        lines = [line.strip() for line in record.getMessage().splitlines() if line.strip()]
        if lines and not lines[-1].startswith("Application startup failed"):
            self.said.append(lines[-1])


def start(home: str, key: bytes, notices: str = "", dist: str = "") -> str:
    if _HELD.get("address"):
        return _HELD["address"]
    here = Path(__file__).resolve().parent
    port = _free_port()
    data = _environment(home, dist or str(here / "formsubstrate_dist"), port)
    if notices or (here / "THIRD-PARTY-NOTICES.txt").is_file():
        os.environ["FORMSUBSTRATE_NOTICES"] = notices or str(here / "THIRD-PARTY-NOTICES.txt")
    window = _HELD.setdefault("window", secrets.token_urlsafe(32))
    os.environ[TOKEN_ENV] = window

    from app.core import form_secrets

    form_secrets.configure("formsubstrate", data, android_key=bytes(key))

    import uvicorn

    from app.core import local_guard, runtime
    from app.main import app

    try:
        runtime.start_logging(data)
    except OSError:
        pass
    log = logging.getLogger("formsubstrate")
    if local_guard.WINDOW_TOKEN != window:
        raise RuntimeError("the engine was imported before the Android shell gave it its window key")
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, loop="asyncio", http="h11", ws="wsproto",
                                           lifespan="on", log_level="info", access_log=False))
    failure: list[BaseException] = []
    reasons = _Reasons()
    logging.getLogger("uvicorn.error").addHandler(reasons)

    def serve() -> None:
        try:
            server.run()
        except BaseException as err:
            failure.append(err)
            log.exception("the engine stopped on an error")

    thread = threading.Thread(target=serve, name="formsubstrate-engine", daemon=True)
    thread.start()
    deadline = time.monotonic() + START_LIMIT
    try:
        while not server.started:
            if failure or not thread.is_alive():
                why = reasons.said[0] if reasons.said else f"{type(failure[0]).__name__}: {failure[0]}" if failure else "no reason given"
                raise RuntimeError(f"the engine stopped before it served: {why}")
            if time.monotonic() > deadline:
                server.should_exit = True
                raise RuntimeError(f"the engine did not start within {int(START_LIMIT)} seconds")
            time.sleep(0.05)
    finally:
        logging.getLogger("uvicorn.error").removeHandler(reasons)
    log.info("android engine serving on 127.0.0.1:%s with data in %s", port, data)
    _HELD.update(server=server, thread=thread, address=f"http://127.0.0.1:{port}\n{window}")
    return _HELD["address"]


def stop() -> None:
    server = _HELD.get("server")
    if server is not None:
        server.should_exit = True


def wait() -> None:
    thread = _HELD.get("thread")
    if thread is not None:
        thread.join()
    _HELD.pop("address", None)
    _HELD.pop("server", None)
