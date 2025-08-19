"""External API service utilities.

Provides a single helper to call external HTTP endpoints using `requests`
with consistent error handling and a standardized JSON-like return format.

Environment variables (optional):
- EXTERNAL_API_BASE_URL: base URL used when `endpoint` is relative.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Optional
from urllib.parse import urljoin

import requests


def _build_url(endpoint: str) -> str:
    """Build an absolute URL from a possibly relative endpoint."""
    if endpoint.startswith("http://") or endpoint.startswith("https://"):
        return endpoint
    base = os.getenv("EXTERNAL_API_BASE_URL", "").rstrip("/")
    if not base:
        # If no base provided, treat endpoint as-is (may fail if not absolute)
        return endpoint
    return urljoin(base + "/", endpoint.lstrip("/"))


def consultar_api_externa(endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Call an external API endpoint using HTTP GET and return a standardized result.

    Args:
        endpoint: Absolute URL (https://...) or relative path ("/v1/items").
        params: Querystring parameters as a dict.

    Returns:
        A dict with keys: success (bool), status_code (int|None), data (Any|None),
        error (dict|None), url (str).
    """
    url = _build_url(endpoint)
    try:
        resp = requests.get(url, params=params, timeout=15)
        status_code = resp.status_code
        resp.raise_for_status()
        try:
            data = resp.json()
        except ValueError:
            data = {"raw": resp.text}
        return {
            "success": True,
            "status_code": status_code,
            "data": data,
            "error": None,
            "url": url,
        }
    except requests.HTTPError as e:
        response = getattr(e, "response", None)
        status_code = getattr(response, "status_code", None)
        detail: Any
        if response is not None:
            try:
                detail = response.json()
            except ValueError:
                detail = response.text
        else:
            detail = str(e)
        return {
            "success": False,
            "status_code": status_code,
            "data": None,
            "error": {"message": "HTTP error", "detail": detail, "type": "http_error"},
            "url": url,
        }
    except requests.RequestException as e:
        return {
            "success": False,
            "status_code": None,
            "data": None,
            "error": {"message": str(e), "type": "request_exception"},
            "url": url,
        }
