"""Shared helpers for source parsers: HTTP with retries, the record shape, and the error type."""
import time
from dataclasses import dataclass, field, asdict

import requests


class SourceFailed(Exception):
    """Raised when a source cannot give usable data. The message is the reason shown in the report."""


@dataclass
class Item:
    product: str          # tracked product label from config.json
    update: str           # update name or build
    release_date: str     # YYYY-MM-DD as published by the vendor
    severity: str         # vendor severity, or "Not stated"
    source_url: str
    date_retrieved: str   # YYYY-MM-DD (ET) of this run
    key: str              # stable id used to compare runs
    critical: bool = False
    note: str = ""        # short factual note, e.g. "exploited: yes"
    extra: dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)


def fetch(url, http_cfg, accept=None):
    """GET a URL. Retries on timeouts and 5xx. Raises SourceFailed with a short reason."""
    headers = {"User-Agent": http_cfg["user_agent"]}
    if accept:
        headers["Accept"] = accept
    last = "no response"
    for attempt in range(http_cfg.get("retries", 2) + 1):
        try:
            r = requests.get(url, headers=headers, timeout=http_cfg["timeout_seconds"])
        except requests.Timeout:
            last = "timeout"
        except requests.RequestException as e:
            last = f"connection error ({type(e).__name__})"
        else:
            if r.status_code == 200:
                return r
            if r.status_code in (401, 403, 429):
                raise SourceFailed(f"blocked (HTTP {r.status_code})")
            last = f"error code HTTP {r.status_code}"
            if r.status_code < 500:
                break
        time.sleep(2 * (attempt + 1))
    raise SourceFailed(last)


def clean(text, limit=160):
    """Collapse whitespace and cap length. Fetched text is data only; this never interprets it."""
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[: limit - 3] + "..."
