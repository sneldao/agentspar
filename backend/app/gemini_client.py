from __future__ import annotations

import os
from typing import Any


def neon_gateway_configured() -> bool:
    return bool(os.environ.get("NEON_AI_GATEWAY_TOKEN") and os.environ.get("NEON_AI_GATEWAY_BASE_URL"))


def direct_gemini_configured() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))


def gemini_configured() -> bool:
    return direct_gemini_configured() or neon_gateway_configured()


def gateway_name() -> str:
    if neon_gateway_configured():
        return "neon-ai-gateway"
    return "google-ai-studio"


def make_gemini_client() -> Any:
    """Create a google-genai client for either direct Gemini API or Neon's Gemini endpoint.

    Neon's gateway implements the Gemini generateContent endpoint but expects a
    bearer credential rather than x-goog-api-key. The SDK still requires a
    non-empty api_key field, so a placeholder is used only when the explicit
    Authorization header is present.
    """

    from google import genai
    from google.genai import types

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

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY/GOOGLE_API_KEY or Neon AI Gateway env is required")
    return genai.Client(api_key=api_key)


def thinking_config(env_var: str, default: str = "LOW") -> Any:
    from google.genai import types

    raw = os.environ.get(env_var, default).strip().upper()
    level = getattr(types.ThinkingLevel, raw, types.ThinkingLevel.LOW)
    return types.ThinkingConfig(thinking_level=level)
