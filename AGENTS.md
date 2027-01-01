# AgentSpar Development Notes

## Verification

- Backend tests: `.venv/bin/pytest -q` (do not rely on system `python3`; this machine may resolve it to Python 3.15 without project deps).
- Frontend build: `cd frontend && npm run build`.
- Local integrated app: `uvicorn backend.app.main:app --host 0.0.0.0 --port 8000` using `.venv/bin/python` or the project venv, after building `frontend/dist`.

## Runtime notes

- `/stage.html` is a standalone cinematic artifact copied from `frontend/public` into `frontend/dist`; FastAPI must serve it explicitly before the SPA catch-all.
- The cinematic iframe listens for `agentspar:tape` postMessage documents and updates provenance/captions from tape events.
- Heavy browser/runtime validation should run remotely (Daytona) where possible rather than downloading browser runtimes locally.

## Remote browser validation

- Daytona sandbox `agentspar` is for Playwright/browser-heavy validation. Prefer it over local browser downloads.
- Debian trixie needed manual Chromium libraries rather than `playwright install-deps` for playwright 1.49.1; after `python -m playwright install chromium`, install: `libnss3 libnspr4 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 libatspi2.0-0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libdrm2 libxkbcommon0 libasound2 libcups2 fonts-liberation`.
- Remote validation command shape: `PYTHONPATH=backend python -m pytest -q`, then run `MatchRequest(provider="mock", browser="playwright", step_delay=0)` and assert both side browser adapters report `adapter: playwright`.

## Public deployment notes

- Use `deploy/daytona-setup.sh /path/to/repo` inside a fresh Python 3.12 Daytona sandbox, then `deploy/daytona-run.sh`; the service listens on port 8080.
- Live `POST /api/matches` is intentionally rate-limited in memory: 4/IP/hour and 18/global/hour by default. The mock reference tape is unlimited and costs no model quota.
- Never commit or print the repo-root `.env`; it may contain a direct Gemini key or Neon AI Gateway token.
