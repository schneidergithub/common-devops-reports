# Sprint 12 · Finding the evidence

Approved December 3, 2026, from the November edition at `21891ef`. The sprint includes the two capacity-dependent improvements in the [approved proposal](sprint-12-proposal.md).

| Item | Outcome |
| --- | --- |
| NQ37 · Use color for state | Five green checks on cream fields mark the folded review sheets. The blue branches and merge symbol retain their meaning. Impact, recovery and closure use distinct marker shapes. Model access has three text colors with visible status labels. |
| NQ32 · Incident timeline | Three operational milestones sit side by side on wide screens and vertically on narrow ones. A separate line dates publication to November 20. The 23 hr 50 min interval runs from the start of disruption to the end of active customer impact. Formal closure follows on November 14. |
| NQ33 · Evidence headings | The three workflows and the outage timeline are level-three headings under their respective stories. Each figure keeps its title and accessible name. |
| NQ34 · One provider attribution | Each of the five model records credits its publisher in its source link. Third-party or generic links retain a separate provider attribution. Every date, change, access term and source URL is retained. |
| NQ35 · Workflow narration | Decorative arrows remain visible and have empty spoken alternatives. The step numbers use their story color. NVDA read the ordered steps, both named forward connections and one feedback return. |
| NQ36 · Shorter opening | The four contents links lead into the web stories. The issue introduction stays in the PDF, where the web contents are omitted. |

## Mobile

At 375 × 812 the first story starts at 1,011 CSS pixels, 167 earlier. The incident timeline measures 541 pixels, down from 593. The digest measures 1,690, down from 1,826. The revised closing art displays at 192 pixels wide.

## Wide desktop

At 1920 × 1080 and 2560 × 1440 the first story starts at 742 pixels, 107 earlier. The timeline measures 318 pixels, down from 412, and the digest measures 786, down from 922. All three story endings pair their text with art on the right. A layout check now protects that placement.

## Native 200% zoom

Chrome reflowed a 1280-pixel window to 640 CSS pixels with a matching document width. The timeline switched to vertical order. All five model source targets measured at least 44 CSS pixels tall.

## Actual PDF

All four rendered pages were visually inspected. Ten prior bookmarks retain their labels, hierarchy and page destinations, and four new evidence bookmarks sit beneath their stories. All 18 link annotations retain their URLs and pages. The folded review sheets use the lossless master at 36 mm. The introduction remains on page one.

## 300-pixel thumbnails and artwork

All four thumbnails were reviewed at 300 × 158. All eight promotional PNGs, the people-and-robots feature illustration and its three responsive copies, and the original YouTube poster match the previous release byte-for-byte. Outside the five edited badge masks, decoded pixels match the prior folded-paper image in the print master. The web copy is 96,202 bytes, down from 99,734.

## Accessibility and release checks

NVDA read each of the four evidence titles as a level-three heading. The transcript contains zero standalone decorative arrow announcements in the November figures. The two named forward relationships and “Adds load” were each announced once. The draft decision figure also retained its branches. The lowest contrast for a model status is 6.57:1 on the web background and 6.97:1 on white in print. The status words, phase labels and marker shapes retain meaning in grayscale.

The suite covered 29 component and regression tests, nine viewport widths from 320 through 2560, keyboard story jumps and returns, text enlargement, the December draft and archive rehearsals, internal links, and export consistency. The results describe controlled Chrome rendering and automated NVDA output. Reader task times, human preference, physical devices and VoiceOver were outside this review.

[Rendered layout comparison](../qa/sprint-12-layout.jpg) · [Measured results and protected artwork hashes](../qa/sprint-12-review.json) · [NVDA transcript](../qa/sprint-12-nvda.json) · [Export provenance](../qa/2026-11-export-review.json)

## Publication

[Release PR #39](https://github.com/schneidergithub/common-devops-reports/pull/39) merged at `0b89410cf592` after its quality gate passed. The [main quality run](https://github.com/schneidergithub/common-devops-reports/actions/runs/47258321124) and [Pages deployment](https://github.com/schneidergithub/common-devops-reports/actions/runs/47258320308) passed. [Live verification](../qa/sprint-12-live.json) matched 32 public files to the release, including the issue, the four-page PDF, both archives, the protected artwork, the video poster and all eight promotional assets. Live geometry at mobile, both wide desktop sizes and native 200% zoom matched the reviewed measurements.
