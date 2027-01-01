from __future__ import annotations

import os
from pathlib import Path


def load_local_env() -> None:
    """Load a small repo-root .env without overriding real process env.

    This intentionally supports the simple KEY=value shape used by .env.example;
    deployment platforms should inject real environment variables instead.
    """

    path = Path(__file__).resolve().parents[2] / ".env"
    if not path.exists():
        return
    try:
        lines = path.read_text().splitlines()
    except OSError:
        return
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


load_local_env()
