#!/usr/bin/env python3
"""Verify an AgentSpar Ed25519 tape receipt."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.receipts import verify_evaluation_receipt, verify_tape_receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("tape", type=Path)
    parser.add_argument("--key-id", default=None)
    parser.add_argument("--public-key-b64", default=None)
    args = parser.parse_args()
    tape = json.loads(args.tape.read_text())
    verifier = verify_evaluation_receipt if "artifact_receipt" in tape else verify_tape_receipt
    result = verifier(tape, expected_key_id=args.key_id, expected_public_key_b64=args.public_key_b64)
    print(json.dumps(result, indent=2))
    return 0 if result.get("verified") else 1


if __name__ == "__main__":
    sys.exit(main())
