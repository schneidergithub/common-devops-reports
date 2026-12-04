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

from build_archive import listings


ROOT = Path(__file__).resolve().parents[1]
WIDTHS = [320, 375, 640, 768, 960, 1280, 1440, 1920, 2560]


def published_pages(root):
    return ["index.html", "reports/index.html"] + [
        f'reports/{entry["issue"]}/index.html' for entry in listings(root)
    ]

# Deliberately independent of content JSON: removing an approved image from the
# source must not silently redefine a passing visual contract. New artwork or
# optimized derivatives require a reviewed update to this explicit contract.
NOVEMBER_IMAGES = {
    "ending-pull-request-open-to-merge-green-checks-screen.webp": "fa8bbafbc4199917ed580235ab55be89983a186a1401464acfe953918df3ec89",
    "ending-update-reaching-customer-servers.webp": "d61ad2fb9c1951fbea1542ce6fc7105f9d54d6db8d5b281058d545abff23f6fe",
    "ending-north-american-gateway-interruption.webp": "1cee7f4019aa55a0b3b79b62975b640d39e62b5764209d36648ceaedfe96c4a3",
    "ending-pull-request-open-to-merge-green-checks.webp": "e48e0fdee78ccf1c0e16820f243d551a4bda579b8f0fdcf13956e51738a821a4",
    "terminal-bench-discussion-poster.jpg": "97bc9974c8ccf16e8ee5cfbaa0c69959f79a5a0bf65cdfcd283f91527e101142",
    "fake-update-cover.jpg": "1fc8d6e07dd9d5ff1a9e26395709671ee960ea82995ab02a89229960cebd4122",
    "fake-update-phone.jpg": "ad3b3ddac27e4b9331d69f867f106b311c9349e6dc12ff18e7301fce36f42500",
    "outage-global-color-icons.jpg": "5eaca9a62da4ae85702b8aa961d61268d6959b4ce90cef5944862443633f59be",
    "terminal-bench-science-book-of-criticisms.jpg": "fd4275b986bf650695c8fe4e212e5ad0bee47dfb28fad072cb2205b95e8195d0",
}
# Reviewed same-composition responsive derivatives; originals above remain protected.
NOVEMBER_IMAGES.update({'outage-global-color-icons-640.webp': 'a04c091038d514c587e7ae32a41eb4af353cf5ab3bc843ee6363afa80e96847b', 'outage-global-color-icons-960.webp': 'c2f4e0fb887a6dc3760a4ff09f2b4c539af717ad435e554f14899b78a23f7299', 'outage-global-color-icons-1200.webp': '4c09144201b635097b87832d04af9eb768aa49404918558a8f1d12c3ac752578', 'terminal-bench-science-book-of-criticisms-640.webp': 'a36bd66047bed1db42117a70374f21b8f3b3970ab661d2f2235c1ba28d8b455f', 'terminal-bench-science-book-of-criticisms-960.webp': '75491739fd57cdaa1b96187c210b890342762ef95bb1458ab0ba85a41c23fb2d', 'terminal-bench-science-book-of-criticisms-1536.webp': 'd6480f6f3cb62d96dd7587c51b94e297877d04091a03f580e70de03c7c0e3f62'})
NOVEMBER_RELEASE_IDS = ["gpt-6-cyber", "claude-fable-5-2", "claude-mythos-5-2", "gpt-6-2-astra", "gpt-6-2-sol"]


def november_source_contract(root):
    data = json.loads((root / "content/issues/2026-11.json").read_text())
    errors = []
    for name, expected in NOVEMBER_IMAGES.items():
        path = root / "reports/2026-11/assets" / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            errors.append(f"Approved illustration changed or missing: {name}")
    records = data["model_releases"]["records"]
    if [item["id"] for item in records] != NOVEMBER_RELEASE_IDS:
        errors.append("November must retain all five approved model-release records")
    return data, errors


VISUAL_CONTRACT = r"""({data, media}) => {
  const errors=[], images=[], categories=[], models=[];
  const check=(ok,message)=>{if(!ok)errors.push(message);};
  const visible=el=>{
    if(!el)return false;
    const r=el.getBoundingClientRect();
    if(r.width<1||r.height<1)return false;
    for(let n=el;n;n=n.parentElement){const s=getComputedStyle(n);
      if(s.display==='none'||s.visibility!=='visible'||Number(s.opacity)===0||s.contentVisibility==='hidden')return false;}
    return true;
  };
  const norm=value=>(value||'').replace(/\s+/g,' ').trim();
  check(!document.querySelector('#story-2 .story-art,#terminal-bench-science .story-art,.story-layout.has-art'),
        'Retired body artwork or an empty art column returned');
  const imageContracts=[
    ['#story-5 .ending-panel img','ending-update-reaching-customer-servers.webp',['ending-update-reaching-customer-servers.webp']],
    ['#story-2 .ending-panel img','ending-north-american-gateway-interruption.webp',['ending-north-american-gateway-interruption.webp']],
    ['#terminal-bench-science .ending-panel img','ending-pull-request-open-to-merge-green-checks.webp',['ending-pull-request-open-to-merge-green-checks.webp','ending-pull-request-open-to-merge-green-checks-screen.webp']],
    ['.cover-art img','fake-update-cover.jpg',['fake-update-cover.jpg','fake-update-phone.jpg']],
  ];
  for(const [selector,original,allowed] of imageContracts){
    const nodes=document.querySelectorAll(selector),img=nodes[0];
    check(nodes.length===1,`Exactly one approved image required: ${selector}`);
    if(!img)continue;
    const src=new URL(img.src).pathname.split('/').pop();
    const selected=img.currentSrc?new URL(img.currentSrc).pathname.split('/').pop():'';
    const rect=img.getBoundingClientRect();
    const usable=visible(img)&&rect.width>=48&&rect.height>=48&&img.complete&&img.naturalWidth>0;
    check(src===original&&allowed.includes(selected),`Approved image replaced: ${selector}`);
    check(usable,`Approved image hidden, missing or too small: ${selector}`);
    for(let n=img;n;n=n.parentElement)check(getComputedStyle(n).filter==='none',`Image filter requires review: ${selector}`);
    images.push({selector,src,currentSrc:selected,visible:usable,width:rect.width,height:rect.height});
  }
  const poster = document.querySelector('.story-film .film-play img.film-poster');
  check(poster?.getAttribute('src') === 'assets/terminal-bench-discussion-poster.jpg',
        'The research video must retain its locally hosted original thumbnail');
  const steps = [...document.querySelectorAll('.workflow-node')];
  check(steps.length === 7 && !document.querySelector('.workflow svg, .workflow-loop, .workflow-connector') &&
        steps.every(node => getComputedStyle(node, '::after').content === 'none'),
        'Published workflows must use numbered steps without arrows');
  check(visible(document.querySelector('.workflow-return-summary')), 'Missing feedback explanation');
  if (media === 'screen') {
    for (const node of steps) {
      const number = getComputedStyle(node, '::before');
      check(number.content.includes('counter(step)') && number.display !== 'none' &&
            getComputedStyle(node).backgroundColor !== 'rgba(0, 0, 0, 0)',
            'Workflow needs a numbered panel for every step');
    }
    for (const list of document.querySelectorAll('.workflow-steps')) {
      const nodes = [...list.children];
      const horizontal = matchMedia('(width > 56.25rem)').matches;
      const first = nodes[0].querySelector('.workflow-description').getBoundingClientRect();
      for (const [i, node] of nodes.slice(1).entries()) {
        const previous = nodes[i].getBoundingClientRect();
        const current = node.getBoundingClientRect();
        const copy = node.querySelector('.workflow-description').getBoundingClientRect();
        check(horizontal ? current.left >= previous.right && Math.abs(copy.top - first.top) < 1
                         : current.top >= previous.bottom && Math.abs(current.left - previous.left) < 1,
              'Numbered panels must follow reading order and align');
      }
    }
    const closure = document.querySelector('.timeline-figure--incident [data-event-type="closure"]:last-child');
    const marker = closure && getComputedStyle(closure, '::before');
    const diameter = parseFloat(getComputedStyle(document.documentElement).fontSize) / 2;
    check(marker && marker.content === '""' && marker.display !== 'none' &&
          marker.backgroundColor === 'rgb(33, 99, 63)' && marker.backgroundImage === 'none' &&
          marker.borderRadius === '50%' && marker.borderStyle === 'none' && marker.transform === 'none' &&
          parseFloat(marker.width) === diameter && parseFloat(marker.height) === diameter,
          'Incident closure must have a solid green circle');
    if (matchMedia('(width < 64rem)').matches) {
      if (closure) {
        const rail = getComputedStyle(closure, '::after');
        const border = parseFloat(getComputedStyle(closure).borderInlineStartWidth);
        const railCenter = parseFloat(rail.insetInlineStart) + border / 2;
        const markerCenter = parseFloat(marker.insetInlineStart) + diameter / 2;
        check(rail.content !== 'none' && rail.borderInlineStartStyle === 'solid' &&
              parseFloat(rail.borderInlineStartWidth) === border && parseFloat(rail.insetInlineStart) === -border &&
              parseFloat(rail.top) === 0 && Math.abs(railCenter - markerCenter) < 0.5 &&
              Math.abs(parseFloat(rail.height) - parseFloat(marker.top) - diameter / 2) < 0.5,
              'Stacked incident rail must end at the center of the closure circle');
      }
    } else {
      const events = [...document.querySelectorAll('.timeline-figure--incident .timeline-event')];
      for (const [i, event] of events.entries()) {
        const rail = getComputedStyle(event, '::after');
        const next = events[i+1];
        if (next) {
          const end = event.getBoundingClientRect().left + parseFloat(rail.left) + parseFloat(rail.width);
          const marker = getComputedStyle(next, '::before');
          const markerLeft = next.getBoundingClientRect().left + parseFloat(marker.left);
          check(end >= markerLeft && end <= markerLeft + parseFloat(marker.width),
                'Incident timeline rail must reach the next milestone');
          if (next === closure) {
            const railY = event.getBoundingClientRect().top + parseFloat(rail.top) + parseFloat(rail.borderTopWidth) / 2;
            const markerY = next.getBoundingClientRect().top + parseFloat(marker.top) + diameter / 2;
            check(rail.borderTopStyle === 'solid' && Math.abs(end - markerLeft - diameter / 2) < 0.5 &&
                  Math.abs(railY - markerY) < 0.5, 'Horizontal incident rail must end at the center of the closure circle');
          }
        } else {
          check(rail.content === 'none' && parseFloat(getComputedStyle(event).borderTopWidth) === 0,
                'Incident timeline must stop at the closure circle');
        }
      }
    }
  }
  const palettes=[
    ['security','rgb(132, 53, 44)','rgb(247, 238, 235)'],
    ['reliability','rgb(38, 91, 85)','rgb(234, 242, 238)'],
    ['lab','rgb(37, 78, 177)','rgb(237, 241, 248)']
  ];
  const workflowBounds = document.querySelector('#story-5-workflow')?.getBoundingClientRect();
  for(const [key,color,tint] of palettes){
    const story=document.querySelector(`.story.category-${key}`);
    check(visible(story),`Missing visible ${key} story`);
    if(!story)continue;
    const border=getComputedStyle(story);
    check(border.borderTopColor===color&&parseFloat(border.borderTopWidth)>0,`${key} story boundary color lost`);
    for(const selector of (key === 'lab' ? ['.eyebrow'] : ['.eyebrow','.figure-title'])){
      const nodes=Array.from(story.querySelectorAll(selector));
      check(nodes.length>0&&nodes.every(el=>visible(el)&&getComputedStyle(el).color===color),`${key} ${selector} accent lost`);
    }
    if(media==='screen'){
      const following=story.nextElementSibling || document.querySelector('#model-releases');
      const end=story.querySelector('.story-ending')?.getBoundingClientRect();
      const gap=following?.getBoundingClientRect().top-end?.bottom;
      check(Math.abs(gap-(matchMedia('(max-width:35rem)').matches ? 40 : 56))<1,
            `${key} transition to next section changed`);
      const date=story.querySelector('.story-date')?.getBoundingClientRect();
      const back=story.querySelector('.back-to-contents')?.getBoundingClientRect();
      check(back?.height>=44, `${key} return target too small`);
      if(matchMedia('(min-width:900px)').matches)
        check(date && back && Math.abs((date.top+date.bottom)-(back.top+back.bottom))<2,
              `${key} date and return link must align on wide screens`);
      const boxes=Array.from(story.children).filter(visible).map(el=>el.getBoundingClientRect());
      check(boxes.every((box,i)=>Math.abs(box.left-boxes[0].left)<1 &&
            (i===0 || Math.abs(box.top-boxes[i-1].bottom-24)<1)),
            `${key} story blocks must share the reading edge and spacing`);
    }
    const ending=story.querySelector(':scope > footer.story-ending:last-child');
    const value=data.stories.find(item=>item.id===story.id).metrics[0].value;
    check(visible(ending?.querySelector('.ending-sentence strong')) &&
          ending.textContent.includes(value) && ending.querySelectorAll('.story-links a').length===2,
          `${key} closing finding or source links missing`);
    const copyRect=ending?.querySelector('.ending-panel > div')?.getBoundingClientRect();
    const artRect=ending?.querySelector('.ending-panel img')?.getBoundingClientRect();
    const stacked=media==='screen' && matchMedia('(max-width:36rem)').matches;
    check(copyRect&&artRect&&(stacked ? artRect.top>=copyRect.bottom-1 : artRect.left>=copyRect.right-1),
          `${key} closing artwork placement changed`);
    if(stacked)check(copyRect && artRect && Math.abs(artRect.left-copyRect.left)<1,
                     `${key} stacked art must share the finding’s left edge`);
    const card=ending?.querySelector('.ending-panel')?.getBoundingClientRect();
    const sources=ending?.querySelector('.story-links')?.getBoundingClientRect();
    check(sources && card && sources.top >= card.bottom-1 && Math.abs(sources.left-card.left)<1,
          `${key} sources must sit below the panel on its left edge`);
    if (media === 'screen') {
      const paragraphs = [...story.querySelectorAll('.story-copy p, .story-followup p')];
      const bounds = [card, ...paragraphs.map(p => p.getBoundingClientRect())];
      check(workflowBounds && bounds.every(rect => rect &&
            Math.abs(rect.left - workflowBounds.left) < 1 && Math.abs(rect.right - workflowBounds.right) < 1),
            `${key} story paragraphs and ending must align with the security workflow`);
      if (stacked) {
        check(artRect && copyRect && Math.abs(artRect.right - copyRect.right) < 1,
              `${key} stacked illustration must span the finding's width`);
      } else {
        check(artRect && card && artRect.width >= card.width / 3,
              `${key} side-by-side illustration must occupy at least a third of the panel`);
      }
    }
    const panel=story.querySelector('.process-figure');
    if(key==='lab'){
      check(!panel && story.querySelector('.story-copy')?.textContent.includes('calculate the effect sizes'),
            'Lab methods must appear in the narrative');
    }else{
      check(visible(panel)&&getComputedStyle(panel).backgroundColor===tint, `${key} workflow tint lost`);
    }
    if(media==='print'&&panel)check(getComputedStyle(panel).printColorAdjust==='exact',`${key} print color preservation lost`);
    const links=Array.from(story.querySelectorAll('.story-links a'));
    const expected=data.stories.find(item=>item.id===story.id)?.links||[];
    check(links.length===2&&expected.length===2&&links.every((a,i)=>visible(a)&&a.href===expected[i].url&&norm(a.textContent)===norm(expected[i].label)),`${key} final source links changed`);
    categories.push({category:key,border:border.borderTopColor,panel:panel?getComputedStyle(panel).backgroundColor:null});
  }
  const body=getComputedStyle(document.body),headline=document.querySelector('h1');
  const h1=headline?getComputedStyle(headline):null;
  check(visible(headline), 'Main headline is hidden or missing');
  check(body.fontFamily.includes(media==='print'?'Arial':'Inter'),`${media} body type family lost`);
  check(h1&&h1.fontFamily.includes(media==='print'?'Arial':'Barlow Condensed')&&Number(h1.fontWeight)>=700,`${media} display type hierarchy lost`);
  check(parseFloat(body.fontSize)>=(media==='print'?13:18),`${media} body text shrank below baseline`);
  const brand=document.querySelector('.wordmark span'),accent=media==='print'?'rgb(37, 78, 177)':'rgb(170, 195, 255)';
  check(visible(brand)&&getComputedStyle(brand).color===accent,`${media} brand highlight lost`);
  const entries=Array.from(document.querySelectorAll('#model-releases .release-entry'));
  const expected=[...data.model_releases.records].sort((a,b)=>a.event_date.localeCompare(b.event_date));
  check(entries.length===5&&expected.length===5,'All five model releases must remain visible');
  for(const [i,record] of expected.entries()){
    const el=entries[i];
    if(!el){errors.push(`Missing release: ${record.id}`);continue;}
    check(el.dataset.releaseId===record.id&&visible(el),`Release identity/visibility changed: ${record.id}`);
    const fields={'.release-identity h3':record.model,
      '.release-change':record.change,'.release-access strong':record.status,'.release-access p':record.access,
      '.release-date span':record.event_type[0].toUpperCase()+record.event_type.slice(1)};
    for(const [selector,text] of Object.entries(fields)){
      const node=el.querySelector(selector);
      check(visible(node)&&norm(node.textContent)===norm(text),`Release ${record.id} field differs: ${selector}`);
    }
    const source=el.querySelector('.release-identity a'),date=el.querySelector('time');
    const provider=el.querySelector('.release-identity p');
    if (record.source_is_provider===true && record.source_label?.toLowerCase()===record.provider.toLowerCase()+' announcement') {
      check(!provider,'Repeated provider: '+record.id);
    } else {
      check(visible(provider)&&norm(provider.textContent)===norm(record.provider),'Missing provider: '+record.id);
    }
    check(visible(source)&&source.href===record.source_url&&norm(source.textContent)===norm(record.source_label||'Source'),`Release source differs: ${record.id}`);
    check(visible(date)&&date.getAttribute('datetime')===record.event_date,`Release date differs: ${record.id}`);
    models.push({id:record.id,source:source?.href});
  }
  const figures=[...document.querySelectorAll('.workflow,.timeline-figure')];
  check(figures.length===3&&figures.every(f=>f.querySelector('h3.figure-title')?.id===f.getAttribute('aria-labelledby')),'Evidence heading hierarchy changed');
  check(!document.querySelector('.issue-takeaways,.reporting-notes,.research-method,.footer'),'Removed public closing sections returned');
  return {passed:!errors.length,media,errors,images,categories,models,
    typography:{body:body.fontFamily,bodySize:body.fontSize,headline:h1?.fontFamily},
    limitation:'Computed style and content guards supplement actual screenshot and PDF proof review; they are not pixel comparisons or a human usability study.'};
}"""


def story_navigation_check(page, data):
    """Keyboard-activate authored contents links and verify focusable targets."""
    results = []
    # Download checks use pointer clicks. Restore keyboard input modality before
    # programmatically selecting each link for its Enter/focus-target exercise.
    page.keyboard.press("Tab")
    expected = [(story["id"], story.get("nav_label", story["title"])) for story in data["stories"]]
    expected.append(("model-releases", data["model_releases"].get("nav_label", data["model_releases"]["title"])))
    for identifier, label in expected:
        link = page.locator(f'.issue-contents a[href="#{identifier}"]')
        result = {"target": identifier, "expected_label": label, "passed": False}
        if link.count() == 1:
            link.focus()
            result["label"] = link.inner_text()
            result["focus_visible"] = link.evaluate("el=>{const s=getComputedStyle(el);return el.matches(':focus-visible')&&s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>=1;}")
            link.press("Enter")
            target = page.locator(f'#{identifier}')
            result["target_count"] = target.count()
            if target.count() == 1:
                result.update(target.evaluate("el=>{const r=el.getBoundingClientRect();return {focused:document.activeElement===el,visible:r.width>0&&r.height>0,within_view:r.top>=-1&&r.top<innerHeight,fragment:location.hash};}"))
                result["passed"] = (result["label"] == label and result["focus_visible"] and result["focused"]
                                    and result["visible"] and result["within_view"] and result["fragment"] == f"#{identifier}")
        results.append(result)
    return {"passed": all(item["passed"] for item in results), "targets": results}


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


def set_review_media(page, media):
    """Allow responsive pictures to select and decode after a media transition."""
    page.emulate_media(media=media)
    page.evaluate("""async () => {
        for (const image of document.images) image.loading = 'eager';
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        await Promise.allSettled(Array.from(document.images, image => image.decode()));
    }""")


def resize_issue(page, data, sizes):
    """Exercise media changes in one loaded issue, including the return to phone size."""
    observations = []
    for width, height in sizes:
        page.set_viewport_size({"width": width, "height": height})
        set_review_media(page, "screen")
        contract = page.evaluate(VISUAL_CONTRACT, {"data": data, "media": "screen"})
        overflow = page.evaluate("document.documentElement.scrollWidth - innerWidth")
        observations.append({"width": width, "height": height, "overflow": overflow,
                             "errors": contract["errors"], "passed": contract["passed"] and overflow == 0})
    return observations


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
              "widths": WIDTHS, "pages": [], "passed": True,
              "reflow_method": "640 CSS pixels approximates the layout viewport of a 1280-pixel browser at 200% zoom; browser zoom itself is not automated",
              "text_enlargement_method": "Computed text sizes doubled separately; this is not browser zoom"}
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
            maintained = relative == "reports/2026-11/index.html"
            data = None
            if maintained:
                data, errors = november_source_contract(root)
                record["approved_source_assets"] = {"passed": not errors, "errors": errors}
                record["protected_visuals"] = []
            for width in WIDTHS:
                context = browser.new_context(viewport={"width": width, "height": 900},
                                              reduced_motion="reduce", accept_downloads=True)
                page = context.new_page()
                page.set_default_timeout(15000)
                load_page(page, url)
                reading = page.evaluate(READING_CHECK)
                reading["passed"] = not reading["horizontalOverflow"] and not reading["missingImages"]
                if maintained:
                    contract = page.evaluate(VISUAL_CONTRACT, {"data": data, "media": "screen"})
                    contract["viewport"] = width
                    record["protected_visuals"].append(contract)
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
                    if maintained:
                        record["story_navigation"] = story_navigation_check(page, data)
                        set_review_media(page, "print")
                        record["protected_print_styles"] = page.evaluate(VISUAL_CONTRACT, {"data": data, "media": "print"})
                        record["resizing"] = resize_issue(page, data, [
                            (390, 844), (576, 800), (577, 800), (844, 390), (768, 1024), (1023, 768), (1024, 768),
                            (1920, 1080), (3440, 1440), (1024, 600), (1023, 600), (390, 844)])
                context.close()

            # Freeze computed text sizes before doubling; this exercises the
            # authored layout under text enlargement, without doubling sizes
            # repeatedly through inherited styles.
            context = browser.new_context(viewport={"width": 375, "height": 900}, reduced_motion="reduce")
            page = context.new_page()
            load_page(page, url)
            page.evaluate("""() => {const sizes=Array.from(document.querySelectorAll('body,body *')).map(e=>[e,parseFloat(getComputedStyle(e).fontSize)]);for(const [e,size] of sizes){if(!e.closest('svg'))e.style.setProperty('font-size',`${size*2}px`,'important');}}""")
            text_check = page.evaluate(READING_CHECK)
            text_check["method"] = "Every element's pre-enlargement computed font size doubled in an isolated test document; text enlargement, not browser zoom"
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
            if maintained:
                record["passed"] = (record["passed"] and record["approved_source_assets"]["passed"]
                                    and all(item["passed"] for item in record["protected_visuals"])
                                    and record["protected_print_styles"]["passed"]
                                    and all(frame["passed"] for frame in record["resizing"])
                                    and record["story_navigation"]["passed"])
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
        result = run(args.root.resolve(), args.page or published_pages(args.root),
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
