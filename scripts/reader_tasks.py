#!/usr/bin/env python3
"""Exercise focused newsletter reader journeys in an isolated local browser.

This records an AI-assisted internal reader exercise, not a human usability study.
Use --require-draft in the production rehearsal so a missing draft fails the run.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import re
from pathlib import Path
import time
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from build_archive import listings
from qa_site import ROOT, load_page, local_server, set_review_media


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
    nav = page.locator('nav[aria-label="Report navigation"]')
    expect(nav.get_by_role("link", name="Browse issues", exact=True)).to_have_count(1)
    expect(nav.get_by_role("link", name="PDF edition", exact=True)).to_have_attribute("download", "")
    expect(nav.get_by_role("link", name="Previous issue: October 2026", exact=True)).to_have_attribute("rel", "prev")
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


def archive_discovery(page, base, output, root=ROOT):
    """Follow each published issue's actions from both archive locations."""
    expected = listings(root)
    dates = [entry["issue"] for entry in expected]
    records = []
    for archive_path in ("index.html", "reports/index.html"):
        url = f"{base}/{archive_path}"
        load_page(page, url)
        entries = page.locator(".archive-issue-entry")
        assert entries.locator("time").evaluate_all("els => els.map(e => e.dateTime)") == dates
        expect(entries.locator("strong", has_text="Latest issue")).to_have_count(1)
        expect(entries.first).to_contain_text("Latest issue")
        expect(page.locator("form, input[type='email'], dialog")).to_have_count(0)
        expect(page.get_by_role("link", name="Common DevOps on YouTube")).to_have_attribute("href", "https://www.youtube.com/@commondevops")
        assert not page.locator('a[href*="/tmp/"], a[href*="/_build/"]').count()
        reviewed = []
        for index, source in enumerate(expected):
            row = entries.nth(index)
            month = source["issue"]
            public = f"{base}/reports/{month}/"
            expect(row.locator("h2")).to_have_text(source["title"])
            read = row.locator(".archive-read")
            assert read.evaluate("el => el.href") == public
            read.click()
            assert page.url == public
            expect(page.locator("h1")).to_be_visible()
            load_page(page, url)
            topics = row.locator(".archive-topics a")
            targets = source.get("topics", [])
            expect(topics).to_have_count(len(targets))
            for i, (anchor, label, _) in enumerate(targets):
                link = topics.nth(i)
                expect(link).to_have_text(label)
                assert link.evaluate("el => el.href") == public + "#" + anchor
                link.click()
                expect(page.locator("#" + anchor)).to_be_in_viewport()
                load_page(page, url)
            pdf = row.locator("a[download]")
            expected_pdf = source.get("pdf")
            expect(pdf).to_have_count(1 if expected_pdf else 0)
            digest = None
            if expected_pdf:
                assert pdf.evaluate("el => el.href") == public + expected_pdf
                with page.expect_download() as download:
                    pdf.click()
                contents = Path(download.value.path()).read_bytes()
                assert contents == (root / "reports" / month / expected_pdf).read_bytes()
                assert contents.startswith(b"%PDF-")
                digest = hashlib.sha256(contents).hexdigest()
            reviewed.append({"issue": month, "topics": len(targets), "pdf_sha256": digest})
        screenshot = snapshot(page, output, "reader-archive-" + archive_path.replace("/", "-").replace(".html", ""))
        records.append({"archive": archive_path, "dates": dates, "reviewed": reviewed, "screenshot": screenshot})
    return {"archives": records}


def statistic_and_method(page, base, output):
    load_page(page, f"{base}/{ISSUE}")
    story = page.locator("#terminal-bench-science")
    statement = story.locator(".story-followup p").filter(
        has_text="The 124 trial entries with reported costs totaled")
    expect(statement).to_have_count(1)
    expect(statement).to_contain_text("$569.47")
    links = story.locator(".story-links a")
    expect(links).to_have_count(2)
    support = links.filter(has_text="Research data and method")
    expect(support).to_have_count(1)
    href = support.get_attribute("href")
    assert href == "https://github.com/schneidergithub/common-devops-reports/blob/main/docs/editorial/2026-11-source-register.md#research-metrics-and-correction", href
    evidence = json.loads((ROOT / "reports/2026-11/pr1513-evidence-2026-12-03.json").read_text())
    assert evidence, "The repository evidence snapshot must remain available"
    return {"value": "$569.47 USD", "scope": statement.inner_text(),
            "source_links": [{"label": links.nth(i).inner_text(), "href": links.nth(i).get_attribute("href")} for i in range(2)],
            "supporting_detail_location": "Repository source register and dated evidence snapshot",
            "external_navigation": "Destination checked; remote pages are outside the isolated browser run",
            "screenshot": snapshot(page, output, "reader-research-links", story.locator(".story-links"))}


def scan_stories(page, base, output):
    load_page(page, f"{base}/{ISSUE}")
    stories = page.locator("section.story")
    expect(stories).to_have_count(3)
    expect(page.locator(".issue-takeaways, .reporting-notes, .research-method, .footer")).to_have_count(0)
    records = []
    for index in range(stories.count()):
        story = stories.nth(index)
        figure = story.locator(".process-figure")
        expect(story.locator("h2")).to_be_visible()
        expect(story.locator(".story-links a")).to_have_count(2)
        if story.get_attribute("id") == "terminal-bench-science":
            expect(figure).to_have_count(0)
            method = story.locator(".story-copy p").filter(has_text="calculate the effect sizes")
            expect(method).to_be_visible()
            records.append({"story_id": "terminal-bench-science", "method": method.inner_text()})
            continue
        expect(figure).to_be_visible()
        expect(figure.locator("figcaption")).not_to_be_empty()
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
                        "sources": story.locator(".story-links a").evaluate_all("links => links.map(a => ({label:a.textContent,href:a.href}))"),
                        "relationships": figure.locator(".workflow-edge-label, .workflow-relationships li").all_text_contents(),
                        "figure_bounds": bounds,
                        "screenshot": snapshot(page, output, f"reader-figure-{index + 1}", figure)})
    width = page.evaluate("({viewport:innerWidth, document:document.documentElement.scrollWidth})")
    assert width["document"] <= width["viewport"] + 1, width
    return {"viewport": 375, "page_width": width, "stories": records,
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
    set_review_media(page, "print")
    expect(page.locator(".issue-takeaways, .reporting-notes, .research-method, .footer")).to_have_count(0)
    expect(page.locator(".story-links a")).to_have_count(6)
    expect(page.locator(".story-art, .story-layout.has-art")).to_have_count(0)
    expect(page.locator(".ending-panel img")).to_have_count(3)
    expect(page.locator("#model-releases .release-entry")).to_have_count(5)
    images = page.locator(".ending-panel img").evaluate_all("images => images.map(i => ({src:i.getAttribute('src'),loaded:i.complete && i.naturalWidth>0}))")
    assert all(image["loaded"] for image in images), images
    result = {"public_notes_absent": True, "feature_source_links": 6,
              "closing_illustrations": images,
              "screenshot": snapshot(page, output, "reader-print-features", page.locator("#story-2 .story-layout"))}
    set_review_media(page, "screen")
    return result


def video_activation(page, base, output):
    """Count attempted player loads, with a local stand-in for third-party playback."""
    requests = []
    def player_request(route):
        requests.append(route.request.url)
        route.fulfill(content_type="text/html", body="<title>Player request received</title>")

    page.route("https://www.youtube.com/embed/**", player_request)
    evidence = []
    for width, activation in [(375, "pointer"), (1920, "keyboard")]:
        page.set_viewport_size({"width": width, "height": 900})
        load_page(page, f"{base}/{ISSUE}")
        button = page.get_by_role("button", name=re.compile("^Play discussion: .+"))
        button.scroll_into_view_if_needed()
        expect(page.locator(".story-film iframe")).to_have_count(0)
        assert not requests
        before = button.bounding_box()
        with page.expect_request("https://www.youtube.com/embed/**"):
            if activation == "keyboard":
                button.focus()
                page.keyboard.press("Enter")
            else:
                button.click()
        frame = page.locator(".story-film iframe")
        expect(frame).to_be_focused()
        expect(frame).to_have_attribute("src", "https://www.youtube.com/embed/Qt2BdoXe4QI?autoplay=1")
        after = frame.bounding_box()
        assert all(abs(before[k] - after[k]) < 1 for k in ("width", "height"))
        evidence.append({"width": width, "activation": activation, "player_requests_before": 0,
                         "player_url": requests.pop(), "frame": after})
    return {"activation": evidence, "scope": "Initiation and layout. External media playback is checked separately."}


def digest_landing(page, base, output):
    """Check shared and contents-link arrivals, including a tall desktop window."""
    url = f"{base}/{ISSUE}"
    results = []
    for width, height in [(375, 812), (1920, 1080), (2560, 1440)]:
        page.set_viewport_size({"width": width, "height": height})
        load_page(page, url)
        ordinary_height = page.evaluate("document.documentElement.scrollHeight")
        for arrival in ("shared", "contents"):
            if arrival == "shared":
                page.goto(url + "#model-releases", wait_until="load")
            else:
                page.locator('.issue-contents a[href="#model-releases"]').click()
            heading = page.locator("#model-releases h2")
            expect(heading).to_be_in_viewport()
            top = heading.bounding_box()["y"]
            assert 0 <= top <= 100, (width, height, arrival, top)
            back = page.locator("#model-releases .back-to-contents")
            back.focus()
            page.keyboard.press("Enter")
            expect(page.locator("#issue-contents")).to_be_focused()
            assert page.evaluate("document.documentElement.scrollHeight") == ordinary_height
            page.go_back()
            expect(page).to_have_url(url + "#model-releases")
            expect(heading).to_be_in_viewport()
            results.append({"width": width, "height": height, "arrival": arrival, "heading_top": top})
            page.goto(url + "#issue-contents", wait_until="load")
    return {"landings": results}


def model_and_timeline(page, base, output):
    load_page(page, f"{base}/{ISSUE}")
    page.locator('.issue-contents a[href="#model-releases"]').click()
    roundup = page.locator("#model-releases")
    expect(roundup).to_be_in_viewport()
    expect(roundup.locator(".release-entry")).to_have_count(5)
    entries = []
    for item in roundup.locator(".release-entry").all():
        entries.append({"model": item.locator("h3").inner_text(),
                        "date": item.locator("time").get_attribute("datetime"),
                        "change": item.locator(".release-change").inner_text(),
                        "access": item.locator(".release-access").inner_text(),
                        "source": item.locator("a").get_attribute("href")})
    assert all(row["date"].startswith("2026-11-") and row["source"].startswith("https://") for row in entries)
    expect(roundup.locator(".digest-context")).to_have_text("November 2026")
    for item in roundup.locator(".release-entry").all():
        source = item.get_by_role("link")
        expect(source).to_have_accessible_name(re.compile(re.escape(item.locator("h3").inner_text())))
        assert source.bounding_box()["height"] >= 44
    back = roundup.get_by_role("link", name="In this issue")
    back.focus()
    page.keyboard.press("Enter")
    expect(page.locator("#issue-contents")).to_be_focused()
    roundup_image = snapshot(page, output, "reader-model-roundup", roundup)
    timeline = page.locator("#story-2 .timeline-figure")
    expect(timeline.locator(".timeline-event")).to_have_count(3)
    expect(timeline.locator(".timeline-interval")).to_contain_text("23 hr 50 min")
    kinds = timeline.locator("[data-event-type]").evaluate_all("events => events.map(e => e.dataset.eventType)")
    assert kinds == ["impact", "recovery", "closure", "report-publication"], kinds
    publication = timeline.locator('[data-event-type="report-publication"] time')
    expect(publication).to_have_attribute("datetime", "2026-11-20")
    expect(publication.locator(".timeline-clock")).to_have_count(0)
    loop = page.locator("#story-2 .workflow--feedback")
    summary = loop.locator(".workflow-return-summary")
    expect(summary).to_be_visible()
    expect(summary).to_have_text("Each time a gateway failed, more traffic went to the gateways still running. That extra load triggered further failures.")
    relationships = loop.locator(".workflow-edge-label").all_text_contents()
    assert relationships == ["Exposes the defect", "Moves requests"]
    expect(loop.locator("figcaption:last-child")).to_have_count(1)
    expect(loop.get_by_role("list")).to_have_count(1)
    tree = loop.aria_snapshot()
    order = ["Less capacity, more traffic", "Exposes the defect", "Gateway failures",
             "Moves requests", "Traffic reroutes", summary.inner_text(),
             loop.locator("figcaption").inner_text()]
    positions = [tree.index(phrase) for phrase in order]
    assert positions == sorted(positions) and all(tree.count(label) == 1 for label in relationships), tree
    return {"model_entries": entries, "event_types": kinds,
            "duration": timeline.locator(".timeline-interval").inner_text(),
            "feedback_relationships": relationships,
            "screenshots": [roundup_image, snapshot(page, output, "reader-incident-timeline", timeline),
                            snapshot(page, output, "reader-feedback", loop)]}


def draft_journey(page, base, output, relative):
    load_page(page, f"{base}/{relative}")
    expect(page.locator(".draft-banner")).to_contain_text("Production rehearsal")
    robots = page.locator('meta[name="robots"]').get_attribute("content") or ""
    assert "noindex" in robots and "nofollow" in robots, robots
    expect(page.locator(".issue-intro")).to_contain_text("fictional")
    expect(page.locator("section.story")).to_have_count(3)
    expect(page.locator("section.category-lab")).to_have_count(1)
    expect(page.locator(".issue-briefs li")).to_have_count(3)
    expect(page.locator(".process-figure")).to_have_count(3)
    for pattern in ("sequence", "decision", "feedback"):
        expect(page.locator(".workflow--" + pattern)).to_have_count(1)
    expect(page.locator(".metrics > div")).to_have_count(6)
    for count in (1, 2, 3):
        expect(page.locator(f".metrics--{count} > div")).to_have_count(count)
    expect(page.locator(".reference-roundup")).to_contain_text("November 2026")
    expect(page.locator(".model-release-timeline .timeline-event")).to_have_count(5)
    expect(page.locator("#sample-method")).to_have_count(1)
    assert page.locator("img").count() >= 1
    missing = page.locator("img").evaluate_all("images => images.filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
    assert not missing, missing
    width = page.evaluate("({viewport:innerWidth, document:document.documentElement.scrollWidth})")
    assert width["document"] <= width["viewport"] + 1, width
    result = {"path": relative, "headline": page.locator("h1").inner_text(),
              "robots": robots, "stories": 3, "lab_sections": 1, "briefs": 3,
              "metrics": 6, "workflow_patterns": ["sequence", "decision", "feedback"],
              "reference_model_events": 5, "missing_images": missing, "page_width": width,
              "screenshot": snapshot(page, output, "reader-draft-top")}
    comparison = page.locator("#sample-lab .comparison-table")
    expect(comparison.locator("thead th")).to_have_count(4)
    expect(comparison.locator("tbody tr")).to_have_count(3)
    headers = comparison.locator("thead th").all_inner_texts()
    assert headers == ["Record", "Config ID", "Check", "Decision"], headers
    rows = comparison.locator("tbody tr").all_inner_texts()
    assert "R01" in rows[0] and "Include" in rows[0], rows
    assert "R05" in rows[1] and "Missing" in rows[1], rows
    assert "R06" in rows[2] and "Missing" in rows[2], rows
    region = page.locator("#sample-lab .comparison-scroll")
    expect(region).to_have_attribute("role", "region")
    expect(region).to_have_attribute("tabindex", "0")
    expect(region).to_have_attribute("aria-labelledby", "sample-lab-comparison-title")
    region.focus()
    expect(region).to_be_focused()
    scroll = region.evaluate("el => ({width:el.clientWidth, content:el.scrollWidth, left:el.scrollLeft, outline:getComputedStyle(el).outlineStyle, outlineWidth:getComputedStyle(el).outlineWidth})")
    assert scroll["content"] > scroll["width"], scroll
    assert scroll["outline"] != "none" and scroll["outlineWidth"] != "0px", scroll
    left_capture = snapshot(page, output, "reader-draft-comparison", region)
    for _ in range(20):
        region.press("ArrowRight")
    page.wait_for_function("() => {const el=document.querySelector('#sample-lab .comparison-scroll'); return el.scrollLeft+el.clientWidth >= el.scrollWidth-1;}")
    right = region.evaluate("el => ({left:el.scrollLeft, document:document.documentElement.scrollWidth, viewport:innerWidth})")
    assert right["document"] <= right["viewport"] + 1, right
    result["comparison"] = {"headers": headers, "rows": rows, "keyboard_scroll": {"before": scroll, "after": right},
        "screenshot": left_capture,
        "right_screenshot": snapshot(page, output, "reader-draft-comparison-right", region)}
    page.locator('nav[aria-label="Report navigation"] a[rel="prev"]').click()
    expect(page.locator("h1")).to_contain_text("A fake security update")
    result["previous_issue_destination"] = urlsplit(page.url).path
    assert result["previous_issue_destination"].rstrip("/").endswith("/reports/2026-11")
    # We have navigated to published November; the starter draft retains its
    # existing 'Newsletter archive' label on its own navigation.
    page.locator('nav[aria-label="Report navigation"]').get_by_role("link", name="Browse issues", exact=True).click()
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
    tasks = [("issue_to_archive", navigation), ("archive_discovery", archive_discovery), ("statistic_to_source_links", statistic_and_method),
             ("scan_stories_at_375", scan_stories), ("keyboard_skip_activation", keyboard_skip),
             ("reader_initiated_print", reader_print), ("model_roundup_and_incident_timeline", model_and_timeline)]
    tasks.append(("video_activation", video_activation))
    tasks.append(("digest_landing", digest_landing))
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
