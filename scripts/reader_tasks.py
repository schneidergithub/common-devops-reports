#!/usr/bin/env python3
"""Exercise focused newsletter reader journeys in an isolated local browser.

This records an AI-assisted internal reader exercise, not a human usability study.
Use --require-draft in the production rehearsal so a missing draft fails the run.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import time
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from qa_site import ROOT, load_page, local_server


ISSUE = "reports/2026-11/index.html"


def snapshot(page, output, name, locator=None):
    path = output / f"{name}.png"
    if locator is not None:
        locator.screenshot(path=str(path), animations="disabled")
    else:
        page.screenshot(path=str(path), animations="disabled")
    return path.name


def navigation(page, base, output):
    load_page(page, f"{base}/{ISSUE}")
    page.locator('nav[aria-label="Report navigation"] a[rel="prev"]').click()
    expect(page.locator("h1")).to_contain_text("Cybersecurity Must")
    october = urlsplit(page.url).path
    assert october.rstrip("/").endswith("/reports/2026-10"), october
    page.locator('nav[aria-label="Report navigation"] a[href="../../"]').click()
    expect(page.locator("h1")).to_have_text("Common DevOps Reports")
    archive = urlsplit(page.url).path
    expect(page.get_by_role("link", name="Read November 2026 report", exact=False)).to_be_visible()
    return {"route": [ISSUE, october, archive],
            "archive_heading": page.locator("h1").inner_text(),
            "screenshot": snapshot(page, output, "reader-archive")}


def statistic_and_method(page, base, output):
    load_page(page, f"{base}/{ISSUE}")
    card = page.locator("#terminal-bench-science .metrics > div").filter(
        has=page.locator("strong", has_text="$569.47 USD"))
    expect(card).to_have_count(1)
    expect(card.locator("dt")).to_have_text("Sum of reported trial costs")
    expect(card.locator(".metric-note")).to_contain_text("124 entries")
    source = card.locator("a.metric-source")
    label = source.inner_text()
    href = source.get_attribute("href")
    assert href == "#research-method", href
    source.click()
    method = page.locator("#research-method")
    expect(method).to_be_in_viewport()
    if not method.evaluate("element => element.open"):
        method.locator("summary").click()
    expect(method).to_contain_text("136 reported trial entries")
    expect(method).to_contain_text("124 entries with numeric costs")
    evidence_path = method.locator("a[download]").evaluate("anchor => new URL(anchor.href).pathname")
    assert evidence_path == "/reports/2026-11/pr1513-evidence-2026-12-03.json", evidence_path
    return {"value": "$569.47 USD", "meaning": card.locator("dt").inner_text(),
            "scope": card.locator(".metric-note").inner_text(),
            "source_label": label, "source_href": href,
            "method_opened": method.evaluate("element => element.open"),
            "evidence_download": method.locator("a[download]").get_attribute("href"),
            "screenshot": snapshot(page, output, "reader-cost-method", method)}


def scan_stories(page, base, output):
    load_page(page, f"{base}/{ISSUE}")
    stories = page.locator("section.story")
    takeaways = page.locator(".issue-takeaways li")
    expect(stories).to_have_count(3)
    expect(takeaways).to_have_count(3)
    records = []
    for index in range(stories.count()):
        story = stories.nth(index)
        figure = story.locator(".process-figure")
        expect(story.locator("h2")).to_be_visible()
        expect(figure).to_be_visible()
        expect(figure.locator("figcaption")).not_to_be_empty()
        expect(figure.locator("figcaption a")).to_have_count(1)
        assert figure.locator(".process-steps li").count() >= 3
        bounds = figure.evaluate("""element => {
            const r = element.getBoundingClientRect();
            return {left:r.left, right:r.right, width:r.width, viewport:innerWidth};
        }""")
        assert bounds["left"] >= -1 and bounds["right"] <= bounds["viewport"] + 1, bounds
        records.append({"story_id": story.get_attribute("id"),
                        "headline": story.locator("h2").inner_text(),
                        "figure_title": figure.locator(".figure-title").inner_text(),
                        "steps": figure.locator(".process-steps li").all_inner_texts(),
                        "caption": figure.locator("figcaption").inner_text(),
                        "source": figure.locator("figcaption a").get_attribute("href"),
                        "takeaway": takeaways.nth(index).inner_text(),
                        "figure_bounds": bounds,
                        "screenshot": snapshot(page, output, f"reader-figure-{index + 1}", figure)})
    width = page.evaluate("({viewport:innerWidth, document:document.documentElement.scrollWidth})")
    assert width["document"] <= width["viewport"] + 1, width
    return {"viewport": 375, "page_width": width, "stories": records,
            "takeaways_screenshot": snapshot(page, output, "reader-takeaways", page.locator(".issue-takeaways")),
            "review_scope": "Checks that the scan sequence is visible and linked; editorial interpretation is reviewed by the team."}


def keyboard_skip(page, base, output):
    load_page(page, f"{base}/{ISSUE}")
    page.keyboard.press("Tab")
    focused = page.locator(":focus")
    expect(focused).to_have_attribute("href", "#cover-title")
    expect(focused).to_be_in_viewport()
    before = snapshot(page, output, "reader-skip-focused")
    page.keyboard.press("Enter")
    expect(page.locator("#cover-title")).to_be_focused()
    expect(page.locator("#cover-title")).to_be_in_viewport()
    assert urlsplit(page.url).fragment == "cover-title", page.url
    return {"input": ["Tab", "Enter"], "destination": "#cover-title",
            "active_element": page.evaluate("document.activeElement.id"),
            "screenshots": [before, snapshot(page, output, "reader-skip-destination")]}


def reader_print(page, base, output):
    load_page(page, f"{base}/{ISSUE}")
    method = page.locator("#research-method")
    assert not method.evaluate("element => element.open"), "Method must start closed for this check"
    page.emulate_media(media="print")
    state = method.evaluate("""element => {
        const p = element.querySelector('p'), r = p.getBoundingClientRect();
        return {open:element.open,
            content_visibility:getComputedStyle(element, '::details-content').contentVisibility,
            paragraph_width:r.width, paragraph_height:r.height,
            paragraph_text:p.innerText};
    }""")
    assert state["content_visibility"] == "visible", state
    assert state["paragraph_width"] > 0 and state["paragraph_height"] > 0, state
    assert state["paragraph_text"].strip(), state
    state["screenshot"] = snapshot(page, output, "reader-print-method", method)
    page.emulate_media(media="screen")
    return state


def draft_journey(page, base, output, relative):
    load_page(page, f"{base}/{relative}")
    expect(page.locator(".draft-banner")).to_contain_text("Production rehearsal")
    robots = page.locator('meta[name="robots"]').get_attribute("content") or ""
    assert "noindex" in robots and "nofollow" in robots, robots
    expect(page.locator(".issue-intro")).to_contain_text("fictional")
    expect(page.locator("section.story")).to_have_count(2)
    expect(page.locator("section.category-lab")).to_have_count(1)
    expect(page.locator(".issue-briefs li")).to_have_count(3)
    expect(page.locator(".process-figure")).to_have_count(1)
    expect(page.locator(".metrics > div")).to_have_count(2)
    expect(page.locator("#sample-method")).to_have_count(1)
    assert page.locator("img").count() >= 3
    missing = page.locator("img").evaluate_all("images => images.filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
    assert not missing, missing
    width = page.evaluate("({viewport:innerWidth, document:document.documentElement.scrollWidth})")
    assert width["document"] <= width["viewport"] + 1, width
    result = {"path": relative, "headline": page.locator("h1").inner_text(),
              "robots": robots, "stories": 2, "lab_sections": 1, "briefs": 3,
              "metrics": 2, "missing_images": missing, "page_width": width,
              "screenshot": snapshot(page, output, "reader-draft-top")}
    page.locator('nav[aria-label="Report navigation"] a[rel="prev"]').click()
    expect(page.locator("h1")).to_contain_text("A fake security update")
    result["previous_issue_destination"] = urlsplit(page.url).path
    assert result["previous_issue_destination"].rstrip("/").endswith("/reports/2026-11")
    page.locator('nav[aria-label="Report navigation"]').get_by_role("link", name="Newsletter archive", exact=True).click()
    expect(page.locator("h1")).to_have_text("Common DevOps Reports")
    links = page.locator("a[href]").evaluate_all("anchors => anchors.map(a => a.href)")
    result["archive_links_to_rehearsal"] = [url for url in links if urlsplit(url).path == "/" + relative]
    assert not result["archive_links_to_rehearsal"]
    return result


def run(output, draft_page, require_draft=False, browser_executable=None):
    output.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    report = {"scope": "AI-assisted internal reader exercise; not a human usability study",
              "generated_at_utc": datetime.now(timezone.utc).isoformat(), "tasks": []}
    draft = (ROOT / draft_page).resolve()
    if not draft.is_relative_to(ROOT) or draft.is_relative_to(ROOT / "reports"):
        raise ValueError("The rehearsal page must be inside the repository and outside reports/")
    tasks = [("issue_to_archive", navigation), ("statistic_to_method", statistic_and_method),
             ("scan_stories_at_375", scan_stories), ("keyboard_skip_activation", keyboard_skip),
             ("reader_initiated_print", reader_print)]
    if draft.is_file():
        relative = draft.relative_to(ROOT).as_posix()
        tasks.append(("draft_reader_journey", lambda page, base, dest: draft_journey(page, base, dest, relative)))
    else:
        report["tasks"].append({"task": "draft_reader_journey", "status": "not_run",
                                "passed": False if require_draft else None,
                                "reason": f"Build the rehearsal page first: {draft_page}"})
    with local_server(ROOT) as base, sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, executable_path=browser_executable)
        report["browser_version"] = browser.version
        for name, task in tasks:
            context = browser.new_context(viewport={"width": 375, "height": 900}, reduced_motion="reduce")
            page = context.new_page()
            page.set_default_timeout(10000)
            step_started = time.monotonic()
            record = {"task": name}
            try:
                record.update(task(page, base, output))
                record.update(status="completed", passed=True)
            except Exception as exc:
                record.update(status="failed", passed=False, error=str(exc)[:1500])
                try:
                    record["failure_screenshot"] = snapshot(page, output, f"{name}-failure")
                except Exception:
                    pass
            finally:
                record["elapsed_seconds"] = round(time.monotonic() - step_started, 3)
                report["tasks"].append(record)
                context.close()
        browser.close()
    report["passed"] = all(task["passed"] is not False for task in report["tasks"])
    report["elapsed_seconds"] = round(time.monotonic() - started, 3)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "tmp/qa/reader-tasks")
    parser.add_argument("--browser-executable", help="Installed Chrome/Chromium executable")
    parser.add_argument("--draft-page", default="tmp/rehearsal/2026-12/index.html")
    parser.add_argument("--require-draft", action="store_true", help="Fail unless the generated rehearsal is present")
    args = parser.parse_args()
    try:
        report = run(args.output_dir.resolve(), args.draft_page, args.require_draft, args.browser_executable)
    except Exception as exc:
        report = {"passed": False, "runner_error": str(exc),
                  "scope": "No successful reader exercise is implied by a runner failure."}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "reader-results.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
