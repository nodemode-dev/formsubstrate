import json
import os
import sys
import urllib.error
import urllib.request

import engine_mcp

DEFAULT_PORT = 5655
BATCH_MAX = 20
OUTSIDE = {"kind": "client", "session": None}
NOT_ADMITTED = "Substrate did not accept this client: in Substrate open Preferences, Agents, MCP clients, add a client, and set FORMSUBSTRATE_MCP_TOKEN to the token it shows"


def data_dir() -> str:
    raw = os.environ.get("FORMSUBSTRATE_DATA_DIR")
    if raw:
        return os.path.expanduser(raw)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from app.core import config

    return str(config.data_dir())


def answers(base: str) -> bool:
    try:
        urllib.request.urlopen(base + "/mcp", timeout=engine_mcp.LOOK_LIMIT).close()
    except urllib.error.HTTPError as answer:
        return answer.code in (401, 403, 405)
    except (OSError, ValueError):
        return False
    return False


def engine_base() -> str:
    base = os.environ.get("FORMSUBSTRATE_ENGINE", "").strip().rstrip("/")
    if base and answers(base):
        return base
    port = os.environ.get("FORMSUBSTRATE_PORT", "")
    if not base and port.isdigit() and int(port) > 0:
        return f"http://127.0.0.1:{int(port)}"
    try:
        with open(os.path.join(data_dir(), "engine.port"), encoding="utf-8") as handle:
            found = int(json.load(handle).get("port") or 0)
    except (OSError, ValueError, AttributeError, TypeError):
        found = 0
    if base and not found:
        return base
    return f"http://127.0.0.1:{found or DEFAULT_PORT}"


def token_headers() -> dict:
    token = os.environ.get("FORMSUBSTRATE_GATE_TOKEN", "").strip() or os.environ.get("FORMSUBSTRATE_MCP_TOKEN", "").strip()
    return {"Authorization": "Bearer " + token} if token else {}


def answer_of(body: str) -> dict | None:
    try:
        found = json.loads(body)
    except ValueError:
        return None
    return found if isinstance(found, dict) and found.get("jsonrpc") == "2.0" else None


class Substrate(engine_mcp.Session):
    def running(self) -> str:
        base = engine_base()
        return base + "/mcp" if answers(base) else ""

    def join(self, url: str) -> None:
        self.joined = url

    def post(self, url: str, line: str, session: str | None) -> tuple[str, str | None]:
        body, found = super().post(url, line, session)
        answer = answer_of(body)
        refused = body.strip() and (answer is None or (answer.get("error") or {}).get("code") == -32001)
        if not refused:
            return body, found
        message = json.loads(line)
        if message.get("method") != "tools/call":
            raise OSError(NOT_ADMITTED)
        engine_mcp.say(f"formsubstrate mcp: {NOT_ADMITTED}")
        result = {"content": [{"type": "text", "text": NOT_ADMITTED}], "isError": True}
        return json.dumps({"jsonrpc": "2.0", "id": message.get("id"), "result": result}), found

    def ask_inside(self, line: str) -> str:
        from app.services import mcp_tools

        answer, _ = self.loop.run_until_complete(mcp_tools.handle(json.loads(line), OUTSIDE))
        return json.dumps(answer, separators=(",", ":")) if answer else ""

    def reply(self, line: str) -> str | None:
        try:
            batch = json.loads(line)
        except ValueError:
            batch = None
        if not isinstance(batch, list) or not batch:
            return super().reply(line)
        answers = []
        for message in batch[:BATCH_MAX]:
            answer = super().reply(json.dumps(message))
            if answer:
                answers.append(answer)
        return "[" + ",".join(answers) + "]" if answers else None


def main() -> int:
    from app.core import startup

    urllib.request.install_opener(urllib.request.build_opener(urllib.request.ProxyHandler({})))
    engine_mcp.Session = Substrate
    own_app = None if os.environ.get("FORMSUBSTRATE_ENGINE", "").strip() else startup
    return engine_mcp.serve("Substrate", None, own_app, url=lambda: engine_base() + "/mcp", headers=token_headers)


if __name__ == "__main__":
    sys.exit(main())
