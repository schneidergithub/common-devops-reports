#!/usr/bin/env python3
"""Exercise the normal publication commands on a disposable copy of the site."""
import argparse
import calendar
from datetime import date, timedelta
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

from build_archive import ROOT, SITE, listings
from qa_site import local_server
from reader_tasks import archive_discovery


def rehearse(root, output, executable):
    for name in ("content", "templates", "scripts", "reports", "assets"):
        shutil.copytree(ROOT / name, root / name, ignore=shutil.ignore_patterns("__pycache__"))

    def run(script, *args):
        return subprocess.run([sys.executable, "scripts/" + script, *args], cwd=root,
                              check=True, capture_output=True, text=True).stdout.strip()

    previous = run("build_archive.py", "--latest")
    next_month = (date.fromisoformat(previous + "-01").replace(day=28) + timedelta(days=4)).replace(day=1)
    issue = next_month.strftime("%Y-%m")
    source = root / "content/issues" / (issue + ".json")
    pdf = "rehearsal-edition.pdf"
    data = {
        "schema_version": 1, "issue": issue, "status": "draft", "month": calendar.month_name[next_month.month],
        "year": next_month.year, "title": "Publication rehearsal", "deck": "Sample issue",
        "description": "Disposable archive rehearsal", "canonical": SITE + f"reports/{issue}/",
        "intro": ["Sample issue"], "current_pdf": {"href": pdf},
        "stories": [{"id": "archive-sample", "heading_id": "sample-heading", "category": "Lab",
                     "title": "Rehearsal story", "paragraphs": ["Sample content for this check."]}],
    }
    source.write_text(json.dumps(data))
    run("build_issue.py", source, "--output", "tmp/preview/index.html")
    run("build_archive.py")
    assert run("build_archive.py", "--latest") == previous
    prior = [record["issue"] for record in listings(root)]
    for archive in ("index.html", "reports/index.html"):
        assert f"{issue}/" not in (root / archive).read_text()
    data["status"] = "published"
    source.write_text(json.dumps(data))
    run("build_issue.py", source)
    run("build_issue.py", source, "--check")
    browser_args = ["--browser-executable", executable] if executable else []
    run("export_issue.py", source, "--output-dir", "tmp/export", *browser_args)
    shutil.copyfile(root / "tmp/export/issue.pdf", root / "reports" / issue / pdf)
    run("build_archive.py")
    run("build_archive.py", "--check")
    assert run("build_archive.py", "--latest") == issue
    assert [record["issue"] for record in listings(root)] == [issue, *prior]
    with local_server(root) as base, sync_playwright() as api:
        browser = api.chromium.launch(executable_path=executable)
        page = browser.new_page()
        page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base + "/") else route.abort())
        result = archive_discovery(page, base, output, root)
        browser.close()
    return {"rehearsed_issue": issue, "latest_while_draft": previous,
            "draft_hidden_on_both_indexes": True, "latest_once_published": issue, **result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser-executable")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "tmp/qa/archive-rehearsal")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        result = rehearse(Path(temp), args.output_dir, args.browser_executable)
    (args.output_dir / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"Verified draft and published archive transitions for {result['rehearsed_issue']}.")
