# Sprint 15 · Story transitions and headers

NQ40 and NQ41 implement the approved review of the November newsletter. Normal-zoom mobile and wide desktop were the primary acceptance views. [Candidate screenshots](../qa/sprint-15-layout.jpg)

## Mobile story transitions · NQ40

At widths through 560 CSS pixels, the space between story sections and before the model digest is 16 pixels. At 375 pixels, the last source text of the first feature is 80 pixels from the next category label, down from 96. The distance from the ending container to the rule is 40 pixels, down from 56. The established 16-pixel paragraph spacing, 24-pixel internal block spacing and color rules carry forward.

## Desktop and wrapping story headers · NQ41

The date and “In this issue” link share a row when they fit. At 1920, 2560 and 3440 pixels the Microsoft 365 header measures 127 pixels high, down from 155. At 375 and 390 pixels the longer Lab date and link use separate rows. All three return links retain 44-pixel hit areas. Undated stories use their existing standalone link.

## Senior frontend, UI and UX review

Three simulated reviewers inspected the implementation. The senior frontend reviewer checked the template fallback for undated stories, screen and print behavior, responsive thresholds and focus. One low-priority finding identified missing regression checks for the new geometry. The responsive suite now checks the story-to-story and story-to-digest distances, wide date/link alignment and minimum return-target height. The UI reviewer inspected normal-zoom phone and desktop layouts. The UX reviewer exercised the complete keyboard journey from contents to story and back at seven widths. No release-blocking defects were found. No human-participant or screen-reader listening study was performed in this increment.

## Verification

The release was checked at eight normal-zoom widths (320, 375, 390, 560, 561, 1920, 2560 and 3440 pixels). A secondary native 200% reflow check used a 1280-pixel window. All four rendered PDF pages matched the prior edition at 144 dpi, including their 14 bookmarks and 16 link rectangles and destinations. All eight regenerated promotional PNGs matched their prior bytes. [Export provenance](../qa/2026-11-export-review.json)

## Publication

[PR #45](https://github.com/schneidergithub/common-devops-reports/pull/45) merged at `42f15f7993f7` after the release checks passed. The [main quality run](https://github.com/schneidergithub/common-devops-reports/actions/runs/47267972293) and [Pages deployment](https://github.com/schneidergithub/common-devops-reports/actions/runs/47267971496) passed. [Live verification](../qa/sprint-15-live.json) matched 32 public files to the release. Live measurements matched the reviewed candidate at all eight normal-zoom sizes and in the secondary reflow check.
