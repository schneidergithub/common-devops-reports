const { nvda } = require("@guidepup/guidepup");
const { chromium } = require("playwright-core");
const { pathToFileURL } = require("node:url");
const path = require("node:path");
const fs = require("node:fs");
const { execFileSync } = require("node:child_process");
function normalized(s) { return s.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim(); }

(async () => {
  const draft = "tmp/rehearsal/2026-12/index.html";
  fs.mkdirSync(path.dirname(draft), { recursive: true });
  execFileSync("python", ["-m", "pip", "install", "--disable-pip-version-check", "tzdata==2025.2"], {stdio:"inherit"});
  execFileSync("python", ["scripts/build_issue.py", "templates/issue-starter.json", "--output", draft]);
  const browser = await chromium.launch({channel:"chrome", headless:false});
  const page = await browser.newPage();
  await nvda.start();
  try {
    for (const [file, selector] of [["reports/2026-11/index.html", ".workflow,.timeline-figure"], [draft, ".workflow--decision"]]) {
      await page.goto(pathToFileURL(path.resolve(file)).href);
      await page.bringToFront();
      for (const fig of await page.locator(selector).all()) {
        const meta = await fig.evaluate(e => {
          const marker = document.createElement("button");
          marker.textContent = "Start workflow reading"; e.before(marker); marker.focus();
          const stop = document.createElement("button");
          stop.textContent = "End workflow reading"; e.after(stop);
          return {id:e.id || e.getAttribute("aria-labelledby"), title:e.querySelector(".figure-title").textContent,
            nodes:Array.from(e.querySelectorAll(".workflow-node > strong"), x=>x.textContent),
            labels:Array.from(e.querySelectorAll(".workflow-branch-label"), x=>x.textContent)};
        });
        await page.keyboard.press("Escape");
        await page.waitForTimeout(500);
        const at=(await nvda.spokenPhraseLog()).length;
        let phrases=[];
        for (let i=0;i<64;i++) {
          await nvda.next();
          phrases=(await nvda.spokenPhraseLog()).slice(at);
          if (phrases.some(s=>s.includes("End workflow reading"))) break;
        }
        console.log("CANDIDATE",JSON.stringify({...meta,phrases}));
        const all=normalized(phrases.join(" "));
        if (!all.includes("end workflow reading") || [...meta.nodes,...meta.labels].some(s=>!all.includes(normalized(s)))) throw Error("Incomplete reading of "+meta.id);
        if(file.startsWith("reports/")) {
          if(phrases.some(s=>/^(right|down) arrow$/i.test(s.trim()))) throw Error("Standalone arrow: "+meta.id);
          if(!/heading level 3|heading  level 3/i.test(phrases.join(" "))) throw Error("Evidence heading missing: "+meta.id);
        }
        if (meta.id==="story-2-workflow") {
          for (const label of ["Exposes the defect", "Moves requests", "Adds load"]) {
            if(all.split(normalized(label)).length!==2) throw Error("Expected one announcement for "+label);
          }
        } else if (meta.id!=="sample-lab-workflow" && !meta.id.includes("timeline") && /bullet/.test(all)) throw Error("Repeated step list "+meta.id);
      }
    }
  } finally { await nvda.stop(); await browser.close(); }
})().catch(e=>{console.error(e);process.exit(1);});
