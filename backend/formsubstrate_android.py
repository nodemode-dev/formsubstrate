import json
import logging
import os
import secrets
import threading
import time
from pathlib import Path

START_LIMIT = 90.0
TOKEN_ENV = "FORMSUBSTRATE_WINDOW_TOKEN"
COOKIE = "formsubstrate-window"
REFUSED = "Substrate answers its own window only"
_HELD: dict = {}


class OwnWindowOnly:
    """Every app on the device can reach 127.0.0.1, so what is under /api/ answers only the app's own window here:
    the window key comes in its header, or in the cookie the shell sets before the page loads. The window sends the
    header only where a route asks for it, so the cookie counts for every method. /api/hooks/ checks a signature itself."""

    def __init__(self, app, header: str, key: str) -> None:
        from starlette.requests import cookie_parser

        self.app, self.header, self.key, self.cookies = app, header.lower(), key, cookie_parser

    def _valid(self, given) -> bool:
        return isinstance(given, str) and secrets.compare_digest(given.encode("utf-8"), self.key.encode("utf-8"))

    def admits(self, scope) -> bool:
        path = "/" + str(scope.get("path", "")).lstrip("/")
        if not path.startswith("/api/") or path.startswith("/api/hooks/"):
            return True
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope.get("headers", [])}
        return self._valid(headers.get(self.header)) or self._valid(self.cookies(headers.get("cookie", "")).get(COOKIE))

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] == "lifespan" or self.admits(scope):
            await self.app(scope, receive, send)
            return
        if scope["type"] == "websocket":
            await send({"type": "websocket.close", "code": 4403})
            return
        body = json.dumps({"detail": REFUSED}).encode("utf-8")
        await send({"type": "http.response.start", "status": 403, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})


def _environment(home: str, dist: str) -> tuple[Path, int]:
    from app.core import runtime

    data = Path(home) / "FormSubstrate"
    data.mkdir(parents=True, exist_ok=True)
    port = runtime.steady_port(data)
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
    return data, port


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
    data, port = _environment(home, dist or str(here / "formsubstrate_dist"))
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
    server = uvicorn.Server(uvicorn.Config(OwnWindowOnly(app, local_guard.WINDOW_HEADER, window), host="127.0.0.1", port=port, loop="asyncio", http="h11", ws="wsproto",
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
    _HELD.update(server=server, thread=thread, data=data, address=f"http://127.0.0.1:{port}\n{window}")
    return _HELD["address"]


def window_script() -> str:
    """What the shell runs at document start in each new web view: it puts the window's saved settings back and sends
    later changes to the engine. Empty while no engine runs."""
    if not _HELD.get("address"):
        return ""
    from app.services import window_store

    return window_store.script(_HELD["data"], _HELD["address"].split("\n", 1)[0])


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
