from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from playwright.async_api import Page
from urllib.parse import urlparse

from app.browser.executor import execute_action
from app.browser.page_utils import is_navigation_context_error, wait_for_page_stable
from app.config import settings
from app.llm.client import _chat_model, propose_next_action
from app.observe.page_snapshot import build_page_observation
from app.schemas.action import ActionType, AgentAction
from app.schemas.tasks import StepRecord
from app.agent.state import AgentState
from app.guardrails.prompt import PromptGuardrailError, USER_MESSAGE, assert_actionable_prompt
from app.workflows.registry import (
    PRODUCT_RETAIL_SOURCES,
    PRODUCT_STORE_HOSTS,
    product_search_queries,
    product_store_search_url,
)


_HUMAN_GATE_MARKERS = (
    "captcha",
    "recaptcha",
    "hcaptcha",
    "verify you are human",
    "verify you're human",
    "checking your browser",
    "unusual traffic",
    "automated requests",
    "access denied",
)
_UNREACHABLE_MARKERS = (
    "err_address_unreachable",
    "err_name_not_resolved",
    "err_connection_refused",
    "err_connection_reset",
    "err_connection_closed",
    "err_timed_out",
    "ns_error_unknown_host",
)


def _human_gate_reason(title: str, url: str, body: str) -> str | None:
    page_text = " ".join((title, url, body[:12_000])).lower()
    marker = next((item for item in _HUMAN_GATE_MARKERS if item in page_text), None)
    if marker is None:
        return None
    return f"A site verification or access challenge was detected ({marker})."


async def guardrail_node(state: AgentState) -> dict:
    """
    First LangGraph step: block chitchat / non-research prompts (no LLM, no browser).

    Sets status `rejected` when the prompt should not enter the agent loop.
    """
    try:
        assert_actionable_prompt(state.get("user_prompt") or state["prompt"])
    except PromptGuardrailError:
        return {
            "status": "rejected",
            "message": USER_MESSAGE,
            "steps": [],
            "step_count": 0,
            "items": [],
            "sources_used": [],
        }
    return {
        "status": "running",
        "message": None,
    }


def _page_from_config(config: RunnableConfig) -> Page:
    configurable = config.get("configurable") or {}
    page = configurable.get("page")
    if page is None:
        msg = "Playwright page missing from graph config"
        raise RuntimeError(msg)
    return page


def _static_plan(prompt: str, start_url: str) -> str:
    return (
        "- Open the start page and scan headings and link sections.\n"
        f"- Answer: {prompt[:180]}\n"
        f"- Start from: {start_url[:120]}\n"
        "- Use done when the page lists enough links; avoid endless scrolling."
    )


async def plan_node(state: AgentState) -> dict:
    """Optional LLM plan; default is a zero-token static outline."""
    if settings.agent_plan_with_llm:
        llm = _chat_model()
        plan_messages = [
            SystemMessage(
                content="Write 2-3 short bullets. Plain text only, no tools.",
            ),
            HumanMessage(content=f"Goal:\n{state['prompt'][:500]}\nStart URL: {state['start_url']}"),
        ]
        try:
            response = await llm.ainvoke(plan_messages)
            content = response.content if isinstance(response.content, str) else str(response.content)
        except Exception:  # noqa: BLE001
            content = _static_plan(state["prompt"], state["start_url"])
    else:
        content = _static_plan(state["prompt"], state["start_url"])
    return {
        "plan": content,
        "step_count": 0,
        "steps": [],
        "status": "running",
        "message": None,
        "last_error": None,
    }


def _action_streak(steps: list, action_type: ActionType) -> int:
    streak = 0
    for record in reversed(steps):
        if record.proposed_action.action_type == action_type:
            streak += 1
        else:
            break
    return streak


async def observe_node(state: AgentState, config: RunnableConfig) -> dict:
    page = _page_from_config(config)
    snapshot = await build_page_observation(page, settings.max_snapshot_refs)
    try:
        body_text = await page.locator("body").inner_text(timeout=2_000)
    except Exception:  # noqa: BLE001
        body_text = ""
    gate_reason = _human_gate_reason(snapshot["title"], snapshot["final_url"], body_text)
    stores_searched = list(state.get("stores_searched") or [])
    stores_attempted = list(state.get("stores_attempted") or [])
    workflow_id = state.get("workflow_id")
    if workflow_id in {"marketplace", "electronics", "fashion"}:
        host = (urlparse(snapshot["final_url"]).hostname or "").lower()
        for source, source_host in PRODUCT_STORE_HOSTS.items():
            if (host == source_host or host.endswith(f".{source_host}")) and source not in stores_searched:
                stores_searched.append(source)
            if host == source_host or host.endswith(f".{source_host}"):
                if source not in stores_attempted:
                    stores_attempted.append(source)
                break
    snapshot_text = snapshot["snapshot_text"]
    product_workflow = workflow_id in {"marketplace", "electronics", "fashion"}
    if product_workflow and body_text:
        snapshot_text += f"\n\nVisible product and page text:\n{body_text[:1_800]}"
    if product_workflow:
        product_links = [line for line in snapshot["snapshot_text"].splitlines() if "href=" in line][:8]
        page_record_text = "\n".join(product_links) + f"\nVisible page text:\n{body_text[:900]}"
    else:
        page_record_text = snapshot_text
    page_record = f"\n\n--- {snapshot['title']} ({snapshot['final_url']}) ---\n{page_record_text}"
    research_log = state.get("research_log") or ""
    if snapshot["final_url"] not in research_log:
        research_log = (research_log + page_record)[-64_000:]
    return {
        "snapshot_text": snapshot_text,
        "current_title": snapshot["title"],
        "current_url": snapshot["final_url"],
        "human_gate": gate_reason or "",
        "research_log": research_log,
        "stores_searched": stores_searched,
        "stores_attempted": stores_attempted,
    }


def _click_streak(steps: list, ref: int) -> int:
    streak = 0
    for record in reversed(steps):
        action = record.proposed_action
        if action.action_type == ActionType.CLICK and action.ref == ref:
            streak += 1
        else:
            break
    return streak


async def act_node(state: AgentState) -> dict:
    if state.get("human_gate"):
        reason = state["human_gate"]
        return {
            "proposed_action": AgentAction(
                thought=reason,
                action_type=ActionType.NEED_HUMAN,
                reason=(
                    f"{reason} The run is paused. Review the page screenshot and resolve the "
                    "challenge if possible. Resume retries the page in the agent browser."
                ),
            ).model_dump(mode="json"),
        }
    if state.get("workflow_id") in {"marketplace", "electronics", "fashion"}:
        query_options = product_search_queries(state.get("user_prompt") or state["prompt"])
        stage = min(state.get("search_stage", 0), len(query_options) - 1)
        attempted = list(state.get("stores_attempted") or [])
        unavailable = list(state.get("unavailable_sources") or [])
        next_source = next(
            (source for source in PRODUCT_RETAIL_SOURCES if source not in attempted and source not in unavailable),
            None,
        )
        if next_source is not None:
            next_url = product_store_search_url(next_source, query_options[stage])
            return {
                "stores_attempted": [*attempted, next_source],
                "proposed_action": AgentAction(
                    thought=f"Searching {next_source} with a short product keyword query.",
                    action_type=ActionType.NAVIGATE,
                    url=next_url,
                ).model_dump(mode="json"),
            }
        if stage + 1 < len(query_options):
            next_stage = stage + 1
            first_source = PRODUCT_RETAIL_SOURCES[0]
            return {
                "search_stage": next_stage,
                "stores_attempted": list(unavailable),
                "proposed_action": AgentAction(
                    thought="Searching all stores for the next product specification.",
                    action_type=ActionType.NAVIGATE,
                    url=product_store_search_url(first_source, query_options[next_stage]),
                ).model_dump(mode="json"),
            }
    steps = list(state.get("steps") or [])
    if _action_streak(steps, ActionType.SCROLL) >= 2:
        return {
            "proposed_action": AgentAction(
                thought="Page content is visible; finishing without more scrolling.",
                action_type=ActionType.DONE,
            ).model_dump(mode="json"),
        }

    goal = state["prompt"]
    step_count = state.get("step_count", 0)
    if step_count == 0 and state.get("plan"):
        goal = f"Plan:\n{state['plan'][:350]}\n\n{goal}"
    stuck_note = ""
    if steps:
        last = steps[-1]
        if last.proposed_action.action_type == ActionType.CLICK and last.proposed_action.ref is not None:
            ref = last.proposed_action.ref
            if _click_streak(steps, ref) >= 2:
                stuck_note = (
                    f"\n\nSystem: You already clicked ref {ref} multiple times without progress. "
                    "Use scroll, a different ref, navigate with a full https URL from an href, or done."
                )
    prior_pages = state.get("research_log") or ""
    proposed = await propose_next_action(
        goal,
        f"Current page:\n{state['snapshot_text']}\n\nPreviously visited stores:\n{prior_pages}{stuck_note}",
    )
    if (
        proposed.action_type == ActionType.CLICK
        and proposed.ref is not None
        and _click_streak(steps, proposed.ref) >= 2
    ):
        proposed = AgentAction(
            thought="Repeating the same click did not help; scrolling to reveal more content.",
            action_type=ActionType.SCROLL,
        )
    return {"proposed_action": proposed.model_dump(mode="json")}


async def execute_node(state: AgentState, config: RunnableConfig) -> dict:
    page = _page_from_config(config)
    action = AgentAction.model_validate(state["proposed_action"])
    if state.get("workflow_id") in {"marketplace", "electronics", "fashion"} and action.action_type == ActionType.TYPE:
        terms = (action.text or "").split()
        if len(terms) > 4:
            query_options = product_search_queries(state.get("user_prompt") or state["prompt"])
            query_index = min(max(state.get("step_count", 0), 0), len(query_options) - 1)
            action = action.model_copy(update={"text": query_options[query_index]})
    step_index = state.get("step_count", 0) + 1
    execution: dict | None = None
    execution_error: str | None = None
    unavailable_source: str | None = None
    try:
        execution = await execute_action(page, action)
    except (ValueError, Exception) as exc:  # noqa: BLE001
        execution_error = str(exc)
        if is_navigation_context_error(exc):
            execution_error = None
            execution = {"status": "ok", "detail": "recovered_after_navigation"}
        elif (
            state.get("workflow_id") in {"marketplace", "electronics", "fashion"}
            and action.action_type == ActionType.NAVIGATE
            and any(marker in execution_error.lower() for marker in _UNREACHABLE_MARKERS)
        ):
            target_host = (urlparse(action.url or "").hostname or "").lower()
            unavailable_source = next(
                (
                    source for source, source_host in PRODUCT_STORE_HOSTS.items()
                    if target_host == source_host or target_host.endswith(f".{source_host}")
                ),
                None,
            )
            if unavailable_source:
                execution = {
                    "status": "unavailable",
                    "detail": execution_error,
                    "url": action.url,
                }
                execution_error = None

    for attempt in range(3):
        try:
            snapshot = await build_page_observation(page, settings.max_snapshot_refs)
            break
        except Exception as obs_exc:  # noqa: BLE001
            if is_navigation_context_error(obs_exc) and attempt < 2:
                await wait_for_page_stable(page)
                continue
            if execution_error is None:
                execution_error = str(obs_exc)
            snapshot = {
                "title": "",
                "final_url": page.url,
                "snapshot_text": "",
            }
            break

    record = StepRecord(
        step=step_index,
        proposed_action=action,
        execution=execution,
        execution_error=execution_error,
        page_title=snapshot["title"],
        page_url=snapshot["final_url"],
    )
    steps = list(state.get("steps") or [])
    steps.append(record)

    update: dict = {
        "steps": steps,
        "step_count": step_index,
        "current_title": snapshot["title"],
        "current_url": snapshot["final_url"],
        "snapshot_text": snapshot["snapshot_text"],
        "last_error": execution_error,
    }
    if unavailable_source:
        unavailable = list(state.get("unavailable_sources") or [])
        if unavailable_source not in unavailable:
            unavailable.append(unavailable_source)
        update["unavailable_sources"] = unavailable
        update["research_log"] = (
            (state.get("research_log") or "")
            + f"\n\n--- {unavailable_source} --- Could not connect to this store."
        )[-64_000:]
    if execution_error:
        update["status"] = "error"
        update["message"] = execution_error
    return update


async def record_terminal_node(state: AgentState) -> dict:
    """Record done / need_human without browser execution."""
    action = AgentAction.model_validate(state["proposed_action"])
    step_index = state.get("step_count", 0) + 1
    record = StepRecord(
        step=step_index,
        proposed_action=action,
        execution=None,
        execution_error=None,
        page_title=state.get("current_title") or "",
        page_url=state.get("current_url") or state["start_url"],
    )
    steps = list(state.get("steps") or [])
    steps.append(record)
    if action.action_type == ActionType.DONE:
        return {
            "steps": steps,
            "step_count": step_index,
            "status": "done",
            "message": action.thought,
        }
    return {
        "steps": steps,
        "step_count": step_index,
        "status": "need_human",
        "message": action.reason or action.thought,
    }


async def evaluate_node(state: AgentState) -> dict:
    """Decide whether to continue looping."""
    if state.get("status") in ("error", "done", "need_human"):
        return {}
    if state.get("step_count", 0) >= state.get("max_steps", settings.agent_max_steps):
        return {
            "status": "max_steps_reached",
            "message": "Pulling links from the last page we opened.",
        }
    return {}


async def extract_node(state: AgentState) -> dict:
    """Build RecommendationItem list when the run succeeded or hit step limit."""
    status = state.get("status")
    if status not in ("done", "max_steps_reached"):
        return {"items": [], "sources_used": []}

    from urllib.parse import urlparse

    from app.llm.extract import extract_recommendations
    from app.schemas.recommendation import RecommendationItem

    try:
        extraction = await extract_recommendations(
            state["prompt"],
            state.get("research_log") or state.get("snapshot_text") or "",
            page_url=state.get("current_url") or state["start_url"],
        )
        sources_used = set(extraction.sources_used)
        if state.get("workflow_id") in {"marketplace", "electronics", "fashion"}:
            sources_used.update(
                PRODUCT_STORE_HOSTS[source]
                for source in (state.get("stores_searched") or [])
                if source in PRODUCT_STORE_HOSTS
            )
        return {
            "items": [item.model_dump(mode="json") for item in extraction.items],
            "sources_used": sorted(sources_used),
            "research_summary": extraction.summary or "",
        }
    except Exception:  # noqa: BLE001
        page_url = state.get("current_url") or state["start_url"]
        host = urlparse(page_url).hostname
        fallback = RecommendationItem(
            title=state.get("current_title") or "Result",
            url=page_url,
            summary=state.get("message"),
            source_site=host,
        )
        return {
            "items": [fallback.model_dump(mode="json")],
            "sources_used": [host] if host else [],
            "research_summary": "",
        }


async def complete_node(state: AgentState) -> dict:
    """Normalize terminal status."""
    status = state.get("status") or "max_steps_reached"
    if status == "rejected":
        status = "error"
    elif status == "running":
        status = "max_steps_reached"
    return {"status": status}
