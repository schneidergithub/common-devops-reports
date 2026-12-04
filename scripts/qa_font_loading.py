#!/usr/bin/env python3
"""Opt-in networked proof of the live opening with cold, delayed and blocked fonts."""
import argparse
import asyncio
from datetime import datetime, timezone
import json
from pathlib import Path

from playwright.async_api import async_playwright

from measure_performance import OBSERVERS, SNAPSHOT
from qa_site import ROOT, local_server


async def measure(browser, url, width, mode, delay):
    context = await browser.new_context(
        viewport={"width": width, "height": 812 if width <= 375 else 1080},
        device_scale_factor=2 if width <= 375 else 1, service_workers="block",
    )
    try:
        await context.add_init_script(OBSERVERS)
        page = await context.new_page()
        if mode != "cold":
            async def font_request(route):
                if mode == "blocked":
                    await route.abort()
                else:
                    await asyncio.sleep(delay)
                    await route.continue_()
            await page.route("https://fonts.gstatic.com/**", font_request)

        await page.goto(url, wait_until="load")
        await page.evaluate("document.fonts.ready")
        await page.wait_for_timeout(200)
        sample = await page.evaluate(SNAPSHOT)
        layout = await page.evaluate("""() => ({
            display_face_loaded: [...document.fonts].some(face =>
                face.family.replace(/['"]/g, '') === 'Barlow Condensed' && face.status === 'loaded'),
            viewport: innerWidth, document_width: document.documentElement.scrollWidth,
            masthead_height: document.querySelector('.bar-inner').offsetHeight,
            contents_count: document.querySelectorAll('.issue-contents a').length
        })""")
        score = sample["cls_observed"]
        passed = (score is not None and score <= 0.10 and layout["contents_count"] > 0
                  and layout["viewport"] == layout["document_width"]
                  and layout["display_face_loaded"] == (mode != "blocked"))
        return {"width": width, "mode": mode, "opening_cls": score, **layout, "passed": passed}
    finally:
        await context.close()


async def run(url, args):
    samples = []
    async with async_playwright() as api:
        browser = await api.chromium.launch(executable_path=args.browser_executable)
        for mode in ("cold", "delayed", "blocked"):
            repeats = 1 if mode == "blocked" else args.repeats
            for _ in range(repeats):
                for width in args.width:
                    samples.append(await measure(browser, url, width, mode, args.delay_ms / 1000))
        version = browser.version
        await browser.close()
    return {"tested_at_utc": datetime.now(timezone.utc).isoformat(), "browser": version,
            "source": args.url or "local candidate", "font_delay_ms": args.delay_ms,
            "samples": samples, "passed": all(sample["passed"] for sample in samples)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser-executable")
    parser.add_argument("--url", help="Published issue URL. Defaults to the local November issue.")
    parser.add_argument("--width", action="append", type=int)
    parser.add_argument("--delay-ms", type=int, default=650)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.width = args.width or [375, 768, 900, 1920, 2560]
    if args.repeats < 1 or args.delay_ms < 1 or min(args.width) < 1:
        parser.error("Widths, repeats and delay must be positive")
    if args.url:
        report = asyncio.run(run(args.url, args))
    else:
        with local_server(ROOT) as base:
            report = asyncio.run(run(base + "/reports/2026-11/", args))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(f'{len(report["samples"])} observations; passed={report["passed"]}')
    raise SystemExit(0 if report["passed"] else 1)
