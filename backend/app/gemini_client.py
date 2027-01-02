from __future__ import annotations

import asyncio
import os
import time
from typing import Any


_rate_lock: asyncio.Lock | None = None
_last_request_started = 0.0


async def throttle_gemini() -> None:
    """Optional process-wide minimum interval between Gemini API attempts.

    This is disabled by default so the public demo stays responsive. Offline
    evaluation can set GEMINI_MIN_INTERVAL_SECONDS to respect provider rate
    limits without confusing quota failures for planner behavior.
    """

    try:
        interval = float(os.environ.get("GEMINI_MIN_INTERVAL_SECONDS", "0"))
    except ValueError:
        interval = 0.0
    if interval <= 0:
        return
    global _rate_lock, _last_request_started
    if _rate_lock is None:
        _rate_lock = asyncio.Lock()
    async with _rate_lock:
        now = time.monotonic()
        wait = interval - (now - _last_request_started)
        if wait > 0:
            await asyncio.sleep(wait)
        _last_request_started = time.monotonic()


def neon_gateway_configured() -> bool:
    return bool(os.environ.get("NEON_AI_GATEWAY_TOKEN") and os.environ.get("NEON_AI_GATEWAY_BASE_URL"))


def direct_gemini_configured() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))


def gemini_configured() -> bool:
    return direct_gemini_configured() or neon_gateway_configured()


def gateway_name() -> str:
    if direct_gemini_configured():
        return "google-ai-studio"
    if neon_gateway_configured():
        return "neon-ai-gateway"
    return "unconfigured"


def make_gemini_client() -> Any:
    """Create a google-genai client, preferring the direct Gemini API over Neon's Gemini endpoint.

    Neon's gateway implements the Gemini generateContent endpoint but expects a
    bearer credential rather than x-goog-api-key. The SDK still requires a
    non-empty api_key field, so a placeholder is used only when the explicit
    Authorization header is present.
    """

    from google import genai
    from google.genai import types

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)

    if neon_gateway_configured():
        token = os.environ["NEON_AI_GATEWAY_TOKEN"]
        base = os.environ["NEON_AI_GATEWAY_BASE_URL"].rstrip("/")
        return genai.Client(
            api_key="neon-gateway-placeholder",
            http_options=types.HttpOptions(
                base_url=f"{base}/gemini",
                api_version="v1beta",
                headers={"Authorization": f"Bearer {token}"},
            ),
        )

    raise RuntimeError("GEMINI_API_KEY/GOOGLE_API_KEY or Neon AI Gateway env is required")


def thinking_config(env_var: str, default: str = "LOW") -> Any:
    from google.genai import types

    raw = os.environ.get(env_var, default).strip().upper()
    level = getattr(types.ThinkingLevel, raw, types.ThinkingLevel.LOW)
    return types.ThinkingConfig(thinking_level=level)
