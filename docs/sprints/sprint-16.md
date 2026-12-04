# Sprint 16 · Workflow arrows and story endings

The November issue uses numbered stops and directional lines for all three story workflows. This increment also closes the Microsoft timeline at its final milestone, matches the video button’s accessible name to its visible words, and aligns the closing illustrations on phones. [Design review and recommendations](sprint-16-proposal.md)

| Item | Delivered |
| --- | --- |
| NQ42 | Seven forward connectors follow numbered stops down a phone screen or across a wide display. The locally bundled arrowhead retains the story color. |
| NQ43 | The wide Microsoft diagram labels the return path from step 3 to step 1. The phone layout explains how rerouted requests added load to the remaining gateways. |
| NQ44 | The desktop timeline connects impact, recovery and closure, ending at the closure checkmark. The separate publication date follows the timeline. |
| NQ45 | The visible and accessible video labels begin with “Play discussion.” The accessible name also includes the video title. |
| NQ46 | On phones, the closing illustration shares the claim’s left edge. All three keep their 192-pixel width. |

## Verification

The candidate passed 29 tests, the responsive suite, and targeted Chrome checks at 13 normal-zoom widths from 320 to 3440 CSS pixels. Those checks include both sides of the arrow and timeline layout changes. All seven connectors ended four pixels before the next stop. At 1920, 2560 and 3440 pixels the last timeline rail reached the closure marker and stopped. At 320, 375 and 390 pixels each closing image aligned with its finding. After comparing the two layouts, the visual choice was to align each illustration with its claim. Phone views used browser emulation. [Compare all three endings at 375 pixels](../qa/sprint-16-ending-alignment.jpg)

The actual discussion video played after a phone-width pointer click and desktop keyboard activation. In both cases, activation preserved the player dimensions. All four candidate PDF pages matched the approved PDF at 144 dpi. The eight regenerated promotional images matched their published files byte for byte. [Export review](../qa/2026-11-export-review.json)

## Publication

[PR #47](https://github.com/schneidergithub/common-devops-reports/pull/47) merged at `730e32e166c5`. The [main quality run](https://github.com/schneidergithub/common-devops-reports/actions/runs/47274607337) and [Pages deployment](https://github.com/schneidergithub/common-devops-reports/actions/runs/47274606612) succeeded. Verification matched 33 public files to the release, including the stylesheet, workflow icon, poster, closing artwork, PDF and 300-pixel thumbnails.

On the published page the seven forward arrows reached their numbered stops at all 13 tested widths. The desktop incident timeline ended at the closure checkmark. The three phone illustrations aligned with their claims at 192 pixels wide. Real video time advanced after a 375-pixel pointer activation and a 1920-pixel keyboard activation. Both public archives and all five model entries passed their checks. [Live verification results](../qa/sprint-16-live.json)
