#!/usr/bin/env python3
"""Build both public archive indexes from published issues and historical listings."""
import argparse
import calendar
from datetime import date
import json
from string import Template

from build_issue import ROOT, esc, feature_topics, validate

SITE = "https://www.aaronschneider.org/common-devops-reports/"
# Keep heading fragments from the original hand-authored archive pages.
ORIGINAL_HEADINGS = {"2026-09": "september-title", "2026-10": "october-title", "2026-11": "november-title"}


def published_sources(root):
    issues = []
    for path in sorted((root / "content/issues").glob("*.json"), reverse=True):
        source = json.loads(path.read_text(encoding="utf-8"))
        if source.get("status", "draft") == "draft":
            continue
        validate(source)
        if source["issue"] != path.stem:
            raise ValueError(f"Issue date does not match source filename: {path.name}")
        issues.append(source)
    return issues


def listings(root):
    entries = json.loads((root / "content/archive-legacy.json").read_text(encoding="utf-8"))
    for source in published_sources(root):
        entries.append({
            "issue": source["issue"], "title": source["title"],
            "description": source.get("archive_summary", source["description"]),
            "topics": feature_topics(source, source.get("model_releases")),
            "pdf": source.get("current_pdf", {}).get("href"),
        })
    if len({entry["issue"] for entry in entries}) != len(entries):
        raise ValueError("Duplicate month in archive listings")
    return sorted(entries, key=lambda entry: entry["issue"], reverse=True)


def article(entry, prefix, latest):
    issue = entry["issue"]
    when = date.fromisoformat(issue + "-01")
    month = calendar.month_name[when.month]
    label = f"{month} {when.year}"
    path = f"{prefix}{issue}/"
    heading = ORIGINAL_HEADINGS.get(issue, f"issue-{issue}-title")
    badge = "<strong>Latest issue</strong>" if latest else ""
    actions = f'<a class="archive-read" href="{path}">Read {label} report</a>'
    if entry.get("pdf"):
        actions += f'<a href="{path}{esc(entry["pdf"])}" download>{month} PDF edition</a>'
    topics = []
    for anchor, name, category in entry.get("topics", []):
        style = f' class="topic-{category}"' if category in {"security", "reliability"} else ""
        topics.append(f'<li><a{style} href="{path}#{esc(anchor)}">{esc(name)}</a></li>')
    nav = ""
    if topics:
        nav = f'\n<nav class="archive-topics" aria-label="{label} stories"><ul>\n' + "\n".join(topics) + '\n</ul></nav>'
    return (f'<article class="archive-issue-entry" aria-labelledby="{heading}">\n'
            f'<div class="archive-issue-meta"><time datetime="{issue}">{label}</time>{badge}</div>\n'
            f'<h2 id="{heading}">{esc(entry["title"])}</h2>\n<p>{esc(entry["description"])}</p>\n'
            f'<div class="archive-actions">{actions}</div>{nav}</article>')


def build(root, check=False):
    template = Template((root / "templates/archive.html").read_text(encoding="utf-8"))
    entries = listings(root)
    for name, prefix, assets, canonical in [
        ("index.html", "./reports/", "./assets", SITE),
        ("reports/index.html", "./", "../assets", SITE + "reports/"),
    ]:
        target = root / name
        markup = template.substitute(canonical=canonical, assets=assets,
                                     entries="\n".join(article(e, prefix, i == 0) for i, e in enumerate(entries)))
        if check:
            if not target.is_file() or target.read_text(encoding="utf-8") != markup:
                raise ValueError(f"Generated archive differs: {name}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(markup, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--latest", action="store_true", help="Print the latest published JSON issue date")
    args = parser.parse_args()
    if args.latest:
        sources = published_sources(ROOT)
        if not sources:
            parser.exit(1, "No published issue sources\n")
        print(sources[0]["issue"])
    else:
        build(ROOT, args.check)
