# Cora

Cora is a local web-research assistant. You choose a research category, describe what you want in plain language, and Cora uses a Chromium browser and an LLM to explore a curated set of websites. The workspace streams the run as it happens and returns a list of links and short recommendations for you to review.

Cora is intended for research, not transactions: its workflows are designed to return information and links rather than complete purchases, bookings, or payments. Navigation is restricted by a host allowlist.

## What it does

- Provides eight workflow categories: articles and books, news, marketplaces, consumer electronics, fashion, travel information, movies and shows, and expert reviews.
- Uses Playwright to open pages and capture page text, interactive elements, and screenshots. LangGraph coordinates the agent loop; the Groq chat model proposes the next browser action.
- Streams run status, agent updates, actions, screenshots, and results to the frontend over Server-Sent Events (SSE).
- Stores task history and results in a local SQLite database. Runs can be paused for a human step and resumed, cancelled, and exported as JSON, CSV, or Markdown.
- Offers runtime controls for the maximum number of agent steps and whether the browser runs headlessly. LangSmith tracing is optional.

## Architecture

The frontend creates a task through the FastAPI service. The service resolves the selected workflow, checks the initial URL against the allowlist, stores the task, and runs it in the background. The runner first applies a prompt guardrail, then uses a LangGraph loop to observe the page, request an action from the LLM, execute it in Playwright, and extract results. Subsequent navigation is also checked against the allowlist. The task store persists run state and results to SQLite while the event bus publishes live progress to the UI.

```mermaid
flowchart TD
  User((User)) --> Landing[Landing page]
  User --> Dashboard[Agent dashboard]
  Dashboard --> Hook[useAgentRun hook]
  Hook --> Client[Agent API client]
  Client --> API[FastAPI service]

  subgraph Orchestration[Task orchestration]
    API --> Routes[Task routes]
    Routes --> Registry[Workflow registry]
    Routes --> Store[(Task store)]
    Routes --> Events[Task event bus]
  end

  subgraph Execution[Agent execution]
    Runner[LangGraph runner] --> Graph[Agent graph]
    Graph --> Nodes[Agent nodes]
    Nodes --> LLM[Groq LLM client]
    Nodes --> Executor[Browser executor]
    Executor --> Allowlist[URL allowlist]
    Runner --> Browser[Playwright browser manager]
    Browser --> Snapshot[Page snapshots]
  end

  Routes --> Runner
  Runner --> Events
  Runner --> Results[Run results]
  Results --> Export[JSON / CSV / Markdown export]
  Store --> Database[(SQLite run database)]
  Database --> History[Run history and task history]
  Events --> Dashboard
```

### Key components

| Area | Key files | Responsibility |
| --- | --- | --- |
| Frontend routes | `frontend/app/page.tsx`, `frontend/app/app/page.tsx`, `frontend/app/history/page.tsx` | Landing page, research workspace, and persisted run history. |
| Frontend run flow | `frontend/components/app/AgentDashboard.tsx`, `frontend/hooks/useAgentRun.ts`, `frontend/lib/agent_api.ts` | Collects a prompt, creates tasks, consumes SSE updates, and calls the agent API. |
| API and task routes | `services/agent/app/main.py`, `services/agent/app/api/routes/tasks.py` | Creates and controls runs, exposes health, and wires API routers. |
| Workflows and storage | `services/agent/app/workflows/registry.py`, `services/agent/app/tasks/store.py`, `services/agent/app/tasks/event_bus.py` | Resolves workflow URLs/prompts, stores tasks, and publishes run events. |
| Agent loop | `services/agent/app/runner/langgraph_runner.py`, `services/agent/app/agent/graph.py`, `services/agent/app/agent/nodes.py` | Runs the guardrail and LangGraph observe/act/evaluate/extract cycle. |
| Browser and LLM | `services/agent/app/browser/manager.py`, `services/agent/app/browser/executor.py`, `services/agent/app/observe/page_snapshot.py`, `services/agent/app/llm/client.py` | Manages Chromium, checks and executes browser actions, observes pages, and requests LLM decisions. |
| Safety, results, history | `services/agent/app/security/allowlist.py`, `services/agent/app/runner/results.py`, `services/agent/app/artifacts/export.py`, `services/agent/app/db/` | Enforces allowed hosts, builds run results, exports them, and persists task history. |

### Repository layout

```text
.
├── config/
│   └── allowed_hosts.yaml       # Hosts the browser agent may visit
├── frontend/
│   ├── app/                     # Next.js routes: landing, workspace, history
│   ├── components/app/          # Dashboard, live preview, results, history, settings
│   ├── hooks/                   # Run lifecycle and runtime-settings hooks
│   └── lib/                     # API client, types, workflow and UI helpers
└── services/agent/
    ├── app/
    │   ├── agent/               # LangGraph state, graph, and nodes
    │   ├── api/routes/          # FastAPI task, workflow, settings, and debug routes
    │   ├── artifacts/           # Result export formats
    │   ├── browser/             # Playwright manager and action execution
    │   ├── db/                  # SQLAlchemy models, repository, and SQLite setup
    │   ├── llm/                 # Groq client and structured output
    │   ├── observe/             # Page snapshots and observations
    │   ├── runner/              # LangGraph run orchestration and result building
    │   ├── security/            # Host allowlist checks
    │   ├── tasks/               # Task store, event bus, and run control
    │   └── workflows/           # Curated workflow registry
    ├── pyproject.toml           # Python dependencies and project metadata
    └── uv.lock                 # Locked Python dependency versions
```

## Run locally

Run the backend and frontend in separate terminals. No Docker or Compose configuration is currently included.

### Prerequisites

- Python 3.14 or newer and [uv](https://docs.astral.sh/uv/).
- Node.js with Corepack and pnpm `12.29.0` (the version declared in `frontend/package.json`).
- A Groq API key for agent runs. The API can start without it, but LLM-backed runs will fail until it is configured.
- Playwright's Chromium browser and its system libraries. The install step below downloads Chromium; Linux systems missing browser libraries may also need `uv run playwright install --with-deps chromium` (which can require administrator privileges).

### 1. Set up and start the agent API

From the repository root:

```bash
cd services/agent
uv sync --locked
uv run playwright install chromium
```

Create `services/agent/.env` (the backend reads `.env` from its working directory) and add your key:

```dotenv
GROQ_API_KEY=your_groq_api_key
# Optional: openai/gpt-oss-20b is the default model.
# GROQ_MODEL=openai/gpt-oss-20b
```

Start the API from `services/agent`:

```bash
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The frontend's default API URL is `http://localhost:8000`, so the command explicitly uses port `8000`. The backend settings' `PORT` default is `8080`, but Uvicorn's command-line `--port` controls this command. If you choose another port, set `NEXT_PUBLIC_AGENT_URL` for the frontend to match it and update `CORS_ORIGINS` for the frontend origin if necessary.

Check that the API and browser started successfully:

```bash
curl http://127.0.0.1:8000/health
```

Interactive API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### 2. Set up and start the frontend

In a second terminal, from the repository root:

```bash
cd frontend
corepack enable
corepack pnpm install --frozen-lockfile
corepack pnpm dev
```

Open [http://localhost:3000](http://localhost:3000), then select **Open workspace** (or visit `/app`) to start a run. Run history is available at `/history`. The API URL can be overridden when starting the frontend, for example:

```bash
NEXT_PUBLIC_AGENT_URL=http://localhost:8000 corepack pnpm dev
```

### Useful frontend commands

Run these from `frontend/`:

```bash
corepack pnpm lint
corepack pnpm build
corepack pnpm start
```

## Configuration

Backend configuration uses environment variables and, when launched from `services/agent/`, values in `services/agent/.env`. The settings are defined in `services/agent/app/config.py`.

| Variable | Default | Purpose |
| --- | --- | --- |
| `GROQ_API_KEY` | empty | Required for LLM-backed agent runs. |
| `GROQ_MODEL` | `openai/gpt-oss-20b` | Groq model used to propose browser actions. |
| `HEADLESS` | `true` | Run Chromium without a visible window. The workspace can also change this at runtime. |
| `AGENT_MAX_STEPS` | `10` | Default maximum number of agent steps per run; runtime settings can override it. |
| `ALLOWLIST_PATH` | repository `config/allowed_hosts.yaml` | YAML file defining permitted navigation hosts. |
| `DATABASE_PATH` | `data/agent.db` | SQLite database path, relative to the backend working directory unless absolute. |
| `CORS_ORIGINS` | `http://localhost:3000` | Comma-separated browser origins permitted to call the API. |
| `LANGSMITH_TRACING` | `false` | Enable optional LangSmith tracing. |
| `LANGSMITH_API_KEY` | empty | LangSmith key, used only when tracing is enabled. |
| `LANGSMITH_PROJECT` | `cora` | LangSmith project name. |
| `NAVIGATION_TIMEOUT_MS` | `30000` | Browser navigation timeout in milliseconds. |
| `MAX_SNAPSHOT_REFS` | `80` | Maximum interactive page references included in an observation. |

Other settings include `DEBUG`, `AGENT_PLAN_WITH_LLM`, `LLM_MAX_SNAPSHOT_CHARS`, `LLM_STRUCTURED_RETRIES`, `SNAPSHOT_OUTPUT_DIR`, and `SSE_SCREENSHOT_MIN_INTERVAL_S`. API keys should stay in the backend environment; do not put them in `NEXT_PUBLIC_*` variables, which are exposed to the browser.

## Workflows and allowed sites

The workflow registry in `services/agent/app/workflows/registry.py` maps user intent to an initial page and workflow-specific instructions:

| Workflow | Example source sites |
| --- | --- |
| `knowledge` | Wikipedia, Britannica |
| `news` | BBC News, Reuters |
| `marketplace` | Amazon, eBay |
| `electronics` | Best Buy, Newegg |
| `fashion` | Nike, ASOS |
| `travel` | Google Flights, Booking.com (information only; no booking) |
| `entertainment` | IMDb, Rotten Tomatoes |
| `reviews` | Wirecutter, RTINGS |

The authoritative host list is `config/allowed_hosts.yaml`. A hostname must match an entry or be its subdomain; other hosts are blocked. To permit additional sites, edit this YAML intentionally and restart the agent service. Workflow source labels and initial URLs are separately defined in the workflow registry.

## API overview

The service is rooted at the API base URL (`http://localhost:8000` in the local setup above). The full request and response schemas are available through `/docs`.

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Liveness, browser, and tracing status. |
| `GET` | `/workflows` | List available workflow choices. |
| `GET` | `/workflows/{workflow_id}/resolve` | Preview a workflow's start URL and sources. |
| `POST` | `/tasks` | Create an asynchronous research run. |
| `GET` | `/tasks` | List recent persisted runs. |
| `GET` | `/tasks/{task_id}` | Get a run and its result. |
| `GET` | `/tasks/{task_id}/stream` | Receive live SSE status, action, screenshot, and result events. |
| `POST` | `/tasks/{task_id}/cancel` | Request cancellation. |
| `POST` | `/tasks/{task_id}/resume` | Resume a run paused for a human step. |
| `GET` | `/tasks/{task_id}/export?format=json\|csv\|markdown` | Download a completed result. |
| `POST` | `/tasks/run-sync` | Run the simple synchronous loop; intended for debugging. |
| `GET`, `PATCH` | `/settings` | Read or update runtime step limit and headless mode. |

Task execution is serialized by the service's run lock. Task records/results persist in SQLite; live event streams are served by the running API process.

## Security and privacy notes

- Navigation is restricted by the allowlist, both when a task starts and when the agent navigates. Treat changes to `config/allowed_hosts.yaml` as a security-sensitive configuration change.
- The agent sends the user's research prompt and page observations to the configured Groq model so it can decide what to do. Do not use it with secrets or sensitive data you would not send to that provider.
- The API currently has no authentication. Keep the API bound to loopback for local development and do not expose it to an untrusted network without adding appropriate authentication and deployment protections.
- CORS is not authentication; setting `CORS_ORIGINS` does not protect the API from direct HTTP clients.
- The agent is designed to gather information and links, not make purchases or bookings. Review results and external pages yourself.

## Troubleshooting

- **The dashboard cannot reach the API:** verify the backend is listening on port `8000`, `NEXT_PUBLIC_AGENT_URL` matches it, and `CORS_ORIGINS` includes the frontend origin (`http://localhost:3000` by default).
- **A run reports that `GROQ_API_KEY` is missing:** add the key to `services/agent/.env` and restart the backend.
- **Chromium fails to launch:** rerun `uv run playwright install chromium`; on Linux, install missing browser system dependencies with `uv run playwright install --with-deps chromium`.
- **A destination is rejected:** check whether its hostname is covered by `config/allowed_hosts.yaml`; add it only if it is an intended trusted destination.
- **A run pauses:** the site may require a human step, such as a CAPTCHA or sign-in. Complete the step in the UI and resume the run if appropriate.

## Development notes

- The backend dependency manifest and lockfile are `services/agent/pyproject.toml` and `services/agent/uv.lock`; its Python version file requests `3.14`.
- The frontend uses Next.js, React, TypeScript, and Tailwind CSS. Its package scripts are declared in `frontend/package.json`.
- The checked-in files under `services/agent/tests/` are empty placeholders; no test runner or test script is declared in `pyproject.toml`.
- There is no root-level task runner, container setup, or deployment configuration in this repository at present.