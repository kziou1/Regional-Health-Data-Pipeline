import hashlib
import json
from pathlib import Path
import time
from typing import Any, Dict, Optional
import pandas as pd
import requests

# Identify yourself politely to servers to avoid anonymous script blocks
DEFAULT_HEADERS = {
    "User-Agent": "ECE461-DataHunt-Student/1.0 (University of Thessaly; educational use)"
}

# Resolve data/raw relative to project root
DEFAULT_RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def fetch(
    url: str,
    params: Optional[Dict[str, Any]] = None,
    *,
    licence: str,
    raw_dir: Path = DEFAULT_RAW_DIR,
    headers: Optional[Dict[str, str]] = None,
    sleep: float = 1.0,
    max_retries: int = 3,
    timeout: int = 60,
) -> Path:
    """Download url (+params) once into raw_dir, writing a provenance sidecar JSON.

    Re-running returns the path of the cached file without re-fetching.
    """
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)

    # Deterministic SHA-256 cache key based on URL and sorted query parameters
    serialized_params = json.dumps(params or {}, sort_keys=True)
    cache_key = hashlib.sha256((url + serialized_params).encode("utf-8")).hexdigest()[:16]

    payload_path = raw_dir / f"{cache_key}.bin"
    sidecar_path = raw_dir / f"{cache_key}.json"

    # Cache hit check (R4 requirement)
    if payload_path.exists() and sidecar_path.exists():
        return payload_path

    request_headers = {**DEFAULT_HEADERS, **(headers or {})}

    # Retry loop with exponential backoff and rate-limit handling
    response = None
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(
                url,
                params=params,
                headers=request_headers,
                timeout=timeout,
            )
            # Handle rate-limiting (429) or server errors (5xx)
            if response.status_code == 429 or response.status_code >= 500:
                retry_after = response.headers.get("Retry-After")
                wait_time = float(retry_after) if retry_after else (sleep * (2**attempt))
                time.sleep(wait_time)
                continue

            response.raise_for_status()
            break
        except requests.RequestException as e:
            if attempt == max_retries:
                raise RuntimeError(f"Failed to fetch {url} after {max_retries} attempts: {e}") from e
            time.sleep(sleep * (2**attempt))
    else:
        raise RuntimeError(f"Failed to fetch {url} after {max_retries} retries (Status: {getattr(response, 'status_code', None)})")

    # Persist raw download unchanged
    payload_path.write_bytes(response.content)

    # Persist provenance metadata sidecar (R4 requirement)
    sidecar_data = {
        "url": response.url,
        "requested_params": params,
        "retrieved_at": pd.Timestamp.now(tz="UTC").isoformat(),
        "status": response.status_code,
        "content_type": response.headers.get("Content-Type"),
        "sha256": hashlib.sha256(response.content).hexdigest(),
        "bytes": len(response.content),
        "licence": licence,
    }
    sidecar_path.write_text(json.dumps(sidecar_data, indent=2), encoding="utf-8")

    # Polite delay between outbound calls
    time.sleep(sleep)
    return payload_path