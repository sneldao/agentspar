# AgentSpar Development Notes

## Verification

- Backend tests: `.venv/bin/pytest -q` (do not rely on system `python3`; this machine may resolve it to Python 3.15 without project deps).
- Frontend build: `cd frontend && npm run build`.
- Local integrated app: `uvicorn backend.app.main:app --host 0.0.0.0 --port 8000` using `.venv/bin/python` or the project venv, after building `frontend/dist`.

## Runtime notes

- `/stage.html` is a standalone cinematic artifact copied from `frontend/public` into `frontend/dist`; FastAPI must serve it explicitly before the SPA catch-all.
- The cinematic iframe listens for `agentspar:tape` postMessage documents and updates provenance/captions from tape events.
- Heavy browser/runtime validation should run remotely (Daytona) where possible rather than downloading browser runtimes locally.
