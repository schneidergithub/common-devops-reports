# Newsletter Sprint 10

December 3, 2026 · Released and verified live · Based on main `f54158d`

The stakeholder approved all five items from the [previous sprint review](sprint-10-proposal.md). November remains the current public issue. The December publication exercise used a disposable site copy.

## Delivery

| Item | Result |
| --- | --- |
| NQ23 | Both archive pages use one template and published issue sources. The release workflow selects the latest published issue, its exports and its accepted manifest. The isolated rehearsal built a December draft, kept it off both indexes, then published it within the copy. Both indexes listed it first. Its own story and newly exported PDF and November's existing PDF worked. |
| NQ24 | The digest identifies the month and year. Its “In this issue” link returns keyboard focus to contents. Each of the five source targets is at least 44 CSS pixels high and names its model for assistive technology. |
| NQ25 | The Lab discussion reserves its space and creates the YouTube player only on activation. The direct watch link works without scripting and remains in the PDF. |
| NQ26 | The wider list panel and larger type fit all five names, providers and dates in the 300×158 PNG. Nominal thumbnail name size increased from 6 to 11.75 pixels and supporting type from 4.25 to 8 pixels. |
| NQ27 | PDF page four uses 10.5 pt for the change and access columns and 9.5 pt for provider and source text. All five complete records and all five source annotations fit. |

## Candidate verification

- The release suite passed 27 tests, nine reader journeys, the draft production rehearsal, the fourth-issue archive exercise, and the November editorial and artwork checks. All five public pages passed nine viewport widths from 320 to 2560 pixels and separate doubled-text checks.
- At widths of 1440, 1920 and 2560, the reading column measured 1216 CSS pixels. Native Chrome 200% zoom produced 640 and 960 CSS pixel viewports in 1280 and 1920 pixel windows. The page fit horizontally, the source targets remained usable and the digest link returned focus to contents.
- Fresh 375×812 and 1920×1080 browser sessions recorded zero player-related requests during 4.5 seconds after scrolling to the video. The previous review counted 17 at each width. Real playback time advanced after pointer and keyboard activation, with no change in frame dimensions.
- Inspected all four rasterized PDF pages, the 1200×630 model card and its native 300×158 thumbnail. PDF pages one through three are pixel-identical to Sprint 9. The PDF contains 18 links. The other three sharing cards and thumbnails are pixel-identical to their previous editions. The provenance check verifies 19 source files and nine published artifacts.
- A repeat run caught a print-check race while Chromium switched picture sources. The check now waits for image selection and decoding before inspecting the same artwork contract. The exported PDF itself showed all three illustrations.
- These measurements came from desktop Chrome, including mobile-sized windows. The work included no human reader study or physical-device testing. Request counts and font sizes do not establish engagement or comprehension.

The [candidate evidence](../qa/sprint-10-review.json) includes the archive transitions, browser measurements and playback observations. The [accepted export manifest](../qa/2026-11-export-review.json) identifies the reviewed files.

## Release and live verification

[PR #32](https://github.com/schneidergithub/common-devops-reports/pull/32) passed its [release checks](https://github.com/schneidergithub/common-devops-reports/actions/runs/47231389867) and merged as `a99865a`. The [main quality run](https://github.com/schneidergithub/common-devops-reports/actions/runs/47231654565) and [Pages deployment](https://github.com/schneidergithub/common-devops-reports/actions/runs/47231652953) succeeded.

All 16 checked public URLs returned the reviewed bytes, including both archive indexes, the November issue, shared styles, player script, current PDF, all four cards and their thumbnails. The downloaded PDF contained four pages, 18 links, all five complete model records and their source annotations. The downloaded model thumbnail measured 300×158 pixels.

On the live issue the direct digest link returned keyboard focus to contents at 320 pixels, across 1440, 1920 and 2560 pixel desktops, and at native 200% Chrome zoom. The three illustrations loaded, three category colors were present, and each feature ended in two sources. Both public archive routes still listed November first.

The live video check observed zero player-related requests before activation at both 375×812 and 1920×1080. Playback time advanced after a pointer click on mobile and Enter on desktop. The host's separate Cloudflare script was recorded independently. The scripting-disabled reader retained the direct watch link. The [live verification record](../qa/sprint-10-live.json) contains file hashes, dimensions, accessible names, focus checks and playback observations.

## Retrospective

The fourth-issue rehearsal exercises the publishing transition that a static November snapshot could miss. A second visual run exposed a timing problem in the print test, and waiting for picture decoding made the artwork assertion reliable. The native-size thumbnail proof exposed how much model information a reader can actually see at feed size.
