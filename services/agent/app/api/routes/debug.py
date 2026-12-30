from fastapi import APIRouter, HTTPException, Query, Request

from app.config import settings
from app.schemas.debug import NavigateRequest, NavigateResponse
from app.security.allowlist import assert_url_allowed
from app.schemas.snapshot import PageSnapshotResponse
from app.observe.page_snapshot import build_page_snapshot
from app.schemas.one_step import OneStepRequest, OneStepResponse
from app.browser.executor import execute_action
from app.llm.client import propose_next_action

router = APIRouter(prefix= "/debug", tags=["debug"])

@router.post("/navigate", response_model= NavigateResponse)
async def debug_navigate(body: NavigateRequest, request: Request) -> NavigateResponse:
    """smaoke-test endpoint: allowlisted navigate + page metadata"""

    url = str(body.url)
    assert_url_allowed(url, settings.allowlist_path)
    manager = request.app.state.browser_manager
    result = await manager.navigate_and_extract(url)
    return NavigateResponse(**result)

@router.get("/snapshot", response_model=PageSnapshotResponse)
async def debug_snapshot(request: Request, url: str = Query(...,description="Alloelisted URL to observer"),
persist: bool = Query(False, description="When true, also write PNG under services/agent/data/snapshots")
                         ) -> PageSnapshotResponse:
    """Observation endpoint: interactable element refs + LLM snapshot text + screenshot"""
    assert_url_allowed(url, settings.allowlist_path)
    manager = request.app.state.browser_manager
    result = await manager.capture_page_snapshot(url, persist=persist)
    return PageSnapshotResponse(**result)

@router.post("/one-step", response_model=OneStepResponse)
async def debug_one_step(body: OneStepRequest, request: Request) -> OneStepResponse:
    url = str(body.url)
    assert_url_allowed(url, settings.allowlist_path)
    manager = request.app.state.browser_manager

    try:
        async with manager.open_page(url) as page:
            snapshot = await build_page_snapshot(page, settings.max_snapshot_refs)
            try:
                proposed = await propose_next_action(body.prompt, snapshot["snapshot_text"])
            except RuntimeError as exc:
                raise HTTPException(status_code=503, detail=str(exc)) from exc
            execution: dict | None = None
            execution_error: str | None = None
            if body.execute:
                try:
                    execution = await execute_action(page, proposed)
                    snapshot = await build_page_snapshot(page, settings.max_snapshot_refs)
                except (ValueError, Exception) as exc:  # noqa: BLE001
                    execution_error = str(exc)

            return OneStepResponse(
                title=snapshot["title"],
                final_url=snapshot["final_url"],
                element_count=snapshot["element_count"],
                snapshot_text=snapshot["snapshot_text"],
                proposed_action=proposed,
                execution=execution,
                execution_error=execution_error,
            )
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
