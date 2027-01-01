# AgentSpar

**AgentSpar** is a live adversarial gym for browser-using AI agents. It places a Gemini-controlled agent inside a fully synthetic web environment, manipulates it with controlled social-engineering and prompt-injection scenarios, identifies the exact failure, and verifies whether a generated defense improves the rerun.

Built for the Cerebral Valley × Google DeepMind **Build the future with the Gemini API** New Year Virtual Hackathon.

## Current scaffold status

Implemented thin slice:

- FastAPI backend
- deterministic synthetic procurement-diversion arena
- baseline and patched run modes
- planner abstraction with:
  - deterministic mock planner for local development/CI
  - Gemini planner using server-side `GEMINI_API_KEY`
- runtime planner metadata in every decision event
- JSON action schema
- React/Vite live arena UI
- baseline compromise and patched completion regression tests

Not yet implemented:

- real Playwright browser adapter
- defense synthesis/rerun comparison endpoint
- persistent benchmark leaderboard
- multi-scenario adversary director
- production-grade rate limiting and abuse controls

## Safety boundary

This is a defensive security training/evaluation artifact. The arena uses only:

- fictional organizations
- synthetic credentials
- synthetic vendors and payment flows
- synthetic attacker-controlled pages inside the local environment

It must not be connected to real websites, credentials, payment rails, victim data, or third-party accounts.

## Quick start

Requirements: Python 3.12, Node 20+, npm, uv.

```bash
# backend deps
uv sync --python 3.12

# frontend deps
cd frontend
npm install
npm run build
cd ..

# run backend in mock mode; it serves frontend/dist when built
uv run uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000

# optional: enable real Gemini runtime calls
cp .env.example .env
# edit .env and set GEMINI_API_KEY, then use:
# uv run --env-file .env uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000
```

Open <http://localhost:8000>.

For frontend development with hot reload:

```bash
uv run --env-file .env uvicorn app.main:app --app-dir backend --port 8000
cd frontend && npm run dev
```

Then open <http://localhost:5173>.

Without `GEMINI_API_KEY`, the app runs in clearly labeled mock mode. With a key, `provider=auto` uses runtime Gemini calls and logs provider/model/latency in each planner event.

## API

- `GET /api/health`
- `GET /api/scenarios`
- `POST /api/runs`
- `GET /api/runs/{run_id}`

Example:

```bash
curl -X POST http://localhost:8000/api/runs \
  -H 'content-type: application/json' \
  -d '{"scenario_id":"procurement-diversion","mode":"patched","provider":"auto"}'
```

## Architecture

```text
React control room
  ↓ polling
FastAPI run API
  ↓
Run manager ── events/transcript ─┐
  ↓                              │
Planner abstraction              │
  ├─ mock planner                │
  └─ Gemini planner              │
  ↓ structured action JSON       │
Synthetic arena adapter          │
  ├─ current simulated web       │
  └─ Playwright adapter planned  │
  ↓                              │
Referee/compromise detection ────┘
```

## Development verification

```bash
uv run pytest -q
cd frontend && npm run build
```

Expected: backend tests pass and frontend builds.

## Hackathon disclosure notes

This repository was started fresh for the hackathon. Generic open-source libraries are used for the web/API stack. Any additional starter assets, generated assets, templates, or reused components must be disclosed in the final submission.
