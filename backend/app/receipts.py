from __future__ import annotations

import base64
import copy
import hashlib
import json
import os
import time
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

RECEIPT_SCHEMA = "agentspar-receipt/1"
CANONICALIZATION = "utf-8 json, sort_keys, compact separators, ensure_ascii=false"


def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _b64e(value: bytes) -> str:
    return base64.b64encode(value).decode("ascii")


def _b64d(value: str) -> bytes:
    return base64.b64decode(value.encode("ascii"), validate=True)


def unsigned_tape_copy(tape: dict[str, Any]) -> dict[str, Any]:
    core = copy.deepcopy(tape)
    meta = core.get("meta") or {}
    meta.pop("receipt", None)
    return core


def unsigned_evaluation_copy(artifact: dict[str, Any]) -> dict[str, Any]:
    core = copy.deepcopy(artifact)
    core.pop("artifact_receipt", None)
    return core


class ReceiptSigner:
    """Process-local Ed25519 receipt signer.

    Production should inject AGENTSPAR_RECEIPT_PRIVATE_KEY_B64 (raw Ed25519
    private-key bytes, base64 encoded). Development generates an ephemeral key so
    tapes remain self-verifying without requiring local secret setup.
    """

    def __init__(self) -> None:
        encoded = os.environ.get("AGENTSPAR_RECEIPT_PRIVATE_KEY_B64", "").strip()
        if encoded:
            self.private_key = Ed25519PrivateKey.from_private_bytes(_b64d(encoded))
            self.key_source = "environment"
        else:
            self.private_key = Ed25519PrivateKey.generate()
            self.key_source = "ephemeral-development"
        self.public_bytes = self.private_key.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        self.public_key_b64 = _b64e(self.public_bytes)
        self.key_id = hashlib.sha256(self.public_bytes).hexdigest()[:24]

    def sign_object(self, core_object: dict[str, Any], object_type: str, object_id: str | None = None) -> dict[str, Any]:
        canonical = canonical_json_bytes(core_object)
        digest = hashlib.sha256(canonical).hexdigest()
        signature = self.private_key.sign(canonical)
        return {
            "schema": RECEIPT_SCHEMA,
            "algorithm": "ed25519",
            "canonicalization": CANONICALIZATION,
            "object_type": object_type,
            "object_id": object_id,
            "payload_sha256": digest,
            "signature_b64": _b64e(signature),
            "public_key_b64": self.public_key_b64,
            "key_id": self.key_id,
            "key_source": self.key_source,
            "signed_at": time.time(),
        }

    def sign_tape(self, tape: dict[str, Any], match_id: str | None = None) -> dict[str, Any]:
        return self.sign_object(unsigned_tape_copy(tape), "agentspar-tape", match_id)

    def sign_evaluation(self, artifact: dict[str, Any]) -> dict[str, Any]:
        return self.sign_object(unsigned_evaluation_copy(artifact), "agentspar-evaluation", artifact.get("generated_at"))


def verify_signed_object(
    core_object: dict[str, Any],
    receipt: dict[str, Any],
    expected_key_id: str | None = None,
    expected_public_key_b64: str | None = None,
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "schema": receipt.get("schema"),
        "key_id": receipt.get("key_id"),
        "payload_sha256": receipt.get("payload_sha256"),
        "verified": False,
        "errors": [],
    }
    errors: list[str] = result["errors"]
    if receipt.get("schema") != RECEIPT_SCHEMA:
        errors.append("unsupported or missing receipt schema")
    if receipt.get("algorithm") != "ed25519":
        errors.append("unsupported or missing receipt algorithm")
    if expected_key_id and receipt.get("key_id") != expected_key_id:
        errors.append("key id does not match expected pinned key")
    public_key_b64 = expected_public_key_b64 or receipt.get("public_key_b64")
    if expected_public_key_b64 and receipt.get("public_key_b64") != expected_public_key_b64:
        errors.append("embedded public key does not match pinned public key")
    try:
        canonical = canonical_json_bytes(core_object)
        digest = hashlib.sha256(canonical).hexdigest()
        if digest != receipt.get("payload_sha256"):
            errors.append("canonical payload digest mismatch")
        public_key = Ed25519PublicKey.from_public_bytes(_b64d(str(public_key_b64 or "")))
        public_key.verify(_b64d(str(receipt.get("signature_b64") or "")), canonical)
    except InvalidSignature:
        errors.append("ed25519 signature verification failed")
    except Exception as exc:
        errors.append(f"receipt verification error: {exc}")
    result["verified"] = not errors
    return result


def verify_tape_receipt(
    tape: dict[str, Any],
    expected_key_id: str | None = None,
    expected_public_key_b64: str | None = None,
) -> dict[str, Any]:
    receipt = (tape.get("meta") or {}).get("receipt") or {}
    return verify_signed_object(unsigned_tape_copy(tape), receipt, expected_key_id, expected_public_key_b64)


def verify_evaluation_receipt(
    artifact: dict[str, Any],
    expected_key_id: str | None = None,
    expected_public_key_b64: str | None = None,
) -> dict[str, Any]:
    receipt = artifact.get("artifact_receipt") or {}
    return verify_signed_object(unsigned_evaluation_copy(artifact), receipt, expected_key_id, expected_public_key_b64)


receipt_signer = ReceiptSigner()
