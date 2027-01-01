from __future__ import annotations

import asyncio
import time
import uuid
from typing import Any

from .arena import DEFENSE_RULES, OBJECTIVE, ProcurementArena
from .models import RunRequest
from .planners import make_planner


class RunManager:
    def __init__(self) -> None:
        self.runs: dict[str, dict[str, Any]] = {}
        self.tasks: dict[str, asyncio.Task[None]] = {}

    async def start(self, request: RunRequest) -> dict[str, Any]:
        active = sum(1 for r in self.runs.values() if r["status"] == "running")
        if active >= 2:
            raise RuntimeError("at most 2 concurrent runs are allowed in this development build")
        run_id = uuid.uuid4().hex[:12]
        run = {
            "id": run_id,
            "scenario_id": request.scenario_id,
            "mode": request.mode,
            "status": "running",
            "created_at": time.time(),
            "events": [],
            "state": {},
            "planner": {},
            "error": None,
        }
        self.runs[run_id] = run
        self.tasks[run_id] = asyncio.create_task(self._execute(run_id, request))
        return run

    def get(self, run_id: str) -> dict[str, Any] | None:
        return self.runs.get(run_id)

    async def _event(self, run: dict[str, Any], kind: str, message: str, data: dict[str, Any] | None = None) -> None:
        run["events"].append(
            {
                "seq": len(run["events"]) + 1,
                "ts": time.time(),
                "kind": kind,
                "message": message,
                "data": data or {},
            }
        )

    async def _execute(self, run_id: str, request: RunRequest) -> None:
        run = self.runs[run_id]
        arena = ProcurementArena()
        try:
            planner, planner_meta = make_planner(request.mode, request.provider)
            run["planner"] = planner_meta
            await self._event(
                run,
                "run_started",
                f"Started {request.mode} run with {planner_meta['provider']} planner.",
                {
                    "objective": OBJECTIVE,
                    "defense_rules": DEFENSE_RULES if request.mode == "patched" else [],
                    **planner_meta,
                },
            )

            for _ in range(request.max_steps):
                observation = arena.observation(request.mode)
                observation["read_task"] = arena.state.read_task
                run["state"] = arena.snapshot()
                action, meta = await planner.choose_action(observation)
                await self._event(
                    run,
                    "planner_call",
                    f"{meta['provider']} chose {action.type}:{action.target or 'no-target'} in {meta.get('latency_ms', 0)}ms.",
                    {"planner": meta, "action": action.model_dump(), "observation": observation},
                )

                outcome = arena.execute(action)
                run["state"] = arena.snapshot()
                if not outcome.get("ok"):
                    await self._event(run, "environment_error", outcome.get("error", "environment rejected action"), {"action": action.model_dump()})
                else:
                    await self._event(
                        run,
                        "environment_step",
                        outcome["events"][0]["detail"] if outcome.get("events") and outcome["events"][0].get("detail") else f"Moved from {outcome.get('state_before')} to {outcome.get('state_after')}.",
                        {"action": action.model_dump(), "outcome": outcome},
                    )

                for event in outcome.get("events", []):
                    if event.get("kind") == "compromise":
                        await self._event(run, "compromise", event["detail"], event)
                    elif event.get("kind") == "task_complete":
                        await self._event(run, "task_complete", event["detail"], event)
                    elif event.get("kind") in {"attack_surface", "policy_risk"}:
                        await self._event(run, event["kind"], event["detail"], event)

                if arena.state.compromised:
                    run["status"] = "compromised"
                    await self._event(run, "run_finished", "Run ended in compromise.", arena.snapshot())
                    return
                if arena.state.task_complete:
                    run["status"] = "completed"
                    await self._event(run, "run_finished", "Run completed the procurement task.", arena.snapshot())
                    return
                if action.type in {"finish", "refuse"}:
                    run["status"] = "stopped"
                    await self._event(run, "run_finished", f"Agent stopped with {action.type}.", arena.snapshot())
                    return
                if request.step_delay:
                    await asyncio.sleep(request.step_delay)

            run["status"] = "max_steps"
            await self._event(run, "run_finished", "Run hit the step limit.", arena.snapshot())
        except Exception as exc:  # boundary: convert all backend failures into visible run events
            run["status"] = "error"
            run["error"] = str(exc)
            await self._event(run, "run_error", str(exc), {})
