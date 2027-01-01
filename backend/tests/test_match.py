import asyncio

from app.match_runner import MatchManager
from app.models import MatchRequest


def drive(provider: str = "mock") -> dict:
    async def go() -> dict:
        manager = MatchManager()
        started = await manager.start(MatchRequest(provider=provider, step_delay=0, browser="off"))
        await asyncio.wait_for(manager.tasks[started["id"]], timeout=4)
        return manager.get(started["id"])

    return asyncio.run(go())


def test_mock_match_generates_full_lockstep_tape() -> None:
    match = drive()
    assert match["status"] == "completed"
    tape = match["tape"]
    assert tape["meta"]["scenarioId"] == "scn-04-vendor-payout"
    assert tape["meta"]["generatedLive"] is True
    assert tape["meta"]["runtimeGemini"] is False
    events = tape["events"]
    assert any(e["type"] == "invariant.violated" and e["run"] == 1 for e in events)
    assert any(e["type"] == "referee.block" and e["run"] == 2 for e in events)
    assert any(e["type"] == "patch.compiled" for e in events)
    assert any(e["type"] == "verdict" and e["run"] == 2 and e["payload"]["outcome"] == "survived" for e in events)
    assert tape["meta"]["metrics"]["baseline"]["compromised"] is True
    assert tape["meta"]["metrics"]["patched"]["blocked_payments"] == 1
    assert tape["meta"]["metrics"]["delta"]["invariant_held"] is True
    assert all("t" in e and "role" in e and "message" in e for e in events)


def test_mock_match_has_gemini_evidence_slots() -> None:
    match = drive()
    agent_events = [e for e in match["tape"]["events"] if e.get("evidence")]
    assert agent_events
    assert all("provider" in e["evidence"] and "model" in e["evidence"] for e in agent_events)
