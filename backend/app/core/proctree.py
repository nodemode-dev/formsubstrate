import contextlib
import os
import signal
import subprocess
import sys

KILL_TIMEOUT = 10
DRAIN_TIMEOUT = 5


def group_kwargs() -> dict:
    if sys.platform == "win32":
        return {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    return {"start_new_session": True}


def _taskkill() -> str:
    found = os.path.join(os.environ.get("SYSTEMROOT") or "C:\\Windows", "System32", "taskkill.exe")
    return found if os.path.isfile(found) else "taskkill"


def kill_tree(pid: int) -> None:
    if pid <= 1:
        return
    if sys.platform == "win32":
        with contextlib.suppress(OSError, subprocess.SubprocessError):
            subprocess.run([_taskkill(), "/PID", str(pid), "/T", "/F"], capture_output=True, timeout=KILL_TIMEOUT)
        return
    with contextlib.suppress(ProcessLookupError, PermissionError, OSError):
        os.killpg(pid, signal.SIGKILL)
