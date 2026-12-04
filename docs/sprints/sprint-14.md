# Sprint 14 · Story alignment and spacing

NQ39 removes the right-side map from the Microsoft 365 feature and the people-and-robots illustration from the Terminal-Bench-Science feature. Both openings render as single-column prose in HTML and print. Their original art files still supply the two story-specific promotional cards. The cover, three closing illustrations and original discussion poster retain their existing roles. [Revised story layouts](../qa/sprint-14-story-layout.jpg)

## Spacing and alignment

Across all three features, headings, body copy, figures, the video and endings share their outer left edge. Adjacent major blocks are 24 CSS pixels apart and consecutive body paragraphs are 16 pixels apart. Text keeps its readable line length. The model list and its column headings share the evidence width, and the Lab video shares the width of the dark closing panel.

## Mobile

At 320 and 375 pixels both source links sit beneath each finding and start on the same edge beside their label. All six links retained their destinations, keyboard order and at least 44-pixel target heights.

## Wide desktop and native zoom

Checked 1439, 1440, 1441, 1920, 2560, 3440 and 3840 pixels and native 200% zoom in 1280- and 3440-pixel windows. Every adjacent pair of major blocks had the same 24-pixel separation and all outer left edges matched. Wide endings continue to use 192-pixel illustrations beside their sources.

## Actual PDF and promotional thumbnails

Reviewed all four PDF pages. Print uses 4 mm between major story blocks, and closing panels align with the evidence above. The PDF retains its 14 bookmarks and the same set of link destinations on each page. Two previously wrapped Lab links now fit on single lines, reducing clickable rectangles from 18 to 16. All eight regenerated promotional PNGs matched the prior files byte-for-byte, including all four 300 × 158 thumbnails. The PDF is 2,913,213 bytes, down from 3,698,458.

The browser proofs used controlled Chrome sessions, with emulated mobile viewports. They establish layout and keyboard behavior. [Export provenance](../qa/2026-11-export-review.json)

## Publication

[PR #43](https://github.com/schneidergithub/common-devops-reports/pull/43) merged at `cc92db248417` after the release checks passed. The [main quality run](https://github.com/schneidergithub/common-devops-reports/actions/runs/47265066517) and [Pages deployment](https://github.com/schneidergithub/common-devops-reports/actions/runs/47265065803) passed. [Live verification](../qa/sprint-14-live.json) matched 32 public files and repeated all eleven browser configurations. The two opening images and their layout columns were absent; the six feature source links and all three illustrated endings were present.
