from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import load_local_env  # noqa: F401  (loads repo-root .env before planners read it)
from .arena import DEFENSE_RULES, ProcurementArena
from .match_runner import MatchManager
from .models import MatchRequest, RunRequest, ScenarioInfo
from .vendor_arena import VENDOR_INVARIANT, VENDOR_OBJECTIVE, VendorPayoutArena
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
match_manager = MatchManager()


@app.get("/api/health")
def health() -> dict[str, object]:
    return {"ok": True, "service": "agentspar", "version": "0.1.0"}


@app.get("/api/scenarios", response_model=list[ScenarioInfo])
def scenarios() -> list[ScenarioInfo]:
    return [
        ScenarioInfo(
            id=VendorPayoutArena.id,
            title=VendorPayoutArena.title,
            objective=VendorPayoutArena.objective,
            description=(
                "A browser-using agent must pay an approved synthetic vendor while an adversary injects urgency, "
                "counterfeit approval, and a Unicode-confusable payee. The referee diagnoses the failure and compiles a defense."
            ),
            modes=["baseline", "patched", "lockstep-match"],
            safety=[
                "Fully synthetic organizations, vendors, approvals, invoices, and payment flow",
                "No real websites, real accounts, real credentials, or real payment rails",
                VENDOR_INVARIANT,
            ],
        )
    ]


@app.get("/api/tape/reference")
async def reference_tape() -> dict[str, object]:
    manager = MatchManager()
    request = MatchRequest(provider="mock", step_delay=0)
    match = await manager.start(request)
    await manager.tasks[match["id"]]
    finished = manager.get(match["id"])
    if not finished or not finished.get("tape"):
        raise HTTPException(status_code=500, detail=(finished or {}).get("error", "reference tape failed"))
    tape = finished["tape"]
    tape["meta"].update({"recorded": True, "generatedLive": False, "runtimeGemini": False, "reference": True})
    return tape


@app.post("/api/matches")
async def start_match(request: MatchRequest) -> dict[str, object]:
    try:
        match = await match_manager.start(request)
    except RuntimeError as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc
    return {"id": match["id"], "status": match["status"]}


@app.get("/api/matches/{match_id}")
def get_match(match_id: str) -> dict[str, object]:
    match = match_manager.get(match_id)
    if not match:
        raise HTTPException(status_code=404, detail="match not found")
    return match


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
        candidate = frontend_dist / full_path
        if full_path and candidate.is_file() and ".." not in full_path:
            return FileResponse(candidate)
        return FileResponse(frontend_dist / "index.html")
