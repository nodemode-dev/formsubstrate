import asyncio
import os

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core import config
from app.core.local_guard import desktop_only, require_window
from app.services import agent_lookup, agent_programs, formnet

router = APIRouter()

OWNER = [Depends(require_window)]


class AgentPath(BaseModel):
    path: str = Field(default="", max_length=4096)


class FormnetBody(BaseModel):
    enabled: bool | None = None
    certPath: str | None = Field(default=None, max_length=4096)


class AgentInstall(BaseModel):
    kind: str = Field(max_length=32)
    cols: int = Field(default=100, ge=1, le=1000)
    rows: int = Field(default=30, ge=1, le=500)


@router.get("/agents")
async def list_agents(fresh: bool = False) -> dict:
    if config.is_android():
        return {"agents": []}
    if fresh:
        await asyncio.to_thread(agent_lookup.forget)
    found = await asyncio.gather(*(asyncio.to_thread(agent_programs.describe, program) for program in agent_programs.LISTED))
    return {"agents": list(found)}


@router.post("/agents/install", dependencies=[Depends(desktop_only), *OWNER])
async def install_agent(body: AgentInstall) -> dict:
    from app.routers.terminal import launch

    try:
        words = await asyncio.to_thread(agent_programs.install_words, body.kind)
    except agent_programs.Refused as err:
        raise HTTPException(err.status, err.detail) from err
    home = os.path.realpath(os.path.expanduser("~"))
    if not os.path.isdir(home):
        raise HTTPException(404, "the home folder does not exist")
    made = await launch("shell", home, f"Install {agent_programs.title(body.kind)}", None, body.cols, body.rows, argv=words)
    return {**made, "install": agent_lookup.install(body.kind)}


@router.put("/agents/{program}/path", dependencies=OWNER)
async def set_agent_path(program: str, body: AgentPath) -> dict:
    try:
        agent_programs.set_path(program, body.path)
    except agent_programs.Refused as err:
        raise HTTPException(err.status, err.detail) from err
    return await asyncio.to_thread(agent_programs.describe, program)


@router.get("/formnet")
async def formnet_status() -> dict:
    return await asyncio.to_thread(formnet.status)


@router.put("/formnet", dependencies=OWNER)
async def formnet_save(body: FormnetBody) -> dict:
    try:
        return await asyncio.to_thread(formnet.save, body.enabled, body.certPath)
    except formnet.Refused as err:
        raise HTTPException(err.status, err.detail) from err
