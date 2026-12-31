from langchain_core.messages import HumanMessage, SystemMessage
from urllib.parse import urlparse

from app.llm.client import _chat_model
from app.llm.structured import invoke_structured
from app.schemas.recommendation import RecommendationExtraction, RecommendationItem

EXTRACT_SYSTEM = """You extract structured recommendations from a multi-page research log.
Return the best matching items in rank order, using results from different stores when available.
Every item MUST include a real https URL visible in the research log or implied by its page URL.
Do not invent URLs. Do not include cart/checkout links.
Filter against the user's explicit specs and budget. If nothing matches every constraint, return up to three closest fits and name the compromised spec in each item's summary.
Keep displayed prices and currencies with their products. Set shipping_fee to the exact visible fee, or "Calculated at checkout" when unavailable. Set delivered_total only when item price and shipping are known in the same currency. Put the spec match or compromised spec in the item's summary.
The overall summary must briefly state the ranking and combined grand total for multi-item requests. Never invent fees. If currencies differ, report separate currency subtotals instead of converting them.
Also state which requested sources were unreachable or yielded no matching result when the log makes that clear.
"""


async def extract_recommendations(
    user_prompt: str,
    snapshot_text: str,
    *,
    page_url: str,
) -> RecommendationExtraction:
    """LLM structured extraction validated against allowlist via RecommendationItem."""
    llm = _chat_model(json_object=True)
    if len(snapshot_text) > 64_000:
        snapshot_text = snapshot_text[-64_000:]
    context = (
        f"User goal:\n{user_prompt[:800]}\n\nCurrent page URL:\n{page_url}\n\n"
        f"Research log:\n{snapshot_text}"
    )

    messages = [SystemMessage(content=EXTRACT_SYSTEM), HumanMessage(content=context)]
    extraction = await invoke_structured(llm, RecommendationExtraction, messages)

    items: list[RecommendationItem] = []
    hosts: set[str] = set(extraction.sources_used)
    for item in extraction.items:
        host = urlparse(str(item.url)).hostname
        source = item.source_site or host
        if host:
            hosts.add(host)
        items.append(
            item.model_copy(update={"source_site": source}),
        )

    return RecommendationExtraction(
        items=items,
        sources_used=sorted(hosts),
        summary=extraction.summary,
    )
