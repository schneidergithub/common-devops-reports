const { nvda } = require("@guidepup/guidepup");
const { chromium } = require("playwright-core");
const { pathToFileURL } = require("node:url");
const path = require("node:path");
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

(async () => {
  const browser = await chromium.launch({channel:"chrome",headless:false});
  const page = await browser.newPage({ viewport:{width:1280,height:980} });
  const url = pathToFileURL(path.resolve("reports/2026-11/index.html")).href;
  await nvda.start();
  try {
    for (const shape of ["released", "description-only"]) {
      await page.goto(url);
      await page.bringToFront();
      if (shape === "description-only") {
        await page.locator(".workflow-relationships").evaluateAll(lists => lists.forEach(list => {list.hidden = true;}));
      }
      for (const story of ["story-5", "story-2", "terminal-bench-science"]) {
        const figure = page.locator("#" + story + " .workflow");
        const title = await figure.locator(".figure-title").textContent();
        // Start at the end of the preceding content, then navigate the figure in document order.
        await figure.evaluate(el => {
          const start = document.createElement("button");
          start.textContent="Start workflow reading";
          el.before(start); start.focus();
        });
        await page.keyboard.press("Escape");
        await wait(500);
        const startLog = (await nvda.spokenPhraseLog()).length;
        for (let i=0;i<44;i++) {
          await nvda.next();
          const lines = (await nvda.spokenPhraseLog()).slice(startLog);
          if (i>8 && /Customer servers that ran|North American gateways|Our December 3 snapshot|The 124 trial entries/.test(lines.slice(-1).join(" "))) break;
        }
        console.log("READING",JSON.stringify({shape,story,title,phrases:(await nvda.spokenPhraseLog()).slice(startLog)}));
      }
    }
  } finally { await nvda.stop(); await browser.close(); }
})().catch(error=>{console.error(error);process.exit(1);});
