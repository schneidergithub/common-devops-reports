#!/usr/bin/env python3
"""Run focused, isolated Chromium reading checks and capture review images.

Install with `python -m pip install playwright` and
`python -m playwright install --with-deps chromium`. This starts a temporary
local server and browser; it never attaches to an existing browser session.
The JSON results and screenshots support visual review, not a claim of full
WCAG conformance or a user study.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from functools import partial
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading
import time

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
WIDTHS = [320, 375, 768, 1280]
DEFAULT_PAGES = [f"reports/2026-{month}/index.html" for month in ["11", "10", "09"]]


@contextmanager
def local_server(root):
    class Handler(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            # Match GitHub Pages' project path for absolute publication links.
            if self.path.startswith("/common-devops-reports/"):
                self.path = self.path[len("/common-devops-reports"):]
            return super().do_GET()

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(root)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


READING_CHECK = r"""() => {
  const describe = el => ({tag:el.tagName.toLowerCase(),id:el.id,
    text:(el.innerText || el.getAttribute('alt') || '').trim().slice(0,100)});
  const visible = el => {
    const s=getComputedStyle(el),r=el.getBoundingClientRect();
    return s.display!=='none' && s.visibility!=='hidden' && r.width>0 && r.height>0;
  };
  const overflows=Array.from(document.body.querySelectorAll('*')).filter(el=>{
    if(!visible(el)) return false;
    if(el.closest('.sr-only,.skip:not(:focus),.skip-link:not(:focus)')) return false;
    // A deliberately scrollable data table is an independent viewport.
    let ancestor=el.parentElement;
    while(ancestor && ancestor!==document.body){
      if(['auto','scroll'].includes(getComputedStyle(ancestor).overflowX)) return false;
      ancestor=ancestor.parentElement;
    }
    const r=el.getBoundingClientRect();
    return r.right>innerWidth+1 || r.left< -1;
  }).map(describe).slice(0,30);
  const missingImages=Array.from(document.images).filter(i=>!i.complete || i.naturalWidth===0)
    .map(i=>({src:i.getAttribute('src'),alt:i.alt}));
  const headings=Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6'))
    .map(el=>({level:Number(el.tagName.slice(1)),text:el.textContent.trim()}));
  return {viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,
    horizontalOverflow:document.documentElement.scrollWidth>innerWidth+1,
    overflowingElements:overflows,missingImages,headings,
    bodyFont:getComputedStyle(document.body).fontFamily,
    bodyFontSize:getComputedStyle(document.body).fontSize};
}"""


# Uses the colors actually applied to text nodes. Background images and
# opacity/filter compositions are flagged for manual inspection instead of
# silently assigning a misleading ratio.
CONTRAST_CHECK = r"""() => {
  const rgba = str => {
    const m=str.match(/rgba?\(([^)]+)\)/);
    if(!m) return null;
    const v=m[1].split(/[\s,\/]+/).filter(Boolean).map(Number);
    return [v[0],v[1],v[2],v.length>3?v[3]:1];
  };
  const over = (fg,bg) => {
    const a=fg[3]+bg[3]*(1-fg[3]);
    return a ? [0,1,2].map(i=>(fg[i]*fg[3]+bg[i]*bg[3]*(1-fg[3]))/a).concat(a) : [255,255,255,0];
  };
  const luminance = c => c.slice(0,3).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4;})
    .reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
  const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  const pairs=new Map(),manual=[]; let node;
  while(node=walker.nextNode()){
    if(!node.textContent.trim()) continue;
    const el=node.parentElement;
    if(!el || el.closest('script,style,noscript,svg,.sr-only')) continue;
    const s=getComputedStyle(el),r=el.getBoundingClientRect();
    if(s.display==='none'||s.visibility==='hidden'||!r.width||!r.height) continue;
    const ancestors=[]; let current=el;
    while(current){ancestors.unshift(current);current=current.parentElement;}
    if(ancestors.some(a=>getComputedStyle(a).display==='none')) continue;
    const complex=ancestors.some(a=>{const z=getComputedStyle(a);return z.backgroundImage!=='none'||Number(z.opacity)<1||z.filter!=='none';});
    if(complex){manual.push({text:node.textContent.trim().slice(0,80),reason:'background image, opacity or filter'});continue;}
    let bg=[255,255,255,1];
    for(const a of ancestors){const c=rgba(getComputedStyle(a).backgroundColor);if(c) bg=over(c,bg);}
    const fg=rgba(s.color);if(!fg)continue;
    const ink=over(fg,bg),l1=luminance(ink),l2=luminance(bg);
    const ratio=(Math.max(l1,l2)+.05)/(Math.min(l1,l2)+.05);
    const size=parseFloat(s.fontSize),weight=parseInt(s.fontWeight)||400;
    const minimum=size>=24||(size>=18.6666667&&weight>=700)?3:4.5;
    const key=JSON.stringify([s.color,bg,minimum]);
    if(!pairs.has(key)) pairs.set(key,{foreground:s.color,background:bg.slice(0,3),minimum,
      ratio:Number(ratio.toFixed(4)),passes:ratio>=minimum,sample:node.textContent.trim().slice(0,90)});
  }
  return {pairs:Array.from(pairs.values()),manualReview:manual.slice(0,20)};
}"""


def load_page(page, url):
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_function("document.readyState !== 'loading'")
    try:
        page.evaluate("() => Promise.race([document.fonts.ready, new Promise(r=>setTimeout(r,4000))])")
    except Exception:
        pass
    for image in page.locator("img").all():
        image.scroll_into_view_if_needed()
        try:
            image.evaluate("img => img.complete ? true : new Promise(resolve => {img.addEventListener('load',()=>resolve(true),{once:true});img.addEventListener('error',()=>resolve(false),{once:true});setTimeout(()=>resolve(false),5000)})")
        except Exception:
            pass
    page.evaluate("window.scrollTo(0,0)")


def keyboard_check(page, url):
    load_page(page, url)
    samples = []
    # Real Tab input from a fresh document; includes the skip link and main nav.
    for _ in range(8):
        page.keyboard.press("Tab")
        samples.append(page.evaluate("""() => {const e=document.activeElement,s=getComputedStyle(e),r=e.getBoundingClientRect();return {tag:e.tagName,text:(e.textContent||'').trim().slice(0,80),href:e.getAttribute('href'),focusVisible:e.matches(':focus-visible'),outlineStyle:s.outlineStyle,outlineWidth:s.outlineWidth,outlineColor:s.outlineColor,inViewport:r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth};}"""))
    failures = [s for s in samples if s["tag"] in {"A", "BUTTON", "SUMMARY", "INPUT", "SELECT"}
                and (not s["focusVisible"] or s["outlineStyle"] == "none"
                     or float(s["outlineWidth"].removesuffix("px")) < 1)]
    # Exercise native disclosure semantics using keyboard activation.
    disclosures = []
    for summary in page.locator("summary").all():
        summary.focus()
        before = summary.evaluate("e=>e.parentElement.open")
        summary.press("Enter")
        after = summary.evaluate("e=>e.parentElement.open")
        disclosures.append({"text": summary.inner_text(), "toggled": before != after})
    return {"tab_samples": samples, "focus_failures": failures, "disclosures": disclosures,
            "passed": not failures and all(x["toggled"] for x in disclosures)}


def download_checks(page, base_url):
    results = []
    for link in page.locator("a[download]").all():
        href = link.get_attribute("href")
        url = link.evaluate("a=>a.href")
        if not url.startswith(base_url):
            continue
        try:
            with page.expect_download(timeout=15000) as pending:
                link.click()
            download = pending.value
            file_path = download.path()
            data = Path(file_path).read_bytes()
            results.append({"href": href, "filename": download.suggested_filename,
                            "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                            "passed": bool(data)})
        except Exception as exc:
            results.append({"href": href, "passed": False, "error": str(exc)[:300]})
    return results


def run(root, pages, output, browser_executable=None):
    output.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    result = {"scope": "Focused newsletter acceptance checks, not a full accessibility audit",
              "widths": WIDTHS, "pages": [], "passed": True}
    with local_server(root) as base, sync_playwright() as playwright:
        options = {"headless": True}
        if browser_executable:
            options["executable_path"] = browser_executable
        browser = playwright.chromium.launch(**options)
        result["browser_version"] = browser.version
        for relative in pages:
            slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", relative.removesuffix("/index.html"))
            record = {"path": relative, "viewports": [], "screenshots": []}
            url = f"{base}/{relative}"
            for width in WIDTHS:
                context = browser.new_context(viewport={"width": width, "height": 900},
                                              reduced_motion="reduce", accept_downloads=True)
                page = context.new_page()
                page.set_default_timeout(15000)
                load_page(page, url)
                reading = page.evaluate(READING_CHECK)
                reading["passed"] = not reading["horizontalOverflow"] and not reading["missingImages"]
                record["viewports"].append(reading)
                image_path = output / f"{slug}-{width}.png"
                page.screenshot(path=str(image_path), full_page=True)
                record["screenshots"].append(str(image_path))
                if width == 1280:
                    record["contrast"] = page.evaluate(CONTRAST_CHECK)
                    record["keyboard"] = keyboard_check(page, url)
                    focus_path = output / f"{slug}-focus.png"
                    page.screenshot(path=str(focus_path))
                    record["screenshots"].append(str(focus_path))
                    # Open details so any download links inside are reachable.
                    for summary in page.locator("details:not([open]) > summary").all():
                        summary.click()
                    record["downloads"] = download_checks(page, base)
                context.close()

            # Freeze computed text sizes before doubling; this exercises the
            # authored layout under text enlargement, without doubling sizes
            # repeatedly through inherited styles.
            context = browser.new_context(viewport={"width": 375, "height": 900}, reduced_motion="reduce")
            page = context.new_page()
            load_page(page, url)
            page.evaluate("""() => {const sizes=Array.from(document.querySelectorAll('body,body *')).map(e=>[e,parseFloat(getComputedStyle(e).fontSize)]);for(const [e,size] of sizes){if(!e.closest('svg'))e.style.setProperty('font-size',`${size*2}px`,'important');}}""")
            text_check = page.evaluate(READING_CHECK)
            text_check["method"] = "Every element's pre-enlargement computed font size doubled in an isolated test document"
            text_check["passed"] = not text_check["horizontalOverflow"] and not text_check["missingImages"]
            record["text_200_percent"] = text_check
            enlarged_path = output / f"{slug}-text-200.png"
            page.screenshot(path=str(enlarged_path), full_page=True)
            record["screenshots"].append(str(enlarged_path))
            context.close()
            record["passed"] = (all(v["passed"] for v in record["viewports"])
                                and record["keyboard"]["passed"]
                                and text_check["passed"]
                                and all(p["passes"] for p in record["contrast"]["pairs"])
                                and all(d["passed"] for d in record["downloads"]))
            result["pages"].append(record)
            result["passed"] = result["passed"] and record["passed"]
        browser.close()
    result["elapsed_seconds"] = round(time.monotonic() - started, 2)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "tmp/qa")
    parser.add_argument("--page", action="append", help="Path relative to root; repeat to select pages")
    parser.add_argument("--browser-executable", help="Optional installed Chromium executable")
    args = parser.parse_args()
    try:
        result = run(args.root.resolve(), args.page or DEFAULT_PAGES,
                     args.output_dir.resolve(), args.browser_executable)
    except Exception as exc:
        result = {"passed": False, "runner_error": str(exc),
                  "note": "No successful browser check is implied by this runner failure."}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "browser-results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
