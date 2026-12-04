#!/usr/bin/env python3
"""Build a static newsletter from JSON and the shared template (Python stdlib only).

Rich HTML fields are trusted repository-authored content, not user submissions.
Use --check in CI. Draft outputs stay under ignored tmp/ or _build/ so rehearsal
content cannot overwrite published pages or other repository files. Relative local links are rebased for previews.
"""
from __future__ import annotations

import argparse
import calendar
from datetime import date, datetime, timezone
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
from string import Template
from urllib.parse import urljoin, urlsplit, urlunsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates/issue.html"


def esc(value):
    return html.escape(str(value), quote=True)


def text_field(record, key, context):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{context} needs nonempty {key}")
    return value


def record_id(value, context):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", value):
        raise ValueError(f"Invalid {context} ID: {value}")
    return value


def calendar_date(value, context):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(f"{context} must be an ISO calendar date")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"Invalid {context}: {value}") from exc


def event_time(value):
    """Retain day precision; timed events must carry an explicit UTC offset."""
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return calendar_date(value, "event date")
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2})", value):
        raise ValueError("Timed events need an ISO timestamp with a UTC offset")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"Invalid event timestamp: {value}") from exc


def source_url(value, draft=False):
    if draft and isinstance(value, str) and re.fullmatch(r"#[A-Za-z][A-Za-z0-9_-]*", value):
        return
    parts = urlsplit(value) if isinstance(value, str) else None
    if not parts or parts.scheme != "https" or not parts.netloc:
        raise ValueError("Component sources need an HTTPS URL (or a draft method anchor)")


def resolve_model_releases(data):
    """A draft may demonstrate one published roundup without copying its records."""
    module = data.get("model_releases")
    if not module or not module.get("source_issue"):
        return module
    source_issue = module["source_issue"]
    if data.get("status", "draft") != "draft" or module.get("reference") is not True:
        raise ValueError("A model source_issue requires draft status and reference:true")
    if not isinstance(source_issue, str) or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", source_issue):
        raise ValueError("Model source_issue must be YYYY-MM")
    if set(module) - {"source_issue", "reference", "presentation"}:
        raise ValueError("A referenced model roundup cannot also define inline fields or records")
    try:
        original = json.loads((ROOT / "content/issues" / f"{source_issue}.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read model source issue: {source_issue}") from exc
    source = original.get("model_releases")
    if original.get("status") != "published" or original.get("issue") != source_issue or not source or source.get("source_issue"):
        raise ValueError("Model source_issue must contain a published inline model roundup")
    validate_model_releases(source, original)
    return {**source, "reference": True, "source_issue": source_issue, "presentation": module.get("presentation", "digest")}


def validate_model_releases(module, data):
    text_field(module, "title", "Model releases")
    start = calendar_date(module.get("coverage_start"), "coverage_start")
    end = calendar_date(module.get("coverage_end"), "coverage_end")
    if start > end:
        raise ValueError("Model release coverage is reversed")
    reference = module.get("reference", False)
    if not isinstance(reference, bool) or (reference and data.get("status", "draft") != "draft"):
        raise ValueError("Reference model coverage is allowed only in drafts")
    year, month = map(int, data["issue"].split("-"))
    if not reference and (start != date(year, month, 1) or end != date(year, month, calendar.monthrange(year, month)[1])):
        raise ValueError("Model release coverage must match the issue calendar month")
    if module.get("presentation", "digest") not in {"digest", "timeline"}:
        raise ValueError("Model releases presentation must be digest or timeline")
    records = module.get("records")
    if not isinstance(records, list) or not records:
        raise ValueError("Model releases needs records")
    ids = set()
    for item in records:
        identifier = record_id(item.get("id"), "model release")
        if identifier in ids:
            raise ValueError(f"Duplicate model release ID: {identifier}")
        ids.add(identifier)
        for key in ("provider", "model", "change", "status", "access"):
            text_field(item, key, "Model release")
        if item.get("event_type") not in {"announcement", "preview", "release", "update"}:
            raise ValueError("Invalid model release event_type")
        when = calendar_date(item.get("event_date"), "model event_date")
        if not start <= when <= end:
            raise ValueError(f"Model event lies outside coverage: {identifier}")
        source_url(item.get("source_url"))
        for key in ("announcement_date", "availability_date", "source_publication_date", "verified_on"):
            if item.get(key):
                calendar_date(item[key], key)


def validate_timeline(item, draft=False):
    text_field(item, "title", "Timeline")
    events = item.get("events")
    if not isinstance(events, list) or not events:
        raise ValueError("Timeline needs events")
    parsed, previous, previous_timed, display_zone = {}, None, None, None
    if item.get("timezone"):
        try:
            display_zone = ZoneInfo(item["timezone"])
        except (ZoneInfoNotFoundError, ValueError, TypeError) as exc:
            raise ValueError("Timeline timezone must be an IANA timezone") from exc
    for event in events:
        identifier = record_id(event.get("id"), "timeline event")
        if identifier in parsed:
            raise ValueError(f"Duplicate timeline event ID: {identifier}")
        text_field(event, "label", "Timeline event")
        kind = event.get("event_type", "milestone")
        if not isinstance(kind, str) or not re.fullmatch(r"[a-z][a-z-]*", kind):
            raise ValueError("Timeline event_type must be a lowercase hyphenated label")
        source_url(event.get("source_url"), draft)
        when = event_time(event.get("at"))
        if isinstance(when, datetime):
            if display_zone is None:
                raise ValueError("Timed timeline events need a display timezone")
            when = when.astimezone(display_zone)
            if previous_timed is not None and when.astimezone(timezone.utc) < previous_timed:
                raise ValueError("Known timed events must be chronological")
            previous_timed = when.astimezone(timezone.utc)
        if previous is not None:
            previous_day = previous.date() if isinstance(previous, datetime) else previous
            current_day = when.date() if isinstance(when, datetime) else when
            if current_day < previous_day or (isinstance(previous, datetime) and isinstance(when, datetime) and when.astimezone(timezone.utc) < previous.astimezone(timezone.utc)):
                raise ValueError("Timeline events must be chronological")
        parsed[identifier], previous = when, when
    interval = item.get("interval")
    if interval:
        text_field(interval, "label", "Timeline interval")
        start, end = parsed.get(interval.get("start")), parsed.get(interval.get("end"))
        if not isinstance(start, datetime) or not isinstance(end, datetime):
            raise ValueError("Timeline durations need two timed event endpoints")
        if end.astimezone(timezone.utc) <= start.astimezone(timezone.utc):
            raise ValueError("Timeline interval must have positive elapsed time")


def workflow_parts(item):
    """Normalize three small layouts; legacy ordered steps remain a sequence."""
    variant = item.get("variant", "sequence")
    if variant not in {"sequence", "decision", "feedback"}:
        raise ValueError("Diagram variant must be sequence, decision, or feedback")
    text_field(item, "title", "Diagram")
    raw_steps = item.get("steps")
    if not isinstance(raw_steps, list) or not 2 <= len(raw_steps) <= 6:
        raise ValueError("A workflow needs between two and six steps")
    steps, ids = [], []
    for index, step in enumerate(raw_steps):
        text_field(step, "label", "Workflow step")
        identifier = record_id(step.get("id", f"step-{index + 1}"), "workflow step")
        if identifier in ids:
            raise ValueError(f"Duplicate workflow step ID: {identifier}")
        ids.append(identifier)
        steps.append({**step, "id": identifier})
    forward = [(ids[i], ids[i + 1]) for i in range(len(ids) - 1)]
    edges = item.get("connections")
    if edges is None and variant == "sequence":
        edges = [{"from": start, "to": end} for start, end in forward]
    if not isinstance(edges, list) or not edges:
        raise ValueError("This workflow needs explicit connections")
    pairs = []
    for edge in edges:
        pair = edge.get("from"), edge.get("to")
        if pair[0] not in ids or pair[1] not in ids or pair[0] == pair[1] or pair in pairs:
            raise ValueError("Workflow connection has an invalid, repeated, or self endpoint")
        pairs.append(pair)
    if variant == "sequence" and set(pairs) != set(forward):
        raise ValueError("Sequence connections must follow step order")
    if variant == "feedback":
        back = [edge for edge in edges if (edge["from"], edge["to"]) not in forward]
        if not set(forward).issubset(pairs) or len(back) != 1 or back[0]["from"] != ids[-1] or back[0]["to"] not in ids[:-1]:
            raise ValueError("Feedback needs consecutive steps and one return from the last step")
        text_field(back[0], "label", "Feedback connection")
    if variant == "decision":
        required = {("input", "decision"), ("decision", "pass"), ("decision", "fail"), ("pass", "output")}
        if set(ids) != {"input", "decision", "pass", "fail", "output"} or not required.issubset(pairs) or not set(pairs).issubset(required | {("fail", "decision")}):
            raise ValueError("Decision layout needs input, decision, pass, fail, output and its named branches")
        for edge in edges:
            if edge["from"] == "decision" or edge["from"] == "fail":
                text_field(edge, "label", "Decision branch")
    return variant, steps, edges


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
    for key in ("show_takeaways", "show_reporting_notes", "show_footer", "show_intro_on_web"):
        if key in data and not isinstance(data[key], bool):
            raise ValueError(f"{key} must be a boolean")
    if not data["canonical"].startswith("https://"):
        raise ValueError("canonical must be an absolute HTTPS URL")
    ids = {"top", "cover-title", "main-content", "takeaways-title", "reporting-title", "briefs-title", "model-releases", "model-releases-title", "issue-contents"}
    draft = data.get("status", "draft") == "draft"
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
        if "show_figure" in story and not isinstance(story["show_figure"], bool):
            raise ValueError("show_figure must be a boolean")
        if ending := story.get("illustrated_ending"):
            if len(story.get("metrics", [])) != 1:
                raise ValueError("An illustrated ending needs one closing statistic")
            for key in ("sentence_html", "src", "alt"):
                text_field(ending, key, "Illustrated ending")
            if ending["sentence_html"].count("{value}") != 1:
                raise ValueError("The closing sentence must include the metric value once")
        if "links" in story:
            if not isinstance(story["links"], list) or len(story["links"]) != 2:
                raise ValueError("Story links must contain exactly two entries")
            for link in story["links"]:
                text_field(link, "label", "Story link")
                source_url(link.get("url"), draft)
        if story.get("diagram"):
            workflow_parts(story["diagram"])
            if story["diagram"].get("source_url"):
                source_url(story["diagram"]["source_url"], draft)
            for suffix in ("workflow", "workflow-title", "workflow-relationships"):
                value = f'{story["id"]}-{suffix}'
                if value in ids:
                    raise ValueError(f"Duplicate generated section ID: {value}")
                ids.add(value)
        if story.get("timeline"):
            validate_timeline(story["timeline"], draft)
            value = f'{story["id"]}-timeline-title'
            if value in ids:
                raise ValueError(f"Duplicate generated section ID: {value}")
            ids.add(value)
        if "comparison" in story:
            item = story["comparison"]
            if not isinstance(item, dict):
                raise ValueError("Comparison must be an object")
            text_field(item, "title", "Comparison")
            columns, rows = item.get("columns"), item.get("rows")
            if not isinstance(columns, list) or not columns or any(not isinstance(label, str) or not label.strip() for label in columns):
                raise ValueError("Comparison columns must contain nonempty headers")
            if not isinstance(rows, list) or not rows:
                raise ValueError("Comparison needs at least one row")
            for row in rows:
                if not isinstance(row, list) or len(row) != len(columns) or any(not isinstance(cell, str) for cell in row):
                    raise ValueError("Each comparison row must contain one string cell per column")
            for key in ("basis", "caption", "source_label"):
                if key in item and not isinstance(item[key], str):
                    raise ValueError(f"Comparison {key} must be plain text")
            if item.get("source_url"):
                source_url(item["source_url"], draft)
            value = f'{story["id"]}-comparison-title'
            if value in ids:
                raise ValueError(f"Duplicate generated section ID: {value}")
            ids.add(value)
    model_releases = resolve_model_releases(data)
    if model_releases:
        validate_model_releases(model_releases, data)
    promotion_ids = set()
    for item in data.get("promotions", []):
        identifier = record_id(item.get("id"), "promotion")
        if identifier in promotion_ids or identifier == "issue":
            raise ValueError("Promotion IDs must be unique and cannot be issue")
        promotion_ids.add(identifier)
        text_field(item, "subtitle", "Promotion")
        if item.get("story_id"):
            story = next((s for s in data["stories"] if s["id"] == item["story_id"]), None)
            if not story or not story.get("figure") or item.get("module"):
                raise ValueError("Story promotion needs one existing illustrated story")
        elif item.get("module") != "model_releases" or not data.get("model_releases", {}).get("records"):
            raise ValueError("Module promotion needs inline model release records")
    for image in [data.get("cover"), data.get("share_image")] + [s.get("figure") for s in data["stories"]]:
        if image and "web_sources" in image:
            variants = image["web_sources"]
            if not isinstance(variants, list) or not variants:
                raise ValueError("web_sources needs responsive image candidates")
            widths = []
            for item in variants:
                if not isinstance(item.get("src"), str) or not item["src"].endswith(".webp") or type(item.get("width")) is not int or item["width"] < 1:
                    raise ValueError("Responsive candidates need a WebP src and positive integer width")
                widths.append(item["width"])
            if widths != sorted(set(widths)):
                raise ValueError("Responsive image widths must be increasing and unique")
        if image and (not image.get("src") or not image.get("alt")):
            raise ValueError("Each image needs src and a meaningful alt description")


def validate_draft_destination(data, destination, label="Draft output"):
    """Keep generated sample content inside ignored repository work directories."""
    if data.get("status", "draft") != "draft":
        return
    destination = Path(destination).resolve()
    if not any(destination.is_relative_to(ROOT / name) for name in ("tmp", "_build")):
        raise ValueError(f"{label} must stay within this repository's tmp/ or _build/")


def feature_topics(data, models):
    topics = [(story["id"], story.get("nav_label", story["title"]), story.get("category_key", "general"))
              for story in data["stories"]]
    if models:
        topics.append(("model-releases", models.get("nav_label", models["title"]), "lab"))
    return topics


def render_issue(data, output_path=None):
    """Return deterministic HTML. output_path controls preview-relative links."""
    validate(data)
    model_releases = resolve_model_releases(data)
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
        responsive = ""
        if image.get("web_sources"):
            candidates = ", ".join(f'{rebase(item["src"])} {int(item["width"])}w' for item in image["web_sources"])
            responsive = f'<source media="screen" type="image/webp" srcset="{esc(candidates)}" sizes="(min-width: 1088px) 420px, (max-width: 600px) calc(100vw - 3rem), 576px">'
        dimensions = "".join(f' {key}="{int(image[key])}"' for key in ("width", "height") if image.get(key))
        loading = ' fetchpriority="high"' if cover else ' loading="lazy"'
        caption = f'<figcaption>{rich(image["caption"])}</figcaption>' if image.get("caption") else ""
        return f'<figure class="{"cover-art" if cover else "story-art"}"><picture>{responsive}{mobile}<img src="{esc(rebase(image["src"]))}"{dimensions}{loading} alt="{esc(image["alt"])}"></picture>{caption}</figure>'

    def metrics(items, label, show_sources=True):
        if not items:
            return ""
        rows = []
        for item in items:
            note = f'<span class="metric-note">{rich(item["note"])}</span>' if item.get("note") else ""
            source = f'<a class="metric-source" href="{esc(rebase(item["source_url"]))}">{esc(item.get("source_label", "Source"))}</a>' if show_sources and item.get("source_url") else ""
            rows.append(f'<div><dt>{esc(item["label"])}</dt><dd><strong>{esc(item["value"])}</strong>{note}{source}</dd></div>')
        return f'<dl class="metrics metrics--{min(len(items), 3)}" aria-label="{esc(label)}">' + "".join(rows) + "</dl>"

    def diagram(item, scope, show_sources=True):
        if not item:
            return ""
        variant, nodes, edges = workflow_parts(item)
        labels = {node["id"]: node["label"] for node in nodes}
        branch_labels = {edge["to"]: edge.get("label", "") for edge in edges if edge["from"] == "decision"}
        forward_labels = {(edge["from"], edge["to"]): edge["label"] for edge in edges if edge.get("label")}
        rendered = []
        for index, node in enumerate(nodes):
            branch = f'<span class="workflow-branch-label">{esc(branch_labels[node["id"]])}</span>' if node["id"] in branch_labels else ""
            description = f'<span class="workflow-description">{rich(node["description"])}</span>' if node.get("description") else ""
            branching = '<svg class="workflow-branch-arrows" viewBox="0 0 1000 46" preserveAspectRatio="none" aria-hidden="true"><path d="M500 2 V16 H250 V40 M500 16 H750 V40"/><path d="M244 34 L250 42 L256 34 M744 34 L750 42 L756 34"/></svg>' if variant == "decision" and node["id"] == "decision" else ""
            connector = ""
            relationship = ""
            if variant != "decision" and index + 1 < len(nodes):
                connector = '<span class="workflow-connector" aria-hidden="true"></span>'
                label = forward_labels.get((node["id"], nodes[index + 1]["id"]))
                if variant == "feedback" and label:
                    relationship = f'<span class="workflow-edge-label sr-only">{esc(label)}</span>'
            rendered.append(f'<li class="workflow-node" data-step="{esc(node["id"])}">{branch}<strong>{esc(node["label"])}</strong>{description}{relationship}{branching}{connector}</li>')
        relationship_list = ""
        if variant != "feedback":
            relationships = []
            for edge in edges:
                if variant == "sequence" and not edge.get("label"):
                    continue
                label = f' ({edge["label"]})' if edge.get("label") else ""
                relationships.append(f'<li>{esc(labels[edge["from"]])} → {esc(labels[edge["to"]])}{esc(label)}.</li>')
            if relationships:
                relationship_list = f'<ul class="workflow-relationships sr-only" id="{esc(scope)}-workflow-relationships">{"".join(relationships)}</ul>'
        return_path, return_label, screen_loop = "", "", ""
        if variant == "feedback":
            edge = next(edge for edge in edges if edge["from"] == nodes[-1]["id"])
            start_x = round(1000 * (len(nodes) - .5) / len(nodes))
            target_index = next(i for i, node in enumerate(nodes) if node["id"] == edge["to"])
            end_x = round(1000 * (target_index + .5) / len(nodes))
            return_path = f'<svg class="workflow-return" viewBox="0 0 1000 40" preserveAspectRatio="none" aria-hidden="true"><path d="M{start_x} 0 V28 H{end_x} V4"/><path d="M{end_x - 6} 10 L{end_x} 2 L{end_x + 6} 10"/></svg>'
            return_label = f'<p class="workflow-return-label"><span aria-hidden="true">↺ </span><strong>{esc(edge["label"])}</strong>: {esc(labels[edge["from"]])} → {esc(labels[edge["to"]])}.</p>'
            screen_loop = (f'<div class="workflow-loop" aria-hidden="true" style="grid-column: {target_index + 1} / {len(nodes)}">'
                           f'<b>{esc(edge["label"])}</b></div>')
            if summary := edge.get("description"):
                return_label += (f'<p class="workflow-return-summary"><strong>Back to step {target_index + 1}.</strong> '
                                 f'{esc(summary)}</p>')
        if variant == "decision":
            edge = next((edge for edge in edges if edge["from"] == "fail"), None)
            if edge:
                return_label = f'<p class="workflow-return-label"><span aria-hidden="true">↺ </span><strong>{esc(edge["label"])}</strong>: {esc(labels["fail"])} → {esc(labels["decision"])}.</p>'
        legacy_feedback = f'<p class="diagram-feedback">{rich(item["feedback"])}</p>' if item.get("feedback") else ""
        caption = rich(item.get("caption", ""))
        if show_sources and item.get("source_url"):
            caption += f' <a href="{esc(rebase(item["source_url"]))}">{esc(item.get("source_label", "Source"))}</a>'
        caption = f'<figcaption>{caption}</figcaption>' if caption else ""
        return f'<figure class="process-figure workflow workflow--{variant}" id="{esc(scope)}-workflow" aria-labelledby="{esc(scope)}-workflow-title"><h3 class="figure-title" id="{esc(scope)}-workflow-title">{esc(item["title"])}</h3><div class="workflow-canvas" style="--workflow-count: {len(nodes)}"><ol class="process-steps workflow-steps">{"".join(rendered)}</ol>{return_path}{screen_loop}</div>{return_label}{legacy_feedback}{relationship_list}{caption}</figure>'

    def timeline(item, scope, show_sources=True, show_title=True, extra_class=""):
        if not item:
            return ""
        events = item["events"]
        display_zone = ZoneInfo(item["timezone"]) if item.get("timezone") else None
        heading_id = f"{scope}-timeline-title" if show_title else "model-releases-title"
        heading = f'<h3 class="figure-title" id="{esc(heading_id)}">{esc(item["title"])}</h3>' if show_title else ""
        zone = f'<p class="timeline-zone">Times in {esc(item["timezone"])}</p>' if any(isinstance(event_time(event["at"]), datetime) for event in events) else ""
        interval = ""
        if item.get("interval"):
            span = item["interval"]
            by_id = {event["id"]: event_time(event["at"]) for event in events}
            seconds = int((by_id[span["end"]].astimezone(timezone.utc) - by_id[span["start"]].astimezone(timezone.utc)).total_seconds())
            hours, remainder = divmod(seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            duration = " ".join(f"{value} {unit}" for value, unit in ((hours, "hr"), (minutes, "min"), (seconds, "sec")) if value)
            interval = f'<p class="timeline-interval"><strong>{duration}</strong><span>{esc(span["label"])}</span></p>'
        common_source = events[0]["source_url"] if len({event["source_url"] for event in events}) == 1 else None
        rendered = []
        incident = item.get("presentation") == "incident"
        publication = ""
        if incident:
            extra_class += " timeline-figure--incident"
        for event in events:
            when = event_time(event["at"])
            if isinstance(when, datetime):
                when = when.astimezone(display_zone)
            date_label = f"{calendar.month_abbr[when.month]} {when.day}, {when.year}"
            clock = f'<span class="timeline-clock">{when:%H:%M}{f":{when.second:02d}" if when.second else ""}</span>' if isinstance(when, datetime) else ""
            kind = event.get("event_type", "milestone")
            detail = f'<p>{esc(event["detail"])}</p>' if event.get("detail") else ""
            source = f'<a class="timeline-source" href="{esc(rebase(event["source_url"]))}">{esc(event.get("source_label", "Source"))}</a>' if show_sources and not common_source else ""
            if incident and event is events[-1] and kind == "report-publication":
                publication = f'<div class="timeline-publication" data-event-id="{esc(event["id"])}" data-event-type="{esc(kind)}"><span>{esc(event["label"])} · <time datetime="{esc(event["at"])}">{date_label}{clock}</time></span>{detail}{source}</div>'
                continue
            rendered.append(f'<li class="timeline-event" data-event-id="{esc(event["id"])}" data-event-type="{esc(kind)}"><time datetime="{esc(event["at"])}">{date_label}{clock}</time><div class="timeline-body"><span class="timeline-event-type">{esc(kind.replace("-", " ").capitalize())}</span><strong>{esc(event["label"])}</strong>{detail}{source}</div></li>')
        caption = esc(item.get("caption", ""))
        if show_sources and common_source:
            caption += f' <a href="{esc(rebase(common_source))}">{esc(events[0].get("source_label", "Source"))}</a>'
        caption = f'<figcaption>{caption}</figcaption>' if caption else ""
        return f'<figure class="timeline-figure {esc(extra_class)}" aria-labelledby="{esc(heading_id)}">{heading}{zone}{interval}<ol class="timeline-events">{"".join(rendered)}</ol>{publication}{caption}</figure>'

    def model_digest(module):
        if not module:
            return ""
        records = sorted(module["records"], key=lambda record: record["event_date"])
        start = calendar_date(module["coverage_start"], "coverage_start")
        reference = f'<p class="reference-roundup">Reference roundup · {calendar.month_name[start.month]} {start.year}</p>' if module.get("reference") else ""
        if module.get("presentation", "digest") == "timeline":
            events = [{"id": row["id"], "at": row["event_date"], "event_type": row["event_type"], "label": f'{row["provider"]} · {row["model"]}', "detail": f'{row["change"].rstrip(".")}. {row["status"]}. {row["access"]}.', "source_url": row["source_url"], "source_label": row.get("source_label", "Source")} for row in records]
            content = timeline({"title": module["title"], "events": events}, "model-releases", show_title=False, extra_class="model-release-timeline")
        else:
            rows = []
            for row in records:
                when = calendar_date(row["event_date"], "event_date")
                provider = f'<p>{esc(row["provider"])}</p>'
                if row.get("source_is_provider") is True and row.get("source_label", "").casefold() == f'{row["provider"]} announcement'.casefold():
                    provider = ""
                state = {"Available": "available", "Limited release": "restricted", "Verification required": "restricted"}.get(row["status"], "neutral")
                rows.append(f'<li class="release-entry" data-release-id="{esc(row["id"])}"><div class="release-date"><time datetime="{esc(row["event_date"])}">{calendar.month_abbr[when.month]} {when.day}</time><span>{esc(row["event_type"].capitalize())}</span></div><div class="release-identity"><h3>{esc(row["model"])}</h3>{provider}<a href="{esc(rebase(row["source_url"]))}" aria-label="{esc(row.get("source_label", "Source"))} for {esc(row["model"])}">{esc(row.get("source_label", "Source"))}</a></div><p class="release-change">{esc(row["change"])}</p><div class="release-access" data-access-state="{state}"><strong>{esc(row["status"])}</strong><p>{esc(row["access"])}</p></div></li>')
            content = '<div class="release-headings" aria-hidden="true"><span>Event date</span><span>Model / provider</span><span>Practical change</span><span>Status / access</span></div><ol class="release-list">' + "".join(rows) + '</ol>'
        context = f'<p class="digest-context">{esc(data["month"])} {esc(data["year"])}</p>'
        back = '<a class="back-to-contents" href="#issue-contents">In this issue</a>'
        return f'<section class="model-releases" id="model-releases" tabindex="-1" aria-labelledby="model-releases-title">{context}<h2 id="model-releases-title">{esc(module["title"])}</h2>{back}{reference}{content}</section>'

    def comparison(item, scope, show_sources=True):
        if not item:
            return ""
        heading_id = f"{scope}-comparison-title"
        heading = f'<p class="figure-title" id="{esc(heading_id)}">{esc(item["title"])}</p>'
        basis = f'<p class="comparison-basis">{esc(item["basis"])}</p>' if item.get("basis") else ""
        headers = "".join(f'<th scope="col">{esc(label)}</th>' for label in item["columns"])
        rows = []
        for row in item["rows"]:
            cells = f'<th scope="row">{esc(row[0])}</th>' + "".join(f'<td>{esc(cell)}</td>' for cell in row[1:])
            rows.append(f"<tr>{cells}</tr>")
        caption = esc(item.get("caption", ""))
        if show_sources and item.get("source_url"):
            caption += f' <a href="{esc(rebase(item["source_url"]))}">{esc(item.get("source_label", "Source"))}</a>'
        caption = f"<figcaption>{caption}</figcaption>" if caption else ""
        return f'<figure class="comparison-figure" aria-labelledby="{esc(heading_id)}">{heading}{basis}<div class="comparison-scroll" role="region" tabindex="0" aria-labelledby="{esc(heading_id)}"><table class="comparison-table" aria-labelledby="{esc(heading_id)}"><thead><tr>{headers}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>{caption}</figure>'

    def story_html(story):
        category = re.sub(r"[^a-z-]", "", story.get("category_key", "general"))
        date = f'<p class="story-date">{rich(story["date_html"])}</p>' if story.get("date_html") else ""
        back = '<a class="back-to-contents" href="#issue-contents">In this issue</a>'
        metadata = f'<div class="story-meta">{date}{back}</div>' if date else back
        show_sources = "links" not in story
        source = f'<p class="source">{rich(story["sources_html"])}</p>' if show_sources and story.get("sources_html") else ""
        related = f'<p class="related">{rich(story["related_html"])}</p>' if show_sources and story.get("related_html") else ""
        art = picture(story.get("figure")) if story.get("show_figure", True) else ""
        media_class = " has-art" if art else ""
        prose = paragraphs(story["paragraphs"]) + source + related
        chronology = timeline(story.get("timeline"), story["id"], show_sources)
        explanation = diagram(story.get("diagram"), story["id"], show_sources)
        comparison_table = comparison(story.get("comparison"), story["id"], show_sources)
        figures = metrics(story.get("metrics", []), story.get("metrics_label", f'{story["title"]}: key figures'), show_sources)
        after = f'<div class="story-followup">{paragraphs(story["after_content"])}</div>' if story.get("after_content") else ""
        video = ""
        if story.get("video"):
            v = story["video"]
            poster = (f'<img class="film-poster" src="{esc(rebase(v["poster"]))}" alt="" '
                      f'width="1280" height="720" loading="lazy" decoding="async">'
                      if v.get("poster") else "")
            video = (f'<figure class="story-film"><button type="button" class="film-play" hidden '
                     f'data-embed="{esc(v["src"])}" aria-label="Play discussion: {esc(v["title"])}">'
                     f'{poster}<span class="film-control"><span aria-hidden="true">▶</span> Play discussion</span></button>'
                     f'<figcaption><a href="{esc(v["url"])}">{esc(v["title"])}</a></figcaption></figure>')
        links = '<div class="story-links"><span class="source-label">Sources</span> ' + " ".join(f'<a href="{esc(rebase(link["url"]))}">{esc(link["label"])}</a>' for link in story["links"]) + '</div>' if story.get("links") else ""
        close = figures + video + links
        if ending := story.get("illustrated_ending"):
            metric = story["metrics"][0]
            sentence = rich(ending["sentence_html"]).replace("{value}", esc(metric["value"]))
            note = f'<p class="ending-note">{rich(metric["note"])}</p>' if metric.get("note") else ""
            citation = (f'<a class="metric-source" href="{esc(rebase(metric["source_url"]))}">{esc(metric.get("source_label", "Source"))}</a>'
                        if show_sources and metric.get("source_url") else "")
            artwork = (f'<img src="{esc(rebase(ending["src"]))}" alt="{esc(ending["alt"])}" '
                       'width="768" height="512" loading="lazy" decoding="async">')
            if screen_src := ending.get("screen_src"):
                artwork = f'<picture><source media="screen" srcset="{esc(rebase(screen_src))}">{artwork}</picture>'
            close = (f'{video}<footer class="story-ending"><div class="ending-panel">'
                     f'<div><p class="ending-sentence">{sentence}</p>{note}{citation}</div>'
                     f'{artwork}</div>{links}</footer>')
        return f'''<section class="story category-{category}" id="{esc(story["id"])}" tabindex="-1" aria-labelledby="{esc(story["heading_id"])}">
<header class="story-heading"><p class="eyebrow">{esc(story["category"])}</p><h2 id="{esc(story["heading_id"])}">{esc(story["title"])}</h2>{metadata}</header>
<div class="story-layout{media_class}"><div class="story-copy">{prose}</div>{art}</div>
{chronology}{explanation}{comparison_table}{after}{close}
</section>'''

    nav = []
    for item in data.get("navigation", []):
        rel = f' rel="{esc(item["rel"])}"' if item.get("rel") else ""
        nav.append(f'<a href="{esc(rebase(item["href"]))}"{rel}>{esc(item["label"])}</a>')
    pdf = data.get("current_pdf")
    if pdf:
        nav.append(f'<a href="{esc(rebase(pdf["href"]))}" download>{esc(pdf.get("label", "Download current PDF"))}</a>')
    topics = [
        f'<li class="category-{esc(category)}"><a href="#{esc(anchor)}">{esc(label)}</a></li>'
        for anchor, label, category in feature_topics(data, model_releases)
    ]
    if data.get("briefs"):
        topics.append('<li><a href="#briefs-title">In brief</a></li>')
    if data.get("takeaways") and data.get("show_takeaways", True):
        topics.append('<li><a href="#takeaways-title">Takeaways</a></li>')
    contents = '<nav class="issue-contents" id="issue-contents" tabindex="-1" aria-label="In this issue"><span>In this issue</span><ul>' + "".join(topics) + '</ul></nav>'
    takeaways = ""
    if data.get("takeaways") and data.get("show_takeaways", True):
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
    notes_section = f'<section class="reporting-notes" aria-labelledby="reporting-title"><h2 id="reporting-title">Sources and reporting notes</h2>{notes}</section>' if notes and data.get("show_reporting_notes", True) else ""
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
        "stylesheet":esc(Path(os.path.relpath(ROOT / "assets/newsletter.css", output.parent)).as_posix()) + "?v=14",
        "print_stylesheet":esc(Path(os.path.relpath(ROOT / "assets/newsletter-print.css", output.parent)).as_posix()) + "?v=11",
        "player_script": (f'<script defer src="{esc(rebase("../../assets/newsletter-video.js"))}"></script>'
                          if any(story.get("video") for story in data["stories"]) else ""),
        "draft_banner":'<aside class="draft-banner">Production rehearsal · Sample content · Not a published issue</aside>' if draft else "",
        "archive_url":esc(rebase("../../")), "issue":esc(data["issue"]), "month":esc(data["month"]), "year":esc(data["year"]),
        "title_html":rich(data.get("title_html", esc(data["title"]))), "deck":esc(data["deck"]), "cover":picture(data.get("cover"), cover=True),
        "navigation":"\n".join(nav), "contents":contents, "intro_class":"" if data.get("show_intro_on_web", True) else " issue-intro--print-only", "intro":paragraphs(data["intro"]), "stories":"\n".join(story_html(s) for s in data["stories"]),
        "model_releases":model_digest(model_releases), "briefs":briefs, "takeaways":takeaways, "reporting_notes":notes_section,
        "footer":f'<footer class="shell footer"><strong>Common DevOps</strong><a href="{esc(rebase("../../"))}">Newsletter archive</a><a href="#top">Back to top ↑</a></footer>' if data.get("show_footer", True) else "",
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
