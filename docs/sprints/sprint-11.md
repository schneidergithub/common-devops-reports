# Sprint 11 · Newsletter reading and navigation

The [approved review](sprint-11-proposal.md) covers the opening, direct digest links, the PDF outline, and spoken workflow descriptions. The [candidate measurements](../qa/sprint-11-review.json) and [export record](../qa/2026-11-export-review.json) identify the tested files. Implementation began from Sprint 10 closeout revision `fe9c6e1`.

| Item | Verified outcome |
| --- | --- |
| NQ28 · Opening typography | Matched the local fallback to the branded display font. Across 35 Chrome loads, the largest opening layout-shift score was 0.039 or lower. With a 650 ms font delay, the Sprint 10 measurements were 0.243, 0.235 and 0.260 at 375, 768 and 900 px. All four contents links remained available with web fonts blocked. |
| NQ29 · Direct digest links | Shared and contents links placed the heading 83 px from the top on mobile and 82 px at 1920×1080 and 2560×1440. Sprint 10 placed it 217 and 577 px down on those desktops. Keyboard return, browser Back and ordinary document height passed. At native 200% zoom the heading was 83 CSS px from the top in both desktop windows. |
| NQ30 · PDF bookmarks | Recovered source spacing in two bookmarks. Compared all ten destinations and 18 links against the prior PDF. Renders of all four pages were pixel-identical. The four full promotional cards and their four 300×158 thumbnails also matched pixel for pixel. |
| NQ31 · Spoken workflow relationships | The [Windows NVDA transcript](https://github.com/schneidergithub/common-devops-reports/actions/runs/47240059085) confirmed repeated steps in both linear diagrams and a twice-spoken return edge in the outage diagram. Hiding the whole list lost two distinct edge labels. The release uses ordered steps for the two linear diagrams, keeps the visible return sentence, and gives the two named forward edges their own reading-order entries. The decision template retains all named branches. |

The browser suite covered both archive indexes and all three published editions at nine widths from 320 to 2560 px. Ten reader journeys, the draft and archive rehearsals, and 28 unit tests passed locally. Native 200% zoom was tested separately from text enlargement. The published artwork and direct copy remain covered by the November regression checks.

The measurements describe controlled Chrome sessions. No physical-device study or audience performance data was collected. The separate portfolio archive link remains a handoff to the portfolio owner.

## Publication and live verification

[PR #35](https://github.com/schneidergithub/common-devops-reports/pull/35) passed the release checks and merged at `cd7655fdbcdf`. The [main quality check](https://github.com/schneidergithub/common-devops-reports/actions/runs/47243498706) and [Pages deployment](https://github.com/schneidergithub/common-devops-reports/actions/runs/47243498009) passed. [Live verification](../qa/sprint-11-live.json) matched all 16 public URLs to that revision, including the PDF, both archives and all eight promotional files.

Across 35 live cold, delayed and blocked font loads, the highest measured opening layout shift was 0.038. Both digest entry paths placed the heading in the first 84 CSS pixels on mobile, 1920×1080 and 2560×1440. Native 200% Chrome zoom passed in both desktop windows. The PDF retained all five model records, their sources, all ten bookmarks and 18 links.

The [final NVDA run](https://github.com/schneidergithub/common-devops-reports/actions/runs/47242837092) traversed all three November figures and the draft decision figure. [Speech transcripts](../qa/sprint-11-nvda.json) record every step, the two named forward edges and one feedback return. The draft exposed both outcomes and its correction path. VoiceOver and human listening were outside this check.

A stress test that followed the digest link during a desktop resize intermittently placed it below the fold. Nine repeat visits at fixed 200% zoom and 16 transitions that completed the resize before following the link all passed.
