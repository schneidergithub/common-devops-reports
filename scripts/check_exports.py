#!/usr/bin/env python3
"""Verify reviewed newsletter exports still match their recorded source files.

This check reads repository files without regenerating the PDF or sharing image.
An accepted visual review applies only while every recorded hash still matches.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path, PurePosixPath
import re

ROOT = Path(__file__).resolve().parents[1]
SHA256 = re.compile(r"[0-9a-f]{64}\Z")


def repository_file(root, name):
    """Resolve a manifest path without allowing it to leave the repository."""
    if not isinstance(name, str) or not name or "\\" in name:
        raise ValueError("file paths must be nonempty repository-relative POSIX paths")
    relative = PurePosixPath(name)
    if relative.is_absolute() or ".." in relative.parts or str(relative) in {"", "."}:
        raise ValueError(f"unsafe repository path: {name}")
    target = (root / name).resolve()
    if not target.is_relative_to(root):
        raise ValueError(f"path escapes the repository: {name}")
    if not target.is_file():
        raise ValueError(f"missing file: {name}")
    return target


def check_manifest(manifest, root=ROOT, expected_issue=None):
    root, manifest = Path(root).resolve(), Path(manifest).resolve()
    errors = []
    result = {"passed": False, "manifest": str(manifest), "issue": None,
              "sources_checked": 0, "artifacts_checked": 0, "errors": errors}
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        errors.append(f"Cannot read export review manifest: {exc}")
        return result
    if not isinstance(data, dict):
        errors.append("Manifest must be a JSON object")
        return result
    result["issue"] = data.get("issue")
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        errors.append("schema_version must be 1")
    issue = data.get("issue")
    if not isinstance(issue, str) or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", issue):
        errors.append("issue must be a valid YYYY-MM identifier")

    if expected_issue is not None:
        if issue != expected_issue:
            errors.append(f"Expected an accepted manifest for {expected_issue}, found {issue}")
        else:
            source_name = f"content/issues/{issue}.json"
            sources = data.get("source_sha256") or {}
            if source_name not in sources or f"reports/{issue}/index.html" not in sources:
                errors.append("The review must cover the selected issue source and generated page")
            source_path = root / source_name
            if source_path.is_file():
                source = json.loads(source_path.read_text(encoding="utf-8"))
                for relative in (source.get("current_pdf", {}).get("href"), source.get("share_image", {}).get("src")):
                    if relative and f"reports/{issue}/{relative}" not in (data.get("artifacts") or {}):
                        errors.append(f"Selected issue artifact missing from review: {relative}")

    review = data.get("visual_review")
    if not isinstance(review, dict):
        errors.append("visual_review must record an accepted review")
    else:
        if review.get("status") != "accepted":
            errors.append("visual_review.status must be accepted")
        reviewer = review.get("reviewer")
        if not isinstance(reviewer, str) or not reviewer.strip():
            errors.append("visual_review.reviewer must identify the reviewer")
        try:
            stamp = datetime.fromisoformat(review.get("reviewed_at_utc", "").replace("Z", "+00:00"))
            if stamp.tzinfo is None or stamp.utcoffset() != timedelta(0):
                raise ValueError("UTC timezone required")
        except (AttributeError, TypeError, ValueError):
            errors.append("visual_review.reviewed_at_utc must be an ISO 8601 UTC timestamp")
        notes = review.get("notes")
        valid_notes = isinstance(notes, str) and bool(notes.strip())
        if isinstance(notes, list):
            valid_notes = bool(notes) and all(isinstance(note, str) and note.strip() for note in notes)
        if not valid_notes:
            errors.append("visual_review.notes must describe the inspected output")

    for field, count in (("source_sha256", "sources_checked"), ("artifacts", "artifacts_checked")):
        entries = data.get(field)
        if not isinstance(entries, dict) or not entries:
            errors.append(f"{field} must be a nonempty file map")
            continue
        for name, record in entries.items():
            expected_hash = record if field == "source_sha256" else record.get("sha256") if isinstance(record, dict) else None
            if not isinstance(expected_hash, str) or not SHA256.fullmatch(expected_hash):
                errors.append(f"{field}: invalid SHA-256 for {name}")
                continue
            expected_bytes = None
            if field == "artifacts":
                expected_bytes = record.get("bytes")
                if type(expected_bytes) is not int or expected_bytes < 1:
                    errors.append(f"artifacts: bytes must be a positive integer for {name}")
                    continue
            try:
                target = repository_file(root, name)
                contents = target.read_bytes()
            except (OSError, ValueError) as exc:
                errors.append(f"{field}: {exc}")
                continue
            result[count] += 1
            if hashlib.sha256(contents).hexdigest() != expected_hash:
                errors.append(f"{field}: SHA-256 changed for {name}; regenerate and review the affected export")
            if expected_bytes is not None and len(contents) != expected_bytes:
                errors.append(f"artifacts: byte count changed for {name}: expected {expected_bytes}, found {len(contents)}")
    result["passed"] = not errors
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="Reviewed export manifest JSON")
    parser.add_argument("--issue", help="Require the reviewed source and distributed files of this issue")
    parser.add_argument("--output", type=Path, help="Write the JSON check result")
    args = parser.parse_args()
    result = check_manifest(args.manifest, expected_issue=args.issue)
    output = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    print(output, end="")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
