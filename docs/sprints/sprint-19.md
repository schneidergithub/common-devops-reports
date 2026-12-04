# Sprint 19 · Incident timeline and accessible reading order

The green checkmark aligns with the vertical line beside “Incident declared resolved.” The line extends to the marker on stacked layouts. At 1024 CSS pixels the timeline switches to a horizontal row. The Microsoft workflow now presents its three numbered steps, the explanation of repeated failures and the load-testing caption. The two repeated relationship labels were removed from the November issue data.

## Sprint review

| Simulated reviewer | Acceptance finding |
| --- | --- |
| Frontend developer and CSS specialist | Repeated resizing across the 1023/1024-pixel threshold restored the expected geometry in both directions. The horizontal timeline ended at closure. Chromium and native Apple WebKit both switched at 1024 usable CSS pixels. |
| UI and visual designer | Reviewed the painted checkmark in portrait, landscape and wide desktop. A short extension preserves the shape of the green check and visually attaches it to the timeline. |
| UX and accessibility reviewer | The feedback explanation appeared once after the three steps. Keyboard focus on an incident source survived resizing, and Tab and Shift+Tab still reached both sources. |

The candidate was checked in one loaded browser tab through 19 width–height settings from 320 × 568 to 3440 × 1440, including phone rotation and short desktop windows. At 1× pixel density the stacked timeline had two clear pixel rows between the painted line and checkmark, compared with eight or nine before the change. The page had zero horizontal overflow in all 19 settings. Mobile checks used browser emulation. Accessibility results describe browser reading order and keyboard interaction.

An independent frontend review checked 20 in-place viewport changes in Chromium and 26 in Apple WebKit. In the WebKit run, usable widths ranged from 320 to 3423 CSS pixels. Revisiting a width restored the timeline, cards and source rows. A separate 303-pixel stress case produced a 5.5-pixel variation in the Lab source row. Both targets remained at least 44 pixels tall. Firefox was unavailable during an application update.

The initial 29-test suite, responsive checks and reader journeys passed. All four PDF pages matched the prior issue pixel for pixel at 144 dpi. The PDF retained its 13 bookmarks and 16 link destinations. All eight promotional images matched the previous release byte for byte. [Export record](../qa/2026-11-export-review.json)

## Publication

[PR #53](https://github.com/schneidergithub/common-devops-reports/pull/53) merged at `8a6a64448502` after its checks passed. The [main quality run](https://github.com/schneidergithub/common-devops-reports/actions/runs/47282079150) and [Pages deployment](https://github.com/schneidergithub/common-devops-reports/actions/runs/47282077973) succeeded. All 31 checked public files matched the merged release.

On the public site the mobile checkmark had two clear pixel rows above it. Both redundant labels were absent at all 19 viewport settings. The horizontal timeline reached the green check at closure. [Phone capture](../qa/sprint-19-390.jpg) · [Wide desktop capture](../qa/sprint-19-1920.jpg) · [Live measurements and accessibility tree](../qa/sprint-19-live.json)

## Returning-reader correction and refactor

The reader’s open Chrome tab showed arrows between current steps and a line crossing the closure check. A cache-bypassing reload corrected both. The builder had reused the same stylesheet URL across releases. In a controlled return visit with the historical stylesheet cached, the current article displayed five obsolete arrows. The builder now generates separate URLs from the contents of the screen and print stylesheets. Ordinary navigation retrieved the corrected styles at 390 and 1920 pixels. A second visit reused them.

The timeline renderer parses each event timestamp once and shares the event time markup. The stylesheet groups the timeline, marker and breakpoint rules and defines the rail width and marker offsets together. All 30 timeline screenshot comparisons matched across the November and rehearsal issues, including print. The new stylesheet-version regression test brought the passing suite to 30.

[PR #55](https://github.com/schneidergithub/common-devops-reports/pull/55) merged at `9bc5974e1331`. The [quality run](https://github.com/schneidergithub/common-devops-reports/actions/runs/47283815610) and [deployment](https://github.com/schneidergithub/common-devops-reports/actions/runs/47283814451) passed. Live verification checked 31 public files, both versioned stylesheets, 19 viewport settings and return navigation on the reported public URL. The captures and measurements above show this final release.
