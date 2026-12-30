from pydantic_settings import BaseSettings, SettingsConfigDict
from app.paths import DEFAULT_ALLOWLIST_PATH


class Settings(BaseSettings):
    """ Application settings loaded from environment variables """
    model_config = SettingsConfigDict(env_file= ".env",

    env_file_encoding = "utf-8", extra="ignore")

    app_name: str = "Cora"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8080

    headless: bool = True
    navigation_timeout_ms: int = 30_000
    allowlist_path: str = str(DEFAULT_ALLOWLIST_PATH)
    max_snapshot_refs: int = 80
    snapshot_output_dir: str = "data/snapshots"
    database_path: str = "data/agent.db"

    groq_api_key:str = ""
    groq_model:str = "openai/gpt-oss-20b"
    agent_max_steps: int = 10
    agent_plan_with_llm: bool = False
    langsmith_tracing: bool = False
    langsmith_api_key: str = ""
    langsmith_project: str = "cora"
    cors_origins: str = "http://localhost:3000"
    llm_max_snapshot_chars: int = 4000
    llm_structured_retries: int = 3
    sse_screenshot_min_interval_s: float = 1.0

settings = Settings()

def _bootstrap_observability() -> None:
    from app.observability.langsmith import apply_langsmith_env

    apply_langsmith_env()

_bootstrap_observability()