# Sprint 13 · Wide-desktop story endings

NQ38 implements the approved December 3 visual review of the November issue, starting from `c3019f1`. The review selected a compact illustrated finding with its two existing sources alongside it. The centered reading column, story headings, video and artwork use their established layout and assets. [Three rendered endings with keyboard focus](../qa/sprint-13-endings.jpg)

## Wide desktop

At 1440 CSS pixels and above, each ending spans the 1024-pixel evidence column. The dark panel occupies 750 pixels, with a 24-pixel gap before a 250-pixel column for the sources. The image measures 192 × 128 pixels. All three panels measured 160 pixels high, down from 187. The sources label and both links share a left edge. Chrome checks covered 1439, 1440, 1441, 1920, 2560, 3440 and 3840 pixels.

## Mobile

At 320 and 375 CSS pixels, sources followed the illustrated finding. All six links retained their wording, URLs and at least 44-pixel target heights. A keyboard Tab moved from the first source to the second in every story. The page fit the viewport at all tested widths.

## Native 200% zoom

A 3440-pixel Chrome window reflowed to 1720 CSS pixels and kept the sources beside the finding. A 1280-pixel window reflowed to 640 CSS pixels and placed them below it. Both layouts preserved the six link targets and keyboard order.

## Actual PDF

The regenerated four-page PDF matched the prior rendered pages at 144 dpi. All 14 bookmarks and all 18 link destinations and rectangles matched. The print layout keeps the final links beneath the finding.

## 300-pixel thumbnails and artwork

Visual inspection covered all four 300 × 158 thumbnails. All eight regenerated promotional PNGs matched their published files byte-for-byte. The existing illustration files and original video poster carry forward, including the people-and-robots feature artwork and the folded-paper green checks.

## Verification

The release includes a responsive check for illustration width, source-column placement and label alignment. The reviewed export ties 24 source files to nine distribution artifacts. Mobile measurements used emulated viewports. Zoom used Chrome’s native desktop setting. These measurements describe rendering and keyboard behavior. Reader preference was assessed only in the preceding simulated specialist review. [Export record](../qa/2026-11-export-review.json)

## Publication

[PR #41](https://github.com/schneidergithub/common-devops-reports/pull/41) merged at `d5d6c5da01dd` after the release checks passed. The [main quality run](https://github.com/schneidergithub/common-devops-reports/actions/runs/47262617518) and [Pages deployment](https://github.com/schneidergithub/common-devops-reports/actions/runs/47262617075) passed. [Live verification](../qa/sprint-13-live.json) matched 32 public files to the release, including both archives, the PDF, the artwork, the original video poster and all eight promotional files. All three endings matched the reviewed measurements across all eleven browser configurations.
