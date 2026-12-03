#!/usr/bin/env python3
"""Copy the sample issue and execute the measured, unpublished production path.

The automation timer covers copying an existing fixture, HTML generation,
static validation, isolated browser checks, and PDF/share export. Fixture
authoring, dependency installation, queue time, and editorial/visual review
are outside this measurement.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "templates/issue-starter.json"
SHARED_FILES = (
    "scripts/build_issue.py", "templates/issue.html", "assets/newsletter.css",
    "assets/newsletter-print.css", "scripts/export_issue.py", "templates/share.html",
    "templates/issue-starter.json",
)


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def relative(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def shared_snapshot():
    names = list(SHARED_FILES)
    fixture = json.loads(STARTER.read_text(encoding="utf-8"))
    reference_issue = fixture.get("model_releases", {}).get("source_issue")
    if reference_issue:
        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", reference_issue):
            raise ValueError("Model reference issue must be YYYY-MM")
        names.append(f"content/issues/{reference_issue}.json")
    return {name: digest(ROOT / name) for name in names}


def decoded(value):
    return value.decode("utf-8", errors="replace") if isinstance(value, bytes) else value or ""


def run_stage(name, command, expected_outputs):
    started = time.monotonic()
    stage = {"stage": name, "command": command, "cwd": str(ROOT),
             "started_at_utc": utc_now()}
    try:
        completed = subprocess.run(command, cwd=ROOT, capture_output=True,
                                   text=True, encoding="utf-8", errors="replace", timeout=300)
        stage.update(returncode=completed.returncode, stdout=completed.stdout,
                     stderr=completed.stderr, passed=completed.returncode == 0)
    except subprocess.TimeoutExpired as exc:
        stage.update(returncode=None, stdout=decoded(exc.stdout), stderr=decoded(exc.stderr),
                     passed=False, error="Stage exceeded the 300-second limit")
    except OSError as exc:
        stage.update(returncode=None, stdout="", stderr="", passed=False, error=str(exc))
    stage["completed_at_utc"] = utc_now()
    stage["elapsed_seconds"] = round(time.monotonic() - started, 3)
    # A failed stage does not present older files in the same directory as new output.
    stage["outputs"] = ({relative(path): {"bytes": path.stat().st_size, "sha256": digest(path)}
                         for path in expected_outputs if path.is_file()}
                        if stage["passed"] else {})
    if stage["passed"]:
        missing = [relative(path) for path in expected_outputs if not path.is_file()]
        if missing:
            stage.update(passed=False, error=f"Command completed without expected outputs: {missing}")
    return stage


def rehearse(output, browser_executable=None):
    output = output.resolve()
    allowed = (ROOT / "tmp", ROOT / "_build")
    if not any(output.is_relative_to(folder) and output != folder for folder in allowed):
        raise ValueError("Rehearsal output must be a subdirectory of ignored tmp/ or _build/")
    output.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    report = {
        "schema_version": 1, "started_at_utc": utc_now(), "stages": [],
        "timing_scope": "Automated copying, build, static checks, isolated browser checks, and export of an existing sample fixture.",
        "excluded_from_timing": ["Fixture authoring", "Dependency installation", "CI queue time",
                                 "Editorial review", "Visual inspection", "Human work"],
        "publication_status": "Unpublished rehearsal; outputs remain in an ignored directory.",
        "review_status": "Pending separate screenshot, PDF-page, and sharing-image inspection.",
        "output_directory": relative(output),
    }
    before = shared_snapshot()
    report["shared_source_sha256_before"] = before
    source, page = output / "source.json", output / "index.html"
    source_rel, page_rel = relative(source), relative(page)
    browser_args = ["--browser-executable", browser_executable] if browser_executable else []
    copy_code = ("from pathlib import Path; import shutil,sys; "
                 "target=Path(sys.argv[2]); target.parent.mkdir(parents=True,exist_ok=True); "
                 "shutil.copyfile(sys.argv[1],target); print(f'Copied {sys.argv[1]} to {target}')")
    stages = [
        ("copy_fixture", [sys.executable, "-c", copy_code, relative(STARTER), source_rel], [source]),
        ("build_html", [sys.executable, "scripts/build_issue.py", source_rel, "--output", page_rel], [page]),
        ("static_checks", [sys.executable, "scripts/check_site.py", "--page", page_rel,
                           "--output", relative(output / "static-results.json")], [output / "static-results.json"]),
        ("browser_checks", [sys.executable, "scripts/qa_site.py", "--page", page_rel,
                            "--output-dir", relative(output / "qa"), *browser_args], [output / "qa/browser-results.json"]),
        ("export", [sys.executable, "scripts/export_issue.py", source_rel, "--page", page_rel,
                     "--output-dir", relative(output / "export"), *browser_args],
                    [output / "export/issue.pdf", output / "export/share.png",
                     output / "export/share.html", output / "export/export-report.json"]),
    ]
    report["planned_stages"] = [name for name, _, _ in stages]
    try:
        fixture = json.loads(STARTER.read_text(encoding="utf-8"))
        if fixture.get("status") != "draft":
            raise ValueError("The starter must retain status=draft for the rehearsal")
        report["fixture_issue"] = fixture["issue"]
        for name, command, outputs in stages:
            stage = run_stage(name, command, outputs)
            report["stages"].append(stage)
            if not stage["passed"]:
                report["failed_stage"] = name
                break
        report["passed"] = len(report["stages"]) == len(stages) and all(s["passed"] for s in report["stages"])
        if source.is_file() and report["stages"] and report["stages"][0]["passed"]:
            report["copied_fixture_matches_starter"] = digest(source) == before[relative(STARTER)]
            report["passed"] = report["passed"] and report["copied_fixture_matches_starter"]
    except (ValueError, KeyError, OSError) as exc:
        report.update(passed=False, runner_error=str(exc))
    finally:
        after = {name: digest(ROOT / name) if (ROOT / name).is_file() else None for name in before}
        report["shared_source_sha256_after"] = after
        report["changed_shared_files"] = [name for name in before if before[name] != after[name]]
        report["shared_files_unchanged"] = not report["changed_shared_files"]
        report["passed"] = report.get("passed", False) and report["shared_files_unchanged"]
        report["unrun_stages"] = report["planned_stages"][len(report["stages"]):]
        report["completed_at_utc"] = utc_now()
        report["elapsed_seconds"] = round(time.monotonic() - started, 3)
        (output / "rehearsal-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "tmp/rehearsal/2026-12")
    parser.add_argument("--browser-executable", help="Installed Chrome/Chromium executable")
    args = parser.parse_args()
    try:
        report = rehearse(args.output_dir, args.browser_executable)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Rehearsal could not start: {exc}\n")
    summary = {key: report[key] for key in ("passed", "started_at_utc", "completed_at_utc", "elapsed_seconds", "shared_files_unchanged")}
    summary["report"] = relative(args.output_dir / "rehearsal-report.json")
    summary["stages"] = [{key: stage[key] for key in ("stage", "passed", "elapsed_seconds")} for stage in report["stages"]]
    if report.get("failed_stage"):
        summary["failed_stage"] = report["failed_stage"]
    if report.get("runner_error"):
        summary["runner_error"] = report["runner_error"]
    print(json.dumps(summary, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
