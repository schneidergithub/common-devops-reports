#!/usr/bin/env python3
"""Build a static newsletter from JSON and the shared template (Python stdlib only).

Rich HTML fields are trusted repository-authored content, not user submissions.
Use --check in CI. Draft outputs stay under ignored tmp/ or _build/ so rehearsal
content cannot overwrite published pages or other repository files. Relative local links are rebased for previews.
"""
from __future__ import annotations

import argparse
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
from string import Template
from urllib.parse import urljoin, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates/issue.html"


def esc(value):
    return html.escape(str(value), quote=True)


class LinkRewriter(HTMLParser):
    """Rebase relative content URLs without changing text or rich formatting."""
    def __init__(self, rebase):
        super().__init__(convert_charrefs=False)
        self.rebase, self.output = rebase, []

    def handle_starttag(self, tag, attrs):
        values = []
        for key, value in attrs:
            if value is None:
                values.append(key)
                continue
            if key in {"href", "src", "poster"}:
                value = self.rebase(value)
            values.append(f'{key}="{esc(value)}"')
        self.output.append("<" + tag + (" " + " ".join(values) if values else "") + ">")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        self.output.append(f"</{tag}>")

    def handle_data(self, data):
        self.output.append(data)

    def handle_entityref(self, name):
        self.output.append(f"&{name};")

    def handle_charref(self, name):
        self.output.append(f"&#{name};")

    def handle_comment(self, data):
        self.output.append(f"<!--{data}-->")


def validate(data):
    if data.get("schema_version") != 1:
        raise ValueError("schema_version must be 1")
    for key in ("issue", "month", "year", "title", "deck", "description", "canonical", "intro", "stories"):
        if not data.get(key):
            raise ValueError(f"Required issue field is missing: {key}")
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", data["issue"]):
        raise ValueError("issue must be YYYY-MM")
    if data.get("status", "draft") not in {"draft", "published"}:
        raise ValueError("status must be draft or published")
    if not data["canonical"].startswith("https://"):
        raise ValueError("canonical must be an absolute HTTPS URL")
    ids = {"top", "cover-title", "main-content", "takeaways-title", "reporting-title", "briefs-title"}
    for story in data["stories"]:
        for key in ("id", "heading_id", "title", "category", "paragraphs"):
            if not story.get(key):
                raise ValueError(f"Required story field is missing: {key}")
        for key in ("id", "heading_id"):
            value = story[key]
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", value) or value in ids:
                raise ValueError(f"Invalid or duplicate section ID: {value}")
            ids.add(value)
        for metric in story.get("metrics", []):
            if not all(metric.get(k) for k in ("value", "label")):
                raise ValueError("Each metric needs a value and label")
    for image in [data.get("cover"), data.get("share_image")] + [s.get("figure") for s in data["stories"]]:
        if image and (not image.get("src") or not image.get("alt")):
            raise ValueError("Each image needs src and a meaningful alt description")


def validate_draft_destination(data, destination, label="Draft output"):
    """Keep generated sample content inside ignored repository work directories."""
    if data.get("status", "draft") != "draft":
        return
    destination = Path(destination).resolve()
    if not any(destination.is_relative_to(ROOT / name) for name in ("tmp", "_build")):
        raise ValueError(f"{label} must stay within this repository's tmp/ or _build/")


def render_issue(data, output_path=None):
    """Return deterministic HTML. output_path controls preview-relative links."""
    validate(data)
    issue_dir = ROOT / "reports" / data["issue"]
    output = Path(output_path).resolve() if output_path else issue_dir / "index.html"

    def rebase(url):
        parts = urlsplit(url)
        if parts.scheme or parts.netloc or not parts.path or parts.path.startswith("/"):
            return url
        target = (issue_dir / parts.path).resolve()
        path = Path(os.path.relpath(target, output.parent)).as_posix()
        if parts.path.endswith("/") and not path.endswith("/"):
            path += "/"
        return urlunsplit(("", "", path, parts.query, parts.fragment))

    def rich(value):
        parser = LinkRewriter(rebase)
        parser.feed(value)
        parser.close()
        return "".join(parser.output)

    def paragraphs(values, cls=""):
        attr = f' class="{esc(cls)}"' if cls else ""
        return "\n".join(f"<p{attr}>{rich(value)}</p>" for value in values)

    def picture(image, cover=False):
        if not image:
            return ""
        mobile = f'<source media="(max-width: 900px)" srcset="{esc(rebase(image["mobile_src"]))}">' if image.get("mobile_src") else ""
        dimensions = "".join(f' {key}="{int(image[key])}"' for key in ("width", "height") if image.get(key))
        loading = ' fetchpriority="high"' if cover else ' loading="lazy"'
        caption = f'<figcaption>{rich(image["caption"])}</figcaption>' if image.get("caption") else ""
        return f'<figure class="{"cover-art" if cover else "story-art"}"><picture>{mobile}<img src="{esc(rebase(image["src"]))}"{dimensions}{loading} alt="{esc(image["alt"])}"></picture>{caption}</figure>'

    def metrics(items, label):
        if not items:
            return ""
        rows = []
        for item in items:
            note = f'<span class="metric-note">{rich(item["note"])}</span>' if item.get("note") else ""
            source = f'<a class="metric-source" href="{esc(rebase(item["source_url"]))}">{esc(item.get("source_label", "Source"))}</a>' if item.get("source_url") else ""
            rows.append(f'<div><dt>{esc(item["label"])}</dt><dd><strong>{esc(item["value"])}</strong>{note}{source}</dd></div>')
        return f'<dl class="metrics metrics--{min(len(items), 3)}" aria-label="{esc(label)}">' + "".join(rows) + "</dl>"

    def diagram(item):
        if not item:
            return ""
        steps = "".join(f'<li><strong>{esc(step["label"])}</strong><span>{rich(step.get("description", ""))}</span></li>' for step in item.get("steps", []))
        loop = f'<p class="diagram-feedback">{rich(item["feedback"])}</p>' if item.get("feedback") else ""
        caption = rich(item.get("caption", ""))
        if item.get("source_url"):
            caption += f' <a href="{esc(rebase(item["source_url"]))}">{esc(item.get("source_label", "Source"))}</a>'
        return f'<figure class="process-figure"><div class="figure-title">{esc(item["title"])}</div><ol class="process-steps">{steps}</ol>{loop}<figcaption>{caption}</figcaption></figure>'

    def story_html(story):
        category = re.sub(r"[^a-z-]", "", story.get("category_key", "general"))
        date = f'<p class="story-date">{rich(story["date_html"])}</p>' if story.get("date_html") else ""
        source = f'<p class="source">{rich(story["sources_html"])}</p>' if story.get("sources_html") else ""
        related = f'<p class="related">{rich(story["related_html"])}</p>' if story.get("related_html") else ""
        art = picture(story.get("figure"))
        media_class = " has-art" if art else ""
        prose = paragraphs(story["paragraphs"]) + source + related
        explanation = diagram(story.get("diagram"))
        figures = metrics(story.get("metrics", []), story.get("metrics_label", f'{story["title"]}: key figures'))
        after = f'<div class="story-followup">{paragraphs(story["after_content"])}</div>' if story.get("after_content") else ""
        video = ""
        if story.get("video"):
            v = story["video"]
            video = f'<figure class="story-film"><iframe src="{esc(v["src"])}" title="{esc(v["title"])}" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture" allowfullscreen></iframe><figcaption><a href="{esc(v["url"])}">{esc(v["title"])}</a></figcaption></figure>'
        return f'''<section class="story category-{category}" id="{esc(story["id"])}" tabindex="-1" aria-labelledby="{esc(story["heading_id"])}">
<header class="story-heading"><p class="eyebrow">{esc(story["category"])}</p><h2 id="{esc(story["heading_id"])}">{esc(story["title"])}</h2>{date}</header>
<div class="story-layout{media_class}"><div class="story-copy">{prose}</div>{art}</div>
{explanation}{after}{figures}{video}
</section>'''

    nav = []
    for item in data.get("navigation", []):
        rel = f' rel="{esc(item["rel"])}"' if item.get("rel") else ""
        nav.append(f'<a href="{esc(rebase(item["href"]))}"{rel}>{esc(item["label"])}</a>')
    pdf = data.get("current_pdf")
    if pdf:
        nav.append(f'<a href="{esc(rebase(pdf["href"]))}" download>{esc(pdf.get("label", "Download current PDF"))}</a>')
    topics = [
        f'<li><a href="#{esc(story["id"])}">{esc(story.get("nav_label", story["category"]))}</a></li>'
        for story in data["stories"]
    ]
    if data.get("briefs"):
        topics.append('<li><a href="#briefs-title">In brief</a></li>')
    if data.get("takeaways"):
        topics.append('<li><a href="#takeaways-title">Takeaways</a></li>')
    contents = '<nav class="issue-contents" aria-label="In this issue"><span>In this issue</span><ul>' + "".join(topics) + '</ul></nav>'
    takeaways = ""
    if data.get("takeaways"):
        items = "".join(f"<li>{rich(item)}</li>" for item in data["takeaways"])
        note = f'<p class="reporting-note">{rich(data["takeaways_note"])}</p>' if data.get("takeaways_note") else ""
        takeaways = f'<section class="issue-takeaways" aria-labelledby="takeaways-title"><h2 id="takeaways-title">Engineering takeaways</h2><ul>{items}</ul>{note}</section>'
    briefs = ""
    if data.get("briefs"):
        items = []
        for item in data["briefs"]:
            source = f'<a href="{esc(rebase(item["source_url"]))}">{esc(item.get("source_label", "Source"))}</a>' if item.get("source_url") else ""
            items.append(f'<li><h3>{esc(item["title"])}</h3><p>{rich(item["text"])} {source}</p></li>')
        briefs = '<section class="issue-briefs" aria-labelledby="briefs-title"><h2 id="briefs-title">In brief</h2><ul>' + "".join(items) + "</ul></section>"
    notes = paragraphs(data.get("reporting_notes", []))
    method = data.get("research_method")
    if method:
        notes += f'<details class="research-method" id="{esc(method.get("id", "research-method"))}"><summary>{esc(method["title"])}</summary>{paragraphs(method["paragraphs"])}</details>'
    notes_section = f'<section class="reporting-notes" aria-labelledby="reporting-title"><h2 id="reporting-title">Sources and reporting notes</h2>{notes}</section>' if notes else ""
    social = []
    def meta(attr, key, value):
        social.append(f'<meta {attr}="{key}" content="{esc(value)}">')
    for key, value in {"og:type":"article", "og:site_name":"Common DevOps", "og:title":data["title"], "og:description":data["description"], "og:url":data["canonical"]}.items():
        meta("property", key, value)
    image = data.get("share_image")
    meta("name", "twitter:card", "summary_large_image" if image else "summary")
    meta("name", "twitter:title", data["title"])
    meta("name", "twitter:description", data["description"])
    if image:
        url = urljoin(data["canonical"], image["src"])
        for key, value in {"og:image":url, "og:image:width":image.get("width", 1200), "og:image:height":image.get("height", 630), "og:image:alt":image["alt"]}.items():
            meta("property", key, value)
        meta("name", "twitter:image", url)
        meta("name", "twitter:image:alt", image["alt"])
    if data.get("updated"):
        meta("property", "article:modified_time", data["updated"])
    draft = data.get("status", "draft") == "draft"
    context = {
        "page_title":esc(data["title"] + " | Common DevOps"), "description":esc(data["description"]),
        "canonical":esc(data["canonical"]), "social_metadata":"\n".join(social),
        "robots_metadata":'<meta name="robots" content="noindex, nofollow">' if draft else "",
        "stylesheet":esc(Path(os.path.relpath(ROOT / "assets/newsletter.css", output.parent)).as_posix()) + "?v=2",
        "print_stylesheet":esc(Path(os.path.relpath(ROOT / "assets/newsletter-print.css", output.parent)).as_posix()) + "?v=2",
        "draft_banner":'<aside class="draft-banner">Production rehearsal · Sample content · Not a published issue</aside>' if draft else "",
        "archive_url":esc(rebase("../../")), "issue":esc(data["issue"]), "month":esc(data["month"]), "year":esc(data["year"]),
        "title_html":rich(data.get("title_html", esc(data["title"]))), "deck":esc(data["deck"]), "cover":picture(data.get("cover"), cover=True),
        "navigation":"\n".join(nav), "contents":contents, "intro":paragraphs(data["intro"]), "stories":"\n".join(story_html(s) for s in data["stories"]),
        "briefs":briefs, "takeaways":takeaways, "reporting_notes":notes_section,
    }
    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(context)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Issue JSON source")
    parser.add_argument("--output", type=Path, help="Alternate HTML destination for a preview/rehearsal")
    parser.add_argument("--check", action="store_true", help="Fail if the output is missing or differs; do not write")
    args = parser.parse_args()
    data = json.loads(args.source.read_text(encoding="utf-8"))
    validate(data)
    output = (args.output or ROOT / "reports" / data["issue"] / "index.html").resolve()
    try:
        validate_draft_destination(data, output)
    except ValueError as exc:
        parser.error(str(exc))
    rendered = render_issue(data, output)
    if args.check:
        if not output.exists() or output.read_text(encoding="utf-8") != rendered:
            parser.exit(1, f"Generated HTML differs: {output}\nRun the build and review the change.\n")
        print(f"Generated HTML is current: {output.relative_to(ROOT) if output.is_relative_to(ROOT) else output}")
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8")
        print(f"Built {output.relative_to(ROOT) if output.is_relative_to(ROOT) else output}")


if __name__ == "__main__":
    main()
