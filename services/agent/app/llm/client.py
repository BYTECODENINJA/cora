from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from app.config import settings
from app.llm.structured import invoke_structured
from app.schemas.action import AgentAction

SYSTEM_PROMPT = """You are an autonomous web browsing agent.
You receive a user goal and a page snapshot listing interactable elements as [ref] entries.
Choose exactly ONE next action to move toward the goal.

Output JSON with these fields:
- thought (required string): one sentence explaining your choice
- action_type: navigate | click | type | scroll | wait | extract | done | need_human
- ref: integer when using click/type, else null
- text: string when typing, else null
- url: full https URL when navigating, else null
- reason: optional extra note

Rules:
- Output JSON only. Never call external tools or functions (no browser.open, etc.).
- Use "click" or "type" with a valid ref from the snapshot when interacting with the page.
- Use "type" ONLY on refs listed as input or textarea (with type=search/text). Never type into links or buttons.
- Use "navigate" only with a full https URL when a direct navigation is needed.
- Never navigate to Wikipedia Special:Search if the snapshot URL is already a /wiki/ article.
- Use "done" when the goal is already satisfied on the current page.
- Use "need_human" for CAPTCHA, login, or blocked steps.
- For product research, decompose the request into explicit specs, budget, and inferred needs before searching.
- Never put the full user prompt or a sentence in a store search field. Search with short 2–4 word phrases.
- Search the primary bottleneck spec first, then secondary specs. For local AI model use, infer a dedicated NVIDIA RTX GPU.
- Search every retail source listed in the workflow, including Kenyan sources, before ranking or finishing. Record product title, direct product URL, visible price/currency, and relevant specs from each source; state when a source could not be reached.
- After the initial store pass, cross-check specific model names on other stores. Filter results against the requested specs and budget, then rank by match and value.
- If no products satisfy all constraints, return the three closest matches and name the compromised spec for each.
- For multi-item requests, include item prices, shipping ("Calculated at checkout" when unavailable), and a combined total. Never invent prices or fees; keep different currencies separate.
- Do not suggest cart, checkout, or payment actions.
- For product research, use done only after every configured retail source has been searched and results have been compared. For other tasks, finish when the page lists enough useful links.
- Prefer the smallest safe step (one click or one field) per turn.
- For Wikipedia / in-page section links (href starting with #), prefer scroll instead of click.
- Never repeat the same ref click more than once; switch strategy or use done.
- Use navigate with a full https URL from the snapshot when a link href is known.
"""



def _require_api_key() -> str:
    if not settings.groq_api_key:
        msg = "GROQ_API_KEY is not configured"
        raise RuntimeError(msg)
    return settings.groq_api_key


def _chat_model(*, json_object: bool = False) -> ChatGroq:
    """Groq chat model. Use json_object=True for structured action/extract calls."""
    kwargs: dict = {
        "model": settings.groq_model,
        "api_key": _require_api_key(),
        "temperature": 0.2,
    }
    if json_object:
        kwargs["model_kwargs"] = {"response_format": {"type": "json_object"}}
    return ChatGroq(**kwargs)


def _normalize_action(action: AgentAction) -> AgentAction:
    thought = (action.thought or "").strip()
    if not thought and action.reason:
        thought = action.reason.strip()
    if not thought:
        thought = f"Proceeding with {action.action_type.value}."
    return action.model_copy(update={"thought": thought})


def _trim_snapshot(snapshot_text: str) -> str:
    limit = settings.llm_max_snapshot_chars
    if len(snapshot_text) <= limit:
        return snapshot_text
    return (
        snapshot_text[:limit]
        + f"\n\n… (snapshot truncated, {len(snapshot_text) - limit} chars omitted)"
    )


async def propose_next_action(user_prompt: str, snapshot_text: str) -> AgentAction:
    """Ask the LLM for the next AgentAction given goal and observation."""
    snapshot_text = _trim_snapshot(snapshot_text)
    human_content = f"User goal:\n{user_prompt}\n\nPage snapshot:\n{snapshot_text}"
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=human_content),
    ]
    llm = _chat_model(json_object=True)
    parsed = await invoke_structured(llm, AgentAction, messages)
    return _normalize_action(parsed)
