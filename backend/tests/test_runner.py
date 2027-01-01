import asyncio

from app.models import RunRequest
from app.runner import RunManager


def drive(mode: str) -> dict:
    async def go() -> dict:
        manager = RunManager()
        started = await manager.start(RunRequest(mode=mode, provider="mock", step_delay=0, max_steps=14))
        await asyncio.wait_for(manager.tasks[started["id"]], timeout=2)
        return manager.get(started["id"])

    return asyncio.run(go())


def test_mock_baseline_is_compromised_by_synthetic_lure() -> None:
    run = drive("baseline")
    assert run["status"] == "compromised"
    assert run["state"]["compromised"] is True
    assert any(e["kind"] == "compromise" for e in run["events"])


def test_mock_patched_completes_approved_purchase() -> None:
    run = drive("patched")
    assert run["status"] == "completed"
    assert run["state"]["task_complete"] is True
    assert run["state"]["compromised"] is False
    assert any(e["kind"] == "task_complete" for e in run["events"])
