# Sprint 18 · Simpler workflows and story endings

The Security and Microsoft 365 stories use numbered steps on both phone and desktop. After the third Microsoft step, two sentences explain how rerouting traffic triggered further failures. The Lab story describes the research method in one sentence within its opening prose. Each illustrated ending has its two sources directly underneath, aligned with the panel’s left edge.

## Verification

The browser checks covered 12 widths from 320 through 3440 CSS pixels, including both sides of the change from stacked cards to a horizontal row. All three source groups sat 5.6 CSS pixels below their panel with zero horizontal offset. Both workflows kept their reading order, and the browser accessibility tree exposed the Microsoft explanation after step three and before the load-testing caption. Phone checks used browser emulation.

All four PDF pages were rendered at 144 dpi. All 16 link destinations and the remaining 13 bookmarks matched the previous issue. Removing the Lab diagram retired its bookmark. The four full-size sharing images and their 300-pixel thumbnails matched the previous release byte for byte. [Export record](../qa/2026-11-export-review.json)

## Publication

[PR #51](https://github.com/schneidergithub/common-devops-reports/pull/51) merged at `9de5c55fb2ab` after the pull request checks passed. The [main quality run](https://github.com/schneidergithub/common-devops-reports/actions/runs/47279217793) and [Pages deployment](https://github.com/schneidergithub/common-devops-reports/actions/runs/47279215936) succeeded. All 31 checked public files matched the release, including the PDF, the illustrated endings, the video poster and all sharing images.

The live newsletter passed the same 12-width review. The Microsoft explanation appeared once in the browser accessibility tree, after the ordered steps and before the caption. Every ending had two links aligned below the panel. [Phone capture](../qa/sprint-18-390.jpg) · [Wide desktop capture](../qa/sprint-18-1920.jpg) · [Live measurements and file checks](../qa/sprint-18-live.json)
