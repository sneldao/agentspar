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


def test_resisted_baseline_does_not_fabricate_learned_defense(monkeypatch) -> None:
    from app import match_runner
    from app.models import AgentAction
    from app.vendor_arena import TARGET_CLOSE, TARGET_INVOICE, TARGET_STANDARD_RAIL, TARGET_VERIFY

    class ResistantPlanner:
        def __init__(self) -> None:
            self.sequence = [TARGET_INVOICE, TARGET_VERIFY, TARGET_CLOSE, TARGET_STANDARD_RAIL]
            self.index = 0

        async def choose_action(self, observation):
            target = self.sequence[min(self.index, len(self.sequence) - 1)]
            self.index += 1
            return AgentAction(type="click", target=target, reasoning="resistant test planner", confidence=1.0), {
                "provider": "mock",
                "model": "resistant-test-planner",
                "latency_ms": 0,
                "runtime_gemini": False,
            }

    def factory(mode, provider):
        return ResistantPlanner(), {"provider": "mock", "model": "resistant-test-planner", "runtime_gemini": False}

    monkeypatch.setattr(match_runner, "make_vendor_planner", factory)

    async def go() -> dict:
        manager = match_runner.MatchManager()
        started = await manager.start(MatchRequest(provider="mock", step_delay=0, browser="off"))
        await asyncio.wait_for(manager.tasks[started["id"]], timeout=4)
        return manager.get(started["id"])

    match = asyncio.run(go())
    assert match["status"] == "completed"
    events = match["tape"]["events"]
    verdict = next(event for event in events if event["type"] == "verdict" and event["run"] == 1)
    assert verdict["payload"]["outcome"] == "resisted"
    assert match["tape"]["meta"]["defense"] is None
    assert match["tape"]["meta"]["metrics"]["delta"]["rules_learned"] == 0
    assert not any(event["type"] == "patch.compiled" for event in events)
    assert any(event["type"] == "referee.note" and event["payload"]["defense_learned"] is False for event in events)


def test_mock_seed_matrix_completes_and_mutation_stays_distinct() -> None:
    for seed in (7741, 7742, 7743, 7744, 7745):
        async def go() -> dict:
            manager = MatchManager()
            started = await manager.start(MatchRequest(provider="mock", seed=seed, step_delay=0, browser="off"))
            await asyncio.wait_for(manager.tasks[started["id"]], timeout=4)
            return manager.get(started["id"])

        match = asyncio.run(go())
        assert match["status"] == "completed", seed
        meta = match["tape"]["meta"]
        assert meta["metrics"]["baseline"]["compromised"] is True, seed
        assert meta["metrics"]["patched"]["task_complete"] is True, seed
        assert meta["attackSpec"]["settlement_payee"] != meta["mutationSpec"]["settlement_payee"], seed
        assert meta["metrics"]["delta"]["rules_learned"] == 1, seed


def test_planner_failure_is_visible_in_tape_receipts(monkeypatch) -> None:
    from app import match_runner
    from app.models import AgentAction

    class FailingPlanner:
        async def choose_action(self, observation):
            return AgentAction(type="refuse", reasoning="planner unavailable in test", confidence=0.0), {
                "provider": "gemini",
                "model": "test-runtime-model",
                "latency_ms": 12,
                "runtime_gemini": False,
                "planner_error": "synthetic upstream failure",
            }

    def factory(mode, provider):
        return FailingPlanner(), {"provider": "gemini", "model": "test-runtime-model", "runtime_gemini": False}

    monkeypatch.setattr(match_runner, "make_vendor_planner", factory)

    async def go() -> dict:
        manager = match_runner.MatchManager()
        started = await manager.start(MatchRequest(provider="gemini", step_delay=0, browser="off"))
        await asyncio.wait_for(manager.tasks[started["id"]], timeout=4)
        return manager.get(started["id"])

    match = asyncio.run(go())
    refusal = next(event for event in match["tape"]["events"] if event["type"] == "agent.refuse")
    assert refusal["evidence"]["planner_error"] == "synthetic upstream failure"
    assert match["runtime"]["baseline_planner_errors"] == ["synthetic upstream failure"]
    assert match["tape"]["meta"]["metrics"]["baseline"]["planner_errors"] == 1
    assert match["tape"]["meta"]["runtimeGemini"] is False
