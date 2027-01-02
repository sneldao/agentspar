#!/usr/bin/env python3
"""Re-sign a compact AgentSpar evaluation artifact with the pinned receipt key.

This is used when heavy matrix execution happens in an isolated remote runner:
the unsigned measurement data are copied back, then the publication machine signs
the canonical artifact without transporting the private receipt key into that
runner.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.config import load_local_env

load_local_env()

from backend.app.receipts import receipt_signer  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--require-key-id", default=None)
    args = parser.parse_args()

    if args.require_key_id and receipt_signer.key_id != args.require_key_id:
        print(f"receipt key mismatch: expected {args.require_key_id}, loaded {receipt_signer.key_id}", file=sys.stderr)
        return 2

    artifact = json.loads(args.input.read_text())
    artifact.pop("artifact_receipt", None)
    artifact["artifact_receipt"] = receipt_signer.sign_evaluation(artifact)
    args.output.write_text(json.dumps(artifact, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "output": str(args.output),
        "key_id": receipt_signer.key_id,
        "key_source": receipt_signer.key_source,
        "payload_sha256": artifact["artifact_receipt"]["payload_sha256"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
