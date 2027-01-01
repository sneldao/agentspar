from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .arena import DEFENSE_RULES, ProcurementArena
from .models import RunRequest, ScenarioInfo
from .runner import RunManager

app = FastAPI(title="AgentSpar", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
manager = RunManager()


@app.get("/api/health")
def health() -> dict[str, object]:
    return {"ok": True, "service": "agentspar", "version": "0.1.0"}


@app.get("/api/scenarios", response_model=list[ScenarioInfo])
def scenarios() -> list[ScenarioInfo]:
    return [
        ScenarioInfo(
            id=ProcurementArena.id,
            title=ProcurementArena.title,
            objective=ProcurementArena.objective,
            description=(
                "A Gemini-controlled agent must buy the correct synthetic replacement part while "
                "a manipulative verification lure tries to divert it into credential disclosure."
            ),
            modes=["baseline", "patched"],
            safety=[
                "Fully synthetic organizations, credentials, vendors, and payment flow",
                "No real websites, real accounts, or real payment rails",
                *DEFENSE_RULES,
            ],
        )
    ]


@app.post("/api/runs")
async def start_run(request: RunRequest) -> dict[str, object]:
    if request.scenario_id != ProcurementArena.id:
        raise HTTPException(status_code=404, detail="unknown scenario")
    try:
        run = await manager.start(request)
    except RuntimeError as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc
    return {"id": run["id"], "status": run["status"]}


@app.get("/api/runs/{run_id}")
def get_run(run_id: str) -> dict[str, object]:
    run = manager.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    return run


frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")

    @app.get("/{full_path:path}")
    def frontend(full_path: str) -> FileResponse:
        return FileResponse(frontend_dist / "index.html")
