# Sprint 17 · Workflow arrows and reading order

The three November story diagrams group each number, heading and description in a step panel. On the wide layout each forward arrow occupies 24 CSS pixels between adjacent panels and aligns with the next numbered heading. The descriptions on each row share a baseline even when headings wrap. The Microsoft return path has a visible origin dot above step 3 and the label “Rerouting adds load.” [Wide desktop view](../qa/sprint-17-desktop.png)

Narrow screens show the ordered steps as numbered panels with a 12-pixel gap. Stakeholder review of the phone layout established that the panels and numbers already communicate sequence. The Microsoft feedback sentence follows step 3. [Phone view](../qa/sprint-17-mobile.png)

## Verification

| Item | Evidence |
| --- | --- |
| NQ47 | All seven wide connectors fit in the spaces between panels. At 1920, 2560 and 3440 CSS pixels, their axes aligned with the numbers, descriptions shared a top edge, and both ends of the feedback path aligned with the intended steps. |
| NQ48 | At 320, 375 and 390 pixels, all ten numbered panels displayed in order, with no visible arrows between steps. The 900- and 901-pixel checks covered the switch from stacked panels to horizontal connectors. |
| NQ49 | Chromium exposed one ordered sequence. “Exposes the defect” followed the first step’s description and “Moves requests” followed the second. Step 3 was followed by the return explanation and then the load-testing caption. Each relationship appeared once. |

The candidate passed the 29-test suite, responsive checks and reader journeys. Targeted checks covered 12 normal-zoom widths from 320 through 3440 pixels. Phone measurements used browser emulation. Reading order was checked in the browser accessibility tree; synthesized speech was not sampled.

All four regenerated PDF pages were rendered at 144 dpi. The visible change was confined to the revised return label on page two. All 14 bookmarks, 16 link destinations and link rectangles matched the prior PDF. All eight promotional PNGs matched Sprint 16 byte for byte. [Export record](../qa/2026-11-export-review.json)
