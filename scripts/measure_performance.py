#!/usr/bin/env python3
"""Measure repeatable localhost loading and first-party body bytes.

Each sample uses a fresh browser/context with HTTP cache disabled. Third-party
requests are blocked; these are unthrottled local lab observations, not field
Core Web Vitals or predictions of a reader's connection. Initial profiles never
scroll or force lazy images. Separate full-issue profiles eagerly load images.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import statistics
from urllib.parse import quote, urlsplit

from playwright.sync_api import sync_playwright
from qa_site import local_server


ROOT = Path(__file__).resolve().parents[1]
VIEWPORTS = {"desktop": {"width": 1280, "height": 900},
             "mobile": {"width": 375, "height": 812}}
OBSERVERS = r"""(() => {
  const supported = PerformanceObserver.supportedEntryTypes || [];
  const results = window.__newsletterPerformance = {
    supported, lcp: [], shifts: [], errors: []
  };
  for (const type of ['largest-contentful-paint', 'layout-shift']) {
    if (!supported.includes(type)) continue;
    try {
      new PerformanceObserver(list => {
        for (const entry of list.getEntries()) {
          if (type === 'largest-contentful-paint') results.lcp.push({
            time: entry.startTime, size: entry.size,
            element: entry.element ? entry.element.tagName.toLowerCase() : null,
            url: entry.url || null
          });
          else if (!entry.hadRecentInput) results.shifts.push({
            time: entry.startTime, value: entry.value
          });
        }
      }).observe({type, buffered: true});
    } catch (error) { results.errors.push({type, error: String(error)}); }
  }
})();"""

SNAPSHOT = r"""() => {
  const nav = performance.getEntriesByType('navigation')[0];
  const result = window.__newsletterPerformance;
  const fcp = performance.getEntriesByName('first-contentful-paint')[0];
  let cls = 0, windowValue = 0, windowStart = 0, previous = 0;
  for (const shift of result.shifts) {
    if (shift.time - previous > 1000 || shift.time - windowStart > 5000) {
      windowValue = 0; windowStart = shift.time;
    }
    windowValue += shift.value; previous = shift.time;
    cls = Math.max(cls, windowValue);
  }
  const available = type => result.supported.includes(type)
    && !result.errors.some(error => error.type === type);
  return {
    observed_at_ms: performance.now(),
    dom_interactive_ms: nav.domInteractive,
    dom_content_loaded_ms: nav.domContentLoadedEventEnd,
    load_event_ms: nav.loadEventEnd,
    first_contentful_paint_ms: fcp ? fcp.startTime : null,
    lcp_observed_ms: available('largest-contentful-paint') && result.lcp.length
      ? result.lcp[result.lcp.length - 1].time : null,
    lcp_candidate: result.lcp.length ? result.lcp[result.lcp.length - 1] : null,
    cls_observed: available('layout-shift') ? cls : null,
    supported_observers: result.supported,
    observer_errors: result.errors,
    images: Array.from(document.images).map(image => ({
      src: new URL(image.currentSrc || image.src).pathname,
      loaded: image.complete && image.naturalWidth > 0,
      loading: image.loading,
      width: image.naturalWidth, height: image.naturalHeight,
      viewport_visible: image.getBoundingClientRect().top < innerHeight
        && image.getBoundingClientRect().bottom > 0
    })),
    fonts: {body: getComputedStyle(document.body).fontFamily,
            headline: getComputedStyle(document.querySelector('h1')).fontFamily,
            status: document.fonts.status}
  };
}"""


def one_sample(playwright, root, origin, page_path, viewport, browser_executable,
               settle_ms, full_issue=False):
    browser = playwright.chromium.launch(headless=True, executable_path=browser_executable)
    context = browser.new_context(viewport=viewport, device_scale_factor=1,
                                  reduced_motion="reduce", service_workers="block")
    local_requests, blocked, responses, failures = [], [], [], []

    def route(request_route):
        url = request_route.request.url
        if url.startswith(origin + "/") or url.startswith("data:"):
            request_route.continue_()
        else:
            blocked.append(url)
            request_route.abort()

    context.route("**/*", route)
    page = context.new_page()
    page.on("request", lambda request: local_requests.append(request.url)
            if request.url.startswith(origin + "/") else None)
    page.on("response", lambda response: responses.append(response)
            if response.url.startswith(origin + "/") else None)
    page.on("requestfailed", lambda request: failures.append({
        "path": urlsplit(request.url).path, "error": request.failure})
        if request.url.startswith(origin + "/") else None)
    cdp = context.new_cdp_session(page)
    cdp.send("Network.enable")
    cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
    page.add_init_script(OBSERVERS)
    try:
        response = page.goto(f"{origin}/{quote(page_path)}", wait_until="load", timeout=30000)
        if not response or response.status != 200:
            raise ValueError(f"Cannot load {page_path}")
        if full_issue:
            page.evaluate("document.querySelectorAll('img').forEach(image => image.loading = 'eager')")
            page.wait_for_function("Array.from(document.images).every(image => image.complete && image.naturalWidth > 0)", timeout=15000)
        page.wait_for_timeout(settle_ms)
        snapshot = page.evaluate(SNAPSHOT)
        resources = []
        for response in list(responses):
            body = response.body()
            sizes = response.request.sizes()
            relative = urlsplit(response.url).path.lstrip("/")
            asset = (root / relative).resolve()
            resources.append({
                "path": "/" + relative, "status": response.status,
                "type": response.request.resource_type,
                "response_body_bytes": len(body),
                "response_headers_bytes": sizes["responseHeadersSize"],
                "sha256": hashlib.sha256(asset.read_bytes()).hexdigest()
                    if asset.is_file() and asset.is_relative_to(root) else None,
            })
        if failures or any(resource["status"] >= 400 for resource in resources):
            raise ValueError(f"First-party load failed: {failures or resources}")
        if not all(image["loaded"] for image in snapshot["images"] if image["viewport_visible"]):
            raise ValueError("Visible initial artwork failed to load")
        if snapshot["lcp_candidate"] and snapshot["lcp_candidate"]["url"]:
            snapshot["lcp_candidate"]["url"] = urlsplit(snapshot["lcp_candidate"]["url"]).path
        return {
            "browser_version": browser.version,
            "profile": "full_issue_images" if full_issue else "initial_no_scroll",
            "viewport": viewport,
            "timings": snapshot if not full_issue else None,
            "images": snapshot["images"],
            "first_party_request_count": len(local_requests),
            "first_party_response_count": len(resources),
            "downloaded_response_body_bytes": sum(item["response_body_bytes"] for item in resources),
            "response_header_bytes": sum(item["response_headers_bytes"] for item in resources),
            "resources": resources,
            "blocked_external_requests": sorted(set(blocked)),
            "first_party_failures": failures,
        }
    finally:
        context.close()
        browser.close()


def summary(samples):
    metrics = ["dom_interactive_ms", "dom_content_loaded_ms", "load_event_ms",
               "first_contentful_paint_ms", "lcp_observed_ms", "cls_observed"]
    result = {}
    for key in metrics:
        values = [sample["timings"][key] for sample in samples
                  if sample["timings"][key] is not None]
        result[key] = {"median": round(statistics.median(values), 3),
                       "min": round(min(values), 3), "max": round(max(values), 3),
                       "valid_samples": len(values)} if values else None
    for key in ("downloaded_response_body_bytes", "first_party_request_count"):
        values = [sample[key] for sample in samples]
        result[key] = {"median": statistics.median(values), "min": min(values), "max": max(values)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository snapshot to serve")
    parser.add_argument("--page", default="reports/2026-11/index.html")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--browser-executable", required=True)
    parser.add_argument("--samples", type=int, default=3)
    parser.add_argument("--settle-ms", type=int, default=1000)
    parser.add_argument("--revision", help="Descriptive source revision; record hashes verify actual files")
    args = parser.parse_args()
    root = args.root.resolve()
    page_file = (root / args.page).resolve()
    if not page_file.is_relative_to(root) or not page_file.is_file():
        parser.error("--page must identify an existing HTML file within --root")
    if args.samples < 1 or args.settle_ms < 500:
        parser.error("Use at least one sample and a settle period of at least 500 ms")
    report = {
        "schema_version": 1, "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "revision_label": args.revision, "page": args.page,
        "page_sha256": hashlib.sha256(page_file.read_bytes()).hexdigest(),
        "method": {
            "samples_per_viewport": args.samples,
            "cold": "Fresh browser and context per sample; HTTP cache disabled; service workers blocked",
            "network": "Unthrottled localhost HTTP; first-party requests only; all external requests blocked",
            "initial": "No scrolling or forced image loading; browser lazy-load proximity may fetch below-fold images",
            "full_issue": "Separate fresh browser; image loading set eager; all document images must load",
            "observation": f"Metrics sampled {args.settle_ms} ms after load; LCP/CLS cover this fixed initial window only",
            "bytes": "Uncompressed localhost response body bytes (HTML/CSS/images/fonts); response headers reported separately",
            "limitations": "Local lab timings, not real-user or network performance. No throttling, field percentiles, full-session CLS, or engagement measurements. Blocked fonts and embeds omit third-party payload and may change layout. Mobile is a viewport, not mobile hardware.",
        }, "viewports": {},
    }
    with local_server(root) as origin, sync_playwright() as playwright:
        for name, viewport in VIEWPORTS.items():
            samples = [one_sample(playwright, root, origin, args.page, viewport,
                                  args.browser_executable, args.settle_ms)
                       for _ in range(args.samples)]
            full = one_sample(playwright, root, origin, args.page, viewport,
                              args.browser_executable, args.settle_ms, full_issue=True)
            report["viewports"][name] = {"initial_samples": samples,
                                         "initial_summary": summary(samples),
                                         "full_issue_byte_profile": full}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "viewports": {
        name: {"initial": value["initial_summary"],
               "full_issue_body_bytes": value["full_issue_byte_profile"]["downloaded_response_body_bytes"]}
        for name, value in report["viewports"].items()}}, indent=2))


if __name__ == "__main__":
    main()
