from functools import lru_cache
from http.client import HTTPException
from pathlib import Path
from urllib.parse import urlparse

import yaml

from app.paths import DEFAULT_ALLOWLIST_PATH


@lru_cache
def load_allowed_hosts(allowlist_path: str | None = None) -> frozenset[str]:
    """Load Normalised histnames from YAML allowlist.  """

    path = Path(allowlist_path) if allowlist_path else DEFAULT_ALLOWLIST_PATH
    if not path.is_file():
        msg = f"Allowlist file {path} not found."
        raise FileNotFoundError(msg)

    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)

    hosts = data.get("hosts", []) if isinstance(data, dict) else None
    if not hosts:
        msg = f"No hosts found in allowlist {path}"
        raise ValueError(msg)

    return frozenset[str](str(h).lower() for h in hosts)

def assert_url_allowed(url: str, allowlist_path: str | None = None) -> None:
    """Raise HTTP 403 if the url host is not on the allowed list."""

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise HTTPException(status_code=400, detail="URL must use HTTPS or HTTP")

    hostname = (parsed.hostname or "").lower()
    if not hostname:
        raise HTTPException(status_code=400, detail="URL must include a host")

    allowed = load_allowed_hosts[str](allowlist_path)
    if hostname not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Host {hostname} not allowed in allowlist {allowlist_path}"
        )
