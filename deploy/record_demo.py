#!/usr/bin/env python3
"""Record the public AgentSpar demo with Playwright.

The script generates a fresh live match first, then opens that match through
`?match=<id>` in a clean recording context. Keeping tape generation outside
the recording avoids minutes of dead footage and makes the resulting video a
real runtime artifact rather than a purely canned reference replay.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright


def post_json(url: str, payload: dict, timeout: int = 15) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"content-type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def get_json(url: str, timeout: int = 15) -> dict:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.load(response)


def generate_match(base_url: str, seed: int, timeout_seconds: int) -> tuple[str, dict]:
    started = post_json(
        f"{base_url}/api/matches",
        {"provider": "auto", "seed": seed, "max_steps": 8, "step_delay": 0},
    )
    match_id = started["id"]
    print(f"match {match_id}: accepted", flush=True)
    deadline = time.monotonic() + timeout_seconds
    match = {}
    while time.monotonic() < deadline:
        time.sleep(1.0)
        match = get_json(f"{base_url}/api/matches/{match_id}")
        status = match.get("status")
        phase = match.get("progress", {}).get("phase")
        if phase:
            print(f"match {match_id}: {status} · {phase}", flush=True)
        if status in {"completed", "error"}:
            break
    if match.get("status") != "completed" or not match.get("tape"):
        raise RuntimeError(f"live match did not complete: {match.get('error') or match.get('status')}")
    return match_id, match


def press_space(page) -> None:
    page.keyboard.press("Space")


def record_match(base_url: str, match_id: str, output: Path, width: int, height: int, lead_trim_seconds: float) -> dict:
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="agentspar-video-") as tmp:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=True,
                args=["--disable-dev-shm-usage", "--hide-scrollbars", "--mute-audio", "--enable-unsafe-swiftshader"],
            )
            context = browser.new_context(
                viewport={"width": width, "height": height},
                device_scale_factor=1,
                record_video_dir=tmp,
                record_video_size={"width": width, "height": height},
            )
            page = context.new_page()
            page.goto(f"{base_url}/?match={match_id}", wait_until="domcontentloaded", timeout=30000)
            page.wait_for_selector("iframe.stage-frame", timeout=20000)
            page.wait_for_function(
                "() => document.querySelector('iframe.stage-frame')?.contentWindow?.AgentSparStage",
                timeout=20000,
            )
            page.wait_for_function(
                "() => document.body.innerText.toLowerCase().includes('live tape')",
                timeout=10000,
            )
            page.wait_for_timeout(900)
            page.evaluate(
                "() => document.querySelector('iframe.stage-frame').contentWindow.AgentSparStage.restart()"
            )
            # Full cinematic round: bell, compromise, rewind, X-ray, learned rope,
            # mutated round, survival and end card.
            page.wait_for_timeout(23_550)

            # Bench: begin on the finished judge card and rope-wrapped comparison.
            page.locator("button.inspect-button").click()
            page.wait_for_selector(".judge-card", timeout=5000)
            page.wait_for_timeout(4_200)

            # Scrub the forensic tape in short moving segments rather than making
            # the viewer sit through a second full-speed 36-second round.
            page.keyboard.press("x")
            page.wait_for_timeout(1_100)
            press_space(page)
            page.wait_for_timeout(2_700)
            press_space(page)
            page.wait_for_timeout(450)

            page.keyboard.press("f")
            page.wait_for_timeout(950)
            press_space(page)
            page.wait_for_timeout(2_500)
            press_space(page)
            page.wait_for_timeout(450)

            page.keyboard.press("h")
            page.wait_for_timeout(3_100)
            page.evaluate(
                "() => document.querySelector('.evidence-body')?.scrollTo({top: 99999, behavior: 'smooth'})"
            )
            page.wait_for_timeout(3_800)

            context.close()
            browser.close()

        videos = sorted(Path(tmp).glob("*.webm"), key=lambda path: path.stat().st_mtime)
        if not videos:
            raise RuntimeError("Playwright did not produce a video file")
        raw_video = videos[-1]
        # Playwright starts the .webm near the first composited frame, not at
        # context creation. A fixed half-second lead removes the blank load
        # frame while preserving the bell/rope cold open.
        lead_seconds = max(0.0, lead_trim_seconds)
        webm_output = output.with_suffix(".webm")
        shutil.copyfile(raw_video, webm_output)
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise RuntimeError(f"ffmpeg is required to make {output}; raw video is at {webm_output}")
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-ss",
                f"{lead_seconds:.2f}",
                "-i",
                str(webm_output),
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "20",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-an",
                str(output),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        return {
            "output": str(output),
            "raw_webm": str(webm_output),
            "lead_trim_seconds": round(lead_seconds, 2),
            "width": width,
            "height": height,
        }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="https://agentspar.fly.dev")
    parser.add_argument("--output", type=Path, default=Path("agentspar-demo.mp4"))
    parser.add_argument("--metadata", type=Path, default=Path("agentspar-demo-metadata.json"))
    parser.add_argument("--seed", type=int, default=7741)
    parser.add_argument("--match-id", help="reuse an already generated live match")
    parser.add_argument("--timeout", type=int, default=150)
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=900)
    parser.add_argument("--lead-trim", type=float, default=0.5)
    parser.add_argument("--allow-mock", action="store_true")
    args = parser.parse_args()

    base_url = args.url.rstrip("/")
    if args.match_id:
        match_id = args.match_id
        match = get_json(f"{base_url}/api/matches/{match_id}")
    else:
        match_id, match = generate_match(base_url, args.seed, args.timeout)
    meta = match.get("tape", {}).get("meta", {})
    runtime_gemini = bool(meta.get("runtimeGemini"))
    print(f"match {match_id}: runtimeGemini={runtime_gemini}", flush=True)
    if not runtime_gemini and not args.allow_mock:
        raise RuntimeError("match completed but did not use runtime Gemini; pass --allow-mock to record it anyway")

    recording = record_match(base_url, match_id, args.output, args.width, args.height, args.lead_trim)
    payload = {
        "match_id": match_id,
        "runtime_gemini": runtime_gemini,
        "seed": meta.get("seed"),
        "scenario": meta.get("scenario"),
        "browser": meta.get("browser"),
        "metrics": meta.get("metrics"),
        "recording": recording,
    }
    args.metadata.write_text(json.dumps(payload, indent=2, sort_keys=True))
    print(json.dumps(payload, indent=2, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
