from fastapi import APIRouter, Depends, HTTPException, Request

from app.core import config
from app.core.local_guard import require_window
from app.services import outbox

router = APIRouter()


@router.post("/android/outbox", dependencies=[Depends(require_window)])
async def put(request: Request, name: str = "export") -> dict:
    if not config.is_android():
        raise HTTPException(status_code=404, detail="Not Found")
    try:
        return {"path": str(await outbox.put(name, request.stream()))}
    except outbox.TooBig:
        raise HTTPException(status_code=413, detail=f"the file is larger than {outbox.MAX_BYTES // (1024 * 1024)} MB")
    except OSError as err:
        raise HTTPException(status_code=507, detail=f"the file could not be written: {err.strerror or err}")
