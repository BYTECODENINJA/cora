from fastapi import APIRouter, Query, Request

from app.config import settings
from app.schemas.debug import NavigateRequest, NavigateResponse
from app.security.allowlist import assert_url_allowed
from app.schemas.snapshot import PageSnapshotResponse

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