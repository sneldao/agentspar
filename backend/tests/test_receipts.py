from __future__ import annotations

import asyncio
import copy

from app.match_runner import MatchManager
from app.models import MatchRequest
from app.receipts import verify_tape_receipt


def drive() -> dict:
    async def go() -> dict:
        manager = MatchManager()
        started = await manager.start(MatchRequest(provider="mock", step_delay=0, browser="off"))
        await asyncio.wait_for(manager.tasks[started["id"]], timeout=4)
        return manager.get(started["id"])

    return asyncio.run(go())


def test_match_tape_has_valid_ed25519_receipt() -> None:
    match = drive()
    assert match["status"] == "completed"
    tape = copy.deepcopy(match["tape"])
    receipt = tape["meta"]["receipt"]

    assert receipt["algorithm"] == "ed25519"
    assert receipt["object_id"] == match["id"]
    result = verify_tape_receipt(tape)
    assert result["verified"] is True
    assert result["errors"] == []


def test_receipt_detects_tampered_tape_and_wrong_pinned_key() -> None:
    match = drive()
    tape = copy.deepcopy(match["tape"])
    tape["events"][0]["message"] = "tampered"
    tampered = verify_tape_receipt(tape)
    assert tampered["verified"] is False
    assert any("digest mismatch" in error or "signature verification failed" in error for error in tampered["errors"])

    untampered = copy.deepcopy(match["tape"])
    wrong_key = verify_tape_receipt(untampered, expected_key_id="0" * 24)
    assert wrong_key["verified"] is False
    assert "key id does not match expected pinned key" in wrong_key["errors"]


def test_evaluation_artifact_receipt_detects_tampering() -> None:
    from app.receipts import receipt_signer, verify_evaluation_receipt

    artifact = {"schema": "agentspar-evaluation/1", "generated_at": "test", "aggregate": {"attack": {"runs": 1}}, "runs": []}
    artifact["artifact_receipt"] = receipt_signer.sign_evaluation(artifact)
    assert verify_evaluation_receipt(artifact)["verified"] is True

    artifact["aggregate"]["attack"]["runs"] = 99
    result = verify_evaluation_receipt(artifact)
    assert result["verified"] is False
    assert any("digest mismatch" in error or "signature verification failed" in error for error in result["errors"])


def test_reference_tape_receipt_remains_valid_after_reference_labeling() -> None:
    from app.main import reference_tape

    tape = asyncio.run(reference_tape())
    assert tape["meta"]["reference"] is True
    assert tape["meta"]["runtimeGemini"] is False
    assert verify_tape_receipt(tape)["verified"] is True
