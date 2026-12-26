from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

from app.core import config
from app.core.local_guard import require_window
from app.services import window_store

router = APIRouter(tags=["window"])


class StoreBody(BaseModel):
    entries: dict[str, str]
    page: str = Field(min_length=1, max_length=64)
    n: int = Field(ge=1)


@router.put("/window/store", dependencies=[Depends(require_window)])
async def keep(body: StoreBody) -> dict:
    if not config.is_android():
        raise HTTPException(status_code=404, detail="the window keeps its own settings here")
    try:
        kept = await run_in_threadpool(window_store.write, config.data_dir(), body.entries, body.page, body.n)
    except window_store.StoreProblem as exc:
        raise HTTPException(status_code=413, detail=str(exc))
    return {"kept": kept}
