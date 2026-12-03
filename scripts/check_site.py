#!/usr/bin/env python3
"""Check the newsletter's deterministic publication requirements.

No network requests are made. External URLs are listed for editorial triage;
an inaccessible third-party server is not treated as a broken local link.
"""
from __future__ import annotations

import argparse
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit


PROJECT_PREFIX = "/common-devops-reports/"
SITE_HOSTS = {"aaronschneider.org", "www.aaronschneider.org"}
ROOT = Path(__file__).resolve().parents[1]


class Document(HTMLParser):
    def __init__(self, text: str):
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.references: list[tuple[str, str]] = []
        self.headings: list[int] = []
        self.meta: dict[str, str] = {}
        self.canonical = ""
        self.language = ""
        self.images_without_alt = 0
        self.title = ""
        self._in_title = False
        self.feed(text)

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        if tag == "html":
            self.language = attrs.get("lang", "")
        if tag == "title":
            self._in_title = True
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
        if tag == "meta":
            name = attrs.get("name", attrs.get("property", ""))
            self.meta[name] = attrs.get("content", "")
            if name in {"og:image", "twitter:image"} and attrs.get("content"):
                self.references.append((attrs["content"], tag))
        canonical_link = tag == "link" and "canonical" in attrs.get("rel", "").split()
        if canonical_link:
            self.canonical = attrs.get("href", "")
        if tag == "img" and "alt" not in attrs:
            self.images_without_alt += 1
        for name in ("href", "src", "poster"):
            if attrs.get(name):
                kind = "link:canonical" if canonical_link and name == "href" else tag
                self.references.append((attrs[name], kind))
        if attrs.get("srcset"):
            for value in attrs["srcset"].split(","):
                if value.strip():
                    self.references.append((value.strip().split()[0], tag))

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, text):
        if self._in_title:
            self.title += text


def local_target(root: Path, source: Path, reference: str):
    """Return (file, fragment) or None for a URL outside this publication."""
    url = urlsplit(reference)
    if url.scheme in {"mailto", "tel", "data", "javascript", "blob"}:
        return None
    path = unquote(url.path)
    if url.netloc:
        if url.hostname not in SITE_HOSTS or not path.startswith(PROJECT_PREFIX):
            return None
        target = root / path.removeprefix(PROJECT_PREFIX)
    elif path.startswith("/"):
        if not path.startswith(PROJECT_PREFIX):
            return None
        target = root / path.removeprefix(PROJECT_PREFIX)
    else:
        target = source.parent / path if path else source
    target = target.resolve()
    if not target.is_relative_to(root):
        raise ValueError("local URL escapes the publication root")
    if target.is_dir():
        target /= "index.html"
    return target, unquote(url.fragment)


def check(root: Path, pages: list[Path], *, check_build: bool = True):
    root = root.resolve()
    errors, warnings, external = [], [], set()
    cache: dict[Path, Document] = {}
    local_count = 0

    def label(path):
        return str(path.relative_to(root))

    def document(path):
        if path not in cache:
            cache[path] = Document(path.read_text(encoding="utf-8"))
        return cache[path]

    def check_reference(source, reference):
        nonlocal local_count
        try:
            resolved = local_target(root, source, reference)
        except ValueError as exc:
            errors.append(f"{label(source)}: {reference}: {exc}")
            return
        if resolved is None:
            if reference.startswith(("https://", "http://", "//", "/")):
                external.add(reference)
            return
        local_count += 1
        target, fragment = resolved
        if not target.is_file():
            errors.append(f"{label(source)}: missing target {reference}")
        elif fragment and target.suffix.lower() in {".html", ".htm", ".svg"}:
            if fragment not in document(target).ids:
                errors.append(f"{label(source)}: missing fragment {reference}")

    for page in pages:
        page = page.resolve()
        if not page.is_file():
            errors.append(f"Missing page: {page}")
            continue
        doc = document(page)
        name = label(page)
        for field, value in (("title", doc.title.strip()), ("language", doc.language),
                             ("description", doc.meta.get("description")),
                             ("viewport", doc.meta.get("viewport")),
                             ("canonical URL", doc.canonical)):
            if not value:
                errors.append(f"{name}: missing {field}")
        if doc.canonical and urlsplit(doc.canonical).scheme != "https":
            errors.append(f"{name}: canonical URL must use HTTPS")
        viewport = doc.meta.get("viewport", "").lower().replace(" ", "")
        if "user-scalable=no" in viewport or "maximum-scale=1" in viewport:
            errors.append(f"{name}: viewport metadata restricts text enlargement")
        if doc.meta.get("og:url") and doc.meta["og:url"] != doc.canonical:
            errors.append(f"{name}: og:url differs from canonical URL")
        if re.fullmatch(r"reports/\d{4}-\d{2}/index\.html", name):
            expected_path = PROJECT_PREFIX + name.removesuffix("index.html")
            if urlsplit(doc.canonical).path != expected_path:
                errors.append(f"{name}: canonical URL does not match its permanent issue path")
        duplicates = [key for key, count in Counter(doc.ids).items() if count > 1]
        if duplicates:
            errors.append(f"{name}: duplicate IDs: {', '.join(duplicates)}")
        if doc.headings.count(1) != 1:
            errors.append(f"{name}: expected exactly one h1, found {doc.headings.count(1)}")
        for before, after in zip(doc.headings, doc.headings[1:]):
            if after > before + 1:
                errors.append(f"{name}: heading level jumps from h{before} to h{after}")
        if doc.images_without_alt:
            errors.append(f"{name}: {doc.images_without_alt} image(s) lack an alt attribute")
        # A noindex preview may name its intended publication URL before that
        # issue exists. This applies only to canonical metadata in the ignored
        # preview directories, never to navigation, artwork, or published pages.
        robots = set(re.split(r"[,\s]+", doc.meta.get("robots", "").lower()))
        draft_preview = "noindex" in robots and any(
            page.is_relative_to(root / folder) for folder in ("tmp", "_build")
        )
        for reference, tag in doc.references:
            if reference.lower().startswith("javascript:"):
                errors.append(f"{name}: JavaScript URL in {tag}")
            if tag == "link:canonical" and draft_preview:
                continue
            check_reference(page, reference)

    # Styles are included because missing fonts/background assets can remain
    # unnoticed by a validator that only follows HTML href and src attributes.
    for stylesheet in sorted(root.glob("assets/**/*.css")):
        css = stylesheet.read_text(encoding="utf-8")
        for reference in re.findall(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", css):
            check_reference(stylesheet, reference.strip())

    builds = []
    builder = root / "scripts/build_issue.py"
    if check_build and builder.is_file():
        for issue in sorted((root / "content/issues").glob("*.json")):
            data = json.loads(issue.read_text(encoding="utf-8"))
            if data.get("status", "draft") == "draft":
                continue
            completed = subprocess.run(
                [sys.executable, str(builder), str(issue), "--check"],
                cwd=root, text=True, capture_output=True,
            )
            builds.append({"source": label(issue), "returncode": completed.returncode,
                           "output": (completed.stdout + completed.stderr).strip()})
            if completed.returncode:
                errors.append(f"{label(issue)}: generated HTML differs or builder failed")

    cost_audit = None
    snapshot = root / "reports/2026-11/pr1513-evidence-2026-12-03.json"
    audit = root / "scripts/audit_pr1513_metrics.py"
    if snapshot.is_file() and audit.is_file():
        completed = subprocess.run([sys.executable, str(audit), str(snapshot)],
                                   text=True, capture_output=True)
        if completed.returncode:
            errors.append("PR 1513 cost audit failed")
        else:
            data = json.loads(completed.stdout)
            fields = ["trial_result_entries", "entries_with_numeric_cost",
                      "entries_with_missing_cost", "total_reported_cost_usd"]
            cost_audit = {field: data[field] for field in fields}
            expected = dict(zip(fields, [136, 124, 12, "569.47"]))
            if cost_audit != expected:
                errors.append("Dated PR 1513 evidence no longer reproduces the published metrics")
    return {"passed": not errors, "pages_checked": len(pages),
            "local_references_checked": local_count,
            "errors": errors, "warnings": warnings,
            "external_urls_for_separate_triage": sorted(external),
            "build_checks": builds, "cost_audit": cost_audit}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--page", action="append", help="Path relative to root; repeat for drafts")
    parser.add_argument("--skip-build", action="store_true", help="Check HTML without regeneration comparison")
    parser.add_argument("--output", type=Path, help="Write the full JSON result")
    args = parser.parse_args()
    root = args.root.resolve()
    pages = [root / p for p in args.page] if args.page else sorted(
        {root / "index.html", *root.glob("reports/**/index.html")}
    )
    result = check(root, pages, check_build=not args.skip_build)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
