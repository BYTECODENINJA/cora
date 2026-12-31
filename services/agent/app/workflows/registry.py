"""Workflow tools: map user intent to allowlisted start URLs and enriched prompts."""

from dataclasses import dataclass
from urllib.parse import quote_plus


PRODUCT_RESEARCH_RULES = (
    "Before searching, decompose the request into explicit specs, budget, and inferred needs. "
    "Never put the full user prompt in a search field: use short 2–4 word queries. Search the "
    "primary bottleneck spec first, then secondary/inferred specs; for local AI workloads infer "
    "a dedicated NVIDIA RTX GPU. Search every configured retail source before deciding: Jumia "
    "Kenya, Saruk, Avechi, eBay, Amazon, Best Buy, Newegg, Nike, and ASOS. Treat Kenyan stores "
    "as equal targets and report any source that could not be searched. Inspect titles and visible "
    "specifications against the user's requirements and budget. After the initial store pass, "
    "cross-check specific model names on other stores. Rank valid matches by spec fit and value. "
    "If no result meets every constraint, return the three closest fits and clearly name each "
    "compromised spec. For multi-item requests, compile one list with direct product links, item "
    "prices, shipping fees (write ‘Calculated at checkout’ when unavailable), and a combined "
    "grand total. Never invent prices, shipping fees, or product URLs. Keep currencies explicit; "
    "do not combine different currencies into one total. Never add to cart, sign in, or purchase."
)
PRODUCT_RETAIL_SOURCES = (
    "Jumia Kenya", "Saruk", "Avechi", "eBay", "Amazon", "Best Buy", "Newegg", "Nike", "ASOS",
)
PRODUCT_STORE_HOSTS = {
    "Jumia Kenya": "jumia.co.ke",
    "Saruk": "saruk.co.ke",
    "Avechi": "avechi.co.ke",
    "eBay": "ebay.com",
    "Amazon": "amazon.com",
    "Best Buy": "bestbuy.com",
    "Newegg": "newegg.com",
    "Nike": "nike.com",
    "ASOS": "asos.com",
}


@dataclass(frozen=True)
class WorkflowTool:
    id: str
    label: str
    description: str
    example_prompt: str
    start_url: str
    sources: tuple[str, ...]
    instructions: str


WORKFLOW_TOOLS: tuple[WorkflowTool, ...] = (
    WorkflowTool(
        id="knowledge",
        label="Articles & books",
        description="Reference pages, programming topics, history, definitions.",
        example_prompt="List well-known books and articles about the JavaScript programming language.",
        start_url="https://en.wikipedia.org/wiki/Main_Page",
        sources=("Wikipedia", "Britannica"),
        instructions=(
            "Use Wikipedia/Britannica. Open the best article, skim Further reading / Bibliography, "
            "then done — do not scroll repeatedly."
        ),
    ),
    WorkflowTool(
        id="news",
        label="News & headlines",
        description="Current events, tech or world news with article links.",
        example_prompt="Summarize today's top technology headlines with links.",
        start_url="https://www.bbc.com/news",
        sources=("BBC News", "Reuters"),
        instructions=(
            "Browse news sources. Prefer BBC News and Reuters. Return headline plus one-line summary and article links."
        ),
    ),
    WorkflowTool(
        id="marketplace",
        label="Products & marketplace",
        description="Compare items, prices when visible, product links only.",
        example_prompt="Find wireless headphones under $150 with good reviews — links only.",
        start_url="https://www.jumia.co.ke/",
        sources=PRODUCT_RETAIL_SOURCES,
        instructions=PRODUCT_RESEARCH_RULES,
    ),
    WorkflowTool(
        id="electronics",
        label="Consumer electronics",
        description="Laptops, phones, components, specs + product links.",
        example_prompt="Find 16-inch laptops with 32GB RAM under $2000.",
        start_url="https://www.bestbuy.com/",
        sources=PRODUCT_RETAIL_SOURCES,
        instructions=PRODUCT_RESEARCH_RULES,
    ),
    WorkflowTool(
        id="fashion",
        label="Fashion & apparel",
        description="Clothing, shoes, style search with store links.",
        example_prompt="Find men's running shoes in size 10 under $120.",
        start_url="https://www.nike.com/",
        sources=PRODUCT_RETAIL_SOURCES,
        instructions=PRODUCT_RESEARCH_RULES,
    ),
    WorkflowTool(
        id="travel",
        label="Travel (info only)",
        description="Flight and hotel ideas — information and links, no booking.",
        example_prompt="Find round-trip flight options from NYC to London next month.",
        start_url="https://www.google.com/travel/flights",
        sources=("Google Flights", "Booking.com"),
        instructions="Travel research only. No bookings. Return options with links on source sites.",
    ),
    WorkflowTool(
        id="entertainment",
        label="Movies & shows",
        description="Ratings, cast notes, links to IMDb or review pages.",
        example_prompt="Find highly rated sci-fi series from the last five years.",
        start_url="https://www.imdb.com/",
        sources=("IMDb", "Rotten Tomatoes"),
        instructions="Entertainment lookup. Return title, short note, and review or info links.",
    ),
    WorkflowTool(
        id="reviews",
        label="Expert reviews",
        description="Buying guides and professional review roundups.",
        example_prompt="Best noise-cancelling headphones according to expert reviews.",
        start_url="https://www.nytimes.com/wirecutter/",
        sources=("Wirecutter", "RTINGS"),
        instructions="Synthesize expert review sites. Return recommendation summary with review links.",
    ),
)

_BY_ID: dict[str, WorkflowTool] = {tool.id: tool for tool in WORKFLOW_TOOLS}


def list_workflow_tools() -> list[WorkflowTool]:
    return list(WORKFLOW_TOOLS)


def get_workflow_tool(workflow_id: str) -> WorkflowTool | None:
    return _BY_ID.get(workflow_id)


def _search_query(user_prompt: str, *, default: str) -> str:
    return user_prompt.strip()[:240] or default


def product_search_queries(user_prompt: str) -> tuple[str, ...]:
    """Build short search phrases from product specs without sending full prompt text."""
    import re

    text = user_prompt.lower()
    category_match = re.search(
        r"\b(laptops?|notebooks?|phones?|smartphones?|headphones?|earbuds?|monitors?|"
        r"tablets?|keyboards?|mice|cameras?|shoes?|trainers?|jackets?|refrigerators?|"
        r"tvs?|televisions?|graphics cards?|gpus?|processors?|cpus?)\b",
        text,
    )
    category = category_match.group(1) if category_match else "products"
    queries: list[str] = []

    def add(*parts: str | None) -> None:
        phrase = " ".join(part.strip() for part in parts if part and part.strip())
        if phrase and phrase not in queries:
            queries.append(phrase)

    ram = re.search(r"\b(\d{1,3}\s?gb)\s*(?:of\s*)?ram\b", text)
    storage = re.search(r"\b(\d+(?:\.\d+)?\s?(?:gb|tb))\s*(?:ssd|storage)\b", text)
    gpu = re.search(r"\b(nvidia\s+)?(rtx\s*\d{3,4}(?:\s*ti|\s*super)?)\b", text)
    cpu = re.search(r"\b(core\s+i[3579](?:-?\d{4,5})?|ryzen\s+[3579]\s*\d{4,5})\b", text)
    screen = re.search(r"\b(\d{1,2}(?:\.\d)?\s?(?:inch|inches|in)\b)", text)
    if any(term in text for term in ("local ai", "run ai models", "llm locally", "local models")):
        add(category, "NVIDIA", "RTX")
    if ram:
        add(category, ram.group(1).replace(" ", ""), "RAM")
    if storage:
        add(category, storage.group(1).replace(" ", ""), "SSD")
    if gpu:
        add(category, gpu.group(2).replace(" ", ""))
    if cpu:
        add(category, cpu.group(1).replace(" ", ""))
    if screen:
        add(category, screen.group(1).replace(" ", ""))
    if not queries:
        specs = re.findall(r"\b(?:wireless|noise cancelling|waterproof|gaming|mechanical|"
                           r"refurbished|used|new)\b", text)
        add(category, *(specs[:3]))
    if queries and len(queries[0].split()) == 1:
        queries[0] = f"{queries[0]} price"
    return tuple(queries[:4] or (category,))


def product_store_search_url(source: str, query: str) -> str:
    """Build an allowlisted, short keyword search URL for a configured retailer."""
    host = PRODUCT_STORE_HOSTS[source]
    term = quote_plus(" ".join(query.split()[:4]))
    search_paths = {
        "jumia.co.ke": f"/catalog/?q={term}",
        "saruk.co.ke": f"/?s={term}&post_type=product",
        "avechi.co.ke": f"/?s={term}&post_type=product",
        "ebay.com": f"/sch/i.html?_nkw={term}",
        "amazon.com": f"/s?k={term}",
        "bestbuy.com": f"/site/searchpage.jsp?st={term}",
        "newegg.com": f"/p/pl?d={term}",
        "nike.com": f"/w?q={term}",
        "asos.com": f"/search/?q={term}",
    }
    return f"https://{host}{search_paths[host]}"


def _knowledge_start_url(user_prompt: str) -> str:
    """Wikipedia full-text search seeded from the user's question."""
    query = _search_query(user_prompt, default="JavaScript programming language")
    return (
        "https://en.wikipedia.org/w/index.php?"
        f"search={quote_plus(query)}&title=Special%3ASearch&fulltext=1"
    )


def _jumia_search_url(user_prompt: str) -> str:
    query = product_search_queries(user_prompt)[0]
    return f"https://www.jumia.co.ke/catalog/?q={quote_plus(query)}"


def _hotel_prompt(user_prompt: str) -> bool:
    lower = user_prompt.lower()
    hints = (
        "hotel",
        "hotels",
        "hostel",
        "accommodation",
        "lodging",
        "stay in",
        "where to stay",
        "booking.com",
    )
    return any(h in lower for h in hints)


def _booking_search_url(user_prompt: str) -> str:
    query = _search_query(user_prompt, default="hotels")
    return f"https://www.booking.com/searchresults.html?ss={quote_plus(query)}"


def _travel_start_url(user_prompt: str, default_flights_url: str) -> str:
    if _hotel_prompt(user_prompt):
        return _booking_search_url(user_prompt)
    return default_flights_url


def resolve_workflow_run(workflow_id: str, user_prompt: str) -> tuple[str, str]:
    """
    Return (allowlisted start_url, agent prompt with workflow context).

    Raises ValueError if workflow_id is unknown.
    """
    tool = get_workflow_tool(workflow_id)
    if tool is None:
        msg = f"Unknown workflow: {workflow_id}"
        raise ValueError(msg)

    start_url = tool.start_url
    if tool.id == "knowledge":
        start_url = _knowledge_start_url(user_prompt)
    elif tool.id in {"marketplace", "electronics", "fashion"}:
        start_url = _jumia_search_url(user_prompt)
    elif tool.id == "travel":
        start_url = _travel_start_url(user_prompt, tool.start_url)

    enriched = (
        f"Workflow: {tool.label}\n"
        f"Curated sources for this run: {', '.join(tool.sources)}.\n"
        f"{tool.instructions}\n\n"
        f"User question:\n{user_prompt.strip()}"
    )
    return start_url, enriched
