#!/usr/bin/env python3
"""Export the maintained issue HTML to PDF and a reusable sharing image.

Requires Playwright and its Chromium browser. The script owns an isolated local
HTTP server, loads only repository assets, and never changes the published HTML.
The output report records source hashes and automated checks; visual inspection
of every exported PDF page and the preview remains a release gate.
"""
from __future__ import annotations

import argparse
import base64
import calendar
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import partial
import hashlib
import html
import io
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
from string import Template
import threading
from urllib.parse import quote, unquote, urlsplit, urlunsplit

from build_issue import render_issue, validate, validate_draft_destination

ROOT = Path(__file__).resolve().parents[1]
PRINT_CSS = ROOT / "assets/newsletter-print.css"
SHARE_TEMPLATE = ROOT / "templates/share.html"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def label(path):
    path = Path(path).resolve()
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else str(path)


def local_asset(issue, src):
    parts = urlsplit(src)
    if parts.scheme or parts.netloc or parts.path.startswith("/"):
        raise ValueError(f"Export artwork must use a relative repository path: {src}")
    path = (ROOT / "reports" / issue / unquote(parts.path)).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError(f"Missing local export asset: {src}")
    return path


def share_html(data, promotion=None):
    """A self-contained preview with the exact issue title and local artwork."""
    esc = lambda value: html.escape(str(value), quote=True)
    promotion = promotion or {}
    cover = promotion.get("art", data.get("cover"))
    if promotion.get("models"):
        records = promotion["models"]
        rows = "".join(f'<li>{esc(row["model"])}<span>{esc(row["provider"])} · {calendar.month_abbr[int(row["event_date"][5:7])]} {int(row["event_date"][-2:])}</span></li>' for row in records)
        art = f'<div class="art model-art"><ol>{rows}</ol></div>'
    elif cover:
        path = local_asset(data["issue"], cover["src"])
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        if not mime.startswith("image/"):
            raise ValueError(f"Cover is not an image: {path}")
        image = f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"
        art = f'<figure class="art {"art--landscape" if promotion else ""}"><img src="{image}" alt="{esc(cover["alt"])}"></figure>'
    else:
        art = '<div class="art art-empty" aria-hidden="true">Common DevOps</div>'
    destination = data["canonical"] + promotion.get("anchor", "")
    public = urlsplit(destination)
    display_url = public.netloc + public.path.rstrip("/") + ("#" + public.fragment if public.fragment else "")
    return Template(SHARE_TEMPLATE.read_text(encoding="utf-8")).substitute(
        title=esc(promotion.get("title", data["title"])),
        issue_label=esc(f'{data["month"]} {data["year"]}'),
        subtitle=esc(promotion.get("subtitle", data.get("share_subtitle", data["description"]))),
        canonical=esc(destination),
        display_url=esc(display_url),
        art=art,
    )


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, _format, *args):
        pass


@contextmanager
def server():
    handler = partial(QuietHandler, directory=str(ROOT))
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_port}"
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(timeout=5)


def source_files(source, page, data):
    files = {source, page, PRINT_CSS, SHARE_TEMPLATE, ROOT / "assets/newsletter.css", ROOT / "templates/issue.html", ROOT / "scripts/build_issue.py", Path(__file__).resolve()}
    if any(story.get("diagram") for story in data["stories"]):
        files.add(ROOT / "assets/icons/workflow-arrow.svg")
    if any(story.get("video") for story in data["stories"]):
        files.add(ROOT / "assets/newsletter-video.js")
    for story in data["stories"]:
        if poster := (story.get("video") or {}).get("poster"):
            files.add(local_asset(data["issue"], poster))
    reference_issue = data.get("model_releases", {}).get("source_issue")
    if reference_issue:
        files.add(ROOT / "content/issues" / f"{reference_issue}.json")
    images = [data.get("cover")] + [story.get(key) for story in data["stories"]
                                   for key in ("figure", "illustrated_ending")]
    for image in images:
        if image:
            for key in ("src", "mobile_src", "screen_src"):
                if image.get(key):
                    files.add(local_asset(data["issue"], image[key]))
            for variant in image.get("web_sources", []):
                files.add(local_asset(data["issue"], variant["src"]))
    return {label(path): digest(path) for path in sorted(files)}


def correct_bookmark_spacing(pdf_bytes, headings):
    """Recover spaces lost at Chromium line wraps without rebuilding destinations."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import NameObject, TextStringObject

    by_letters = {}
    for heading in headings:
        title = " ".join(heading.split())
        by_letters.setdefault("".join(title.split()), set()).add(title)

    writer = PdfWriter(PdfReader(io.BytesIO(pdf_bytes)), incremental=True)
    outline = writer.root_object.get("/Outlines")
    changed = []

    def visit(reference):
        while reference:
            node = reference.get_object()
            original = str(node["/Title"])
            matches = by_letters.get("".join(original.split()), set())
            if len(matches) == 1 and original not in matches:
                title = next(iter(matches))
                node[NameObject("/Title")] = TextStringObject(title)
                changed.append(title)
            visit(node.get("/First"))
            reference = node.get("/Next")

    if outline:
        visit(outline.get_object().get("/First"))
    if not changed:
        return pdf_bytes, changed
    result = io.BytesIO()
    writer.write(result)
    return result.getvalue(), changed


def pdf_checks(path):
    """Read PDF structure when pypdf is available; this is not a visual review."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return {"available": False, "reason": "Install pypdf for page, text, and link inspection."}
    reader = PdfReader(path)
    links, blank_pages = [], []
    for index, page in enumerate(reader.pages, start=1):
        if not (page.extract_text() or "").strip():
            blank_pages.append(index)
        for ref in page.get("/Annots", []):
            annot = ref.get_object()
            action = annot.get("/A")
            if action and action.get("/URI"):
                links.append(str(action["/URI"]))
    local_links = [value for value in links if urlsplit(value).hostname in {"127.0.0.1", "localhost"}]
    if local_links:
        raise ValueError("PDF contains local preview URLs instead of canonical links")
    if blank_pages:
        raise ValueError(f"PDF contains pages without extracted text: {blank_pages}")
    return {"available": True, "pages": len(reader.pages), "link_count": len(links), "local_preview_links": len(local_links), "blank_text_pages": blank_pages}


def export(source, output, page_path=None, browser_executable=None):
    source = Path(source).resolve()
    data = json.loads(source.read_text(encoding="utf-8"))
    validate(data)
    page_path = Path(page_path or ROOT / "reports" / data["issue"] / "index.html").resolve()
    output = Path(output).resolve()
    validate_draft_destination(data, page_path, "Rehearsal HTML")
    validate_draft_destination(data, output, "Rehearsal exports")
    if not page_path.is_relative_to(ROOT):
        raise ValueError("--page must be inside the repository for local asset resolution")
    if not page_path.is_file():
        raise ValueError(f"Generate the issue HTML before exporting: {page_path}")
    if page_path.read_text(encoding="utf-8") != render_issue(data, page_path):
        raise ValueError("Issue HTML differs from its JSON/template. Run scripts/build_issue.py before exporting.")
    from playwright.sync_api import sync_playwright

    output.mkdir(parents=True, exist_ok=True)
    files_before = source_files(source, page_path, data)
    promotions = {}
    stories = {story["id"]: story for story in data["stories"]}
    for spec in data.get("promotions", []):
        if spec.get("story_id"):
            story = stories[spec["story_id"]]
            promotions[spec["id"]] = {"title": story["title"], "subtitle": spec["subtitle"], "art": story["figure"], "anchor": "#" + story["id"]}
        else:
            module = data["model_releases"]
            promotions[spec["id"]] = {"title": module["title"], "subtitle": spec["subtitle"], "models": module["records"], "anchor": "#model-releases"}
    preview_html = share_html(data)
    (output / "share.html").write_text(preview_html, encoding="utf-8")
    report = {
        "schema_version": 1,
        "issue": data["issue"],
        "status": data.get("status", "draft"),
        "canonical": data["canonical"],
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_sha256": files_before,
        "visual_review": "pending: inspect every PDF page and share.png before release",
        "external_resources": "blocked during export; system-font fallbacks used",
    }
    public = urlsplit(data["canonical"])
    marker = f'/reports/{data["issue"]}/'
    if not public.path.endswith(marker):
        raise ValueError("canonical must end in /reports/YYYY-MM/ to resolve repository links")
    project_base = urlunsplit((public.scheme, public.netloc, public.path[:-len(marker)] + "/", "", ""))

    with server() as origin, sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, executable_path=browser_executable, args=["--disable-gpu"])
        report["browser_version"] = browser.version
        context = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1)

        def local_only(route):
            url = route.request.url
            if url.startswith(origin + "/") or url.startswith("data:"):
                route.continue_()
            else:
                route.abort()

        context.route("**/*", local_only)
        page = context.new_page()
        path = quote(page_path.relative_to(ROOT).as_posix())
        response = page.goto(f"{origin}/{path}", wait_until="load")
        if not response or response.status != 200:
            raise ValueError(f"Could not load the generated issue: {page_path}")
        page.emulate_media(media="print")
        report["page_preparation"] = page.evaluate("""({canonical, projectBase, origin}) => {
            // Explicitly remove screen derivatives before printing: Chromium can
            // retain a cached picture candidate across media changes.
            document.querySelectorAll('picture source[media="screen"]').forEach(node => node.remove());
            document.querySelectorAll('details').forEach(node => { node.open = true; });
            document.querySelectorAll('img').forEach(img => { img.loading = 'eager'; });
            let rebased = 0;
            for (const anchor of document.querySelectorAll('a[href]')) {
                const raw = anchor.getAttribute('href');
                if (!raw) continue;
                const resolved = new URL(raw, location.href);
                if (resolved.origin !== origin) continue;
                let target;
                if (raw.startsWith('#') || resolved.pathname === location.pathname) {
                    target = new URL(canonical);
                    target.search = resolved.search; target.hash = resolved.hash;
                } else if (raw.startsWith('/')) {
                    target = new URL(raw, new URL(canonical).origin);
                } else {
                    target = new URL(resolved.pathname.replace(/^\\//, '') + resolved.search + resolved.hash, projectBase);
                }
                anchor.href = target.href; anchor.removeAttribute('download'); rebased++;
            }
            return {expanded_details: document.querySelectorAll('details[open]').length, canonicalized_links: rebased};
        }""", {"canonical": data["canonical"], "projectBase": project_base, "origin": origin})
        page.wait_for_function("Array.from(document.images).every(image => image.complete)", timeout=15000)
        missing_images = page.evaluate("Array.from(document.images).filter(image => !image.naturalWidth).map(image => image.getAttribute('src'))")
        if missing_images:
            raise ValueError(f"Images failed to load: {missing_images}")
        page.evaluate("() => Promise.all(Array.from(document.images, img => img.decode()))")
        report["print_images"] = page.evaluate("Array.from(document.images, img => ({src:img.getAttribute('src'), selected:new URL(img.currentSrc).pathname.split('/').pop(), width:img.naturalWidth, height:img.naturalHeight}))")
        if any(image["selected"] != Path(image["src"]).name for image in report["print_images"] if image["src"] not in {data.get("cover", {}).get("src")}):
            raise ValueError("Print must use original story artwork, not a screen derivative")
        page.evaluate("document.fonts.ready")
        headings = page.locator("h1:visible,h2:visible,h3:visible,h4:visible,h5:visible,h6:visible").all_text_contents()
        pdf_bytes = page.pdf(
            print_background=True, prefer_css_page_size=True,
            tagged=True, outline=True, display_header_footer=True,
            header_template="<span></span>",
            footer_template=f'<div style="font:8px Arial,sans-serif;color:#4b5563;width:100%;padding:0 15mm;display:flex;justify-content:space-between"><span>Common DevOps | {html.escape(data["month"])} {html.escape(str(data["year"]))}</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
        )
        pdf_bytes, report["corrected_bookmarks"] = correct_bookmark_spacing(pdf_bytes, headings)
        (output / "issue.pdf").write_bytes(pdf_bytes)

        report["promotions"] = {}
        for key, promotion in [("issue", None), *promotions.items()]:
            preview_html = share_html(data, promotion)
            name = "share" if key == "issue" else "share-" + key
            share = context.new_page()
            share.set_viewport_size({"width": 1200, "height": 630})
            share.set_content(preview_html, wait_until="load")
            share.wait_for_function("Array.from(document.images).every(image => image.complete && image.naturalWidth > 0)", timeout=15000)
            share.evaluate("document.fonts.ready")
            layout = share.evaluate("""() => {
                const copy = document.querySelector('.copy');
                const headline = document.querySelector('h1');
                const destination = document.querySelector('.destination');
                let size = 56;
                while (size > 40 && (copy.scrollHeight > copy.clientHeight || destination.getBoundingClientRect().bottom > 607)) {
                    size -= 1; headline.style.fontSize = size + 'px';
                }
                const nodes = Array.from(copy.children);
                return {
                    width: innerWidth, height: innerHeight, headline_font_px: size,
                    art_overflow: document.querySelector('.art').scrollHeight > document.querySelector('.art').clientHeight,
                    overflow: copy.scrollHeight > copy.clientHeight || nodes.some(node => node.getBoundingClientRect().right > copy.getBoundingClientRect().right),
                    bottom: destination.getBoundingClientRect().bottom,
                    headline: headline.textContent
                };
            }""")
            if layout["overflow"] or layout["art_overflow"] or layout["bottom"] > 630:
                raise ValueError("Share preview text exceeds its 1200x630 canvas; shorten the subtitle or adjust the shared template")
            (output / f"{name}.html").write_text(share.content(), encoding="utf-8")
            share.evaluate("() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
            share.screenshot(path=str(output / f"{name}.png"), full_page=False, animations="disabled")
            report["promotions"][key] = {"destination": data["canonical"] + (promotion or {}).get("anchor", ""), "image": f"{name}.png", "layout": layout}
            if key == "issue": report["share_layout"] = layout
            # Derive the thumbnail from exactly the reviewed full-size pixels.
            # Browser viewport resizes can capture stale compositor strips.
            from PIL import Image
            with Image.open(output / f"{name}.png") as raster:
                raster.resize((300, 158), Image.Resampling.LANCZOS).save(output / f"{name}-thumbnail.png")
            share.close()
        context.close()
        browser.close()

    if files_before != source_files(source, page_path, data):
        raise ValueError("Source files changed during export; rebuild and rerun to capture one consistent revision")
    report["pdf_structure"] = pdf_checks(output / "issue.pdf")
    report["artifacts"] = {name: {"bytes": (output / name).stat().st_size, "sha256": digest(output / name)} for name in ["issue.pdf"] + [f"{base}{suffix}" for base in ["share"] + ["share-" + key for key in promotions] for suffix in (".png", ".html", "-thumbnail.png")]}
    (output / "export-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Issue JSON, for example content/issues/2026-11.json")
    parser.add_argument("--output-dir", required=True, type=Path, help="Artifact directory, for example tmp/exports/2026-11")
    parser.add_argument("--page", type=Path, help="Generated rehearsal HTML inside the repository")
    parser.add_argument("--browser-executable", type=Path, help="Use an already installed Chromium executable")
    args = parser.parse_args()
    try:
        report = export(args.source, args.output_dir, args.page, str(args.browser_executable) if args.browser_executable else None)
    except (ValueError, OSError, ImportError) as exc:
        parser.exit(1, f"Export failed: {exc}\n")
    print(json.dumps({"issue": report["issue"], "output_dir": str(args.output_dir), "pdf": report["pdf_structure"], "visual_review": report["visual_review"]}, indent=2))


if __name__ == "__main__":
    main()
