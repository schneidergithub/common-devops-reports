# Proposed Sprint 12 · Finding the evidence

December 3, 2026 · Live November edition at `21891ef` · Approved · [Sprint 12 delivery](sprint-12.md)

The stakeholder’s first visual priority is the green review checkmarks in NQ37. Pair that correction with the timeline and navigation work. The three original editorial priorities follow. Help readers distinguish the outage from its later report, jump directly to evidence within a feature, and scan all five model records with fewer repeated labels. Estimated implementation and focused proofing total **3–6 person-hours** for these three items. These are planning estimates.

## NQ37 · Use color to communicate state

**First priority.** The user selected green for the review-sheet checkmarks and explicitly protected the fourth image, the existing Terminal-Bench-Science illustration with people and robots. Leave that entire illustration, its crops, and promotional derivatives as published. The only proposed artwork edit is in the separate closing panel with the folded review sheets and blue merge path.

| Where | Proposed treatment | Proof before release |
| --- | --- | --- |
| PR closing artwork | Make the five check glyphs forest green on cream badge fields. Retain the bubble silhouettes, original grain, blue branch paths, commit dots and merge symbol. The marks illustrate reviewed work without encoding a count of actual approvals. | Compare a tightly masked proof to the current asset. Inspect the live 192 px mobile placement and 36 mm print width. Verify the protected people-and-robots assets remain byte-identical. |
| Microsoft incident timeline | Use a rust diamond for impact, an open or half-filled teal marker for the end of active impact, and a green check for formal closure. Set the November 20 publication date in neutral ink beneath the operational milestones. | Preserve the words and dates. November 13 marks the end of customer impact with monitoring continuing. November 14 marks formal closure. Check grayscale reading order. Combine with NQ32. |
| Model access status | Use green for “Available,” muted amber for “Limited release” and “Verification required,” and neutral ink for the two mixed “API available; app preview” records. Status wording carries the distinction. Keep model names and dates independent of access state. | Verify all five records in print and on screen. Unknown future statuses use a neutral fallback. Test the actual text/background contrast and color-independent comprehension. Combine with NQ34. |

The cover’s blue approval mark represents the deceptive appearance of a malicious update. The rust update symbols in the closing server artwork already identify the same package repeating across machines. Retain both. Simulated infographic and illustration specialists checked these meanings against the six editorial images.

[Color study with the original PR panel and proposed swatches](../qa/sprint-12-color-study.png). The forest green sample `#21633F` against cream `#F6E5C7` measures 5.80:1 for flat colors. Final textured glyphs still need visual proofing. Estimated effort is ½–1½ hours for the isolated PR-art adjustment and its proofs. Allow another ½–1 hour each for timeline and digest state cues when their respective components are revised.

## Core scope

| Item | Live observation and proposed change | Acceptance | Estimate |
| --- | --- | --- | --- |
| **NQ32 · Show the outage milestones together** | The timeline gives customer impact, recovery, formal closure, and publication equal visual weight. Show the three operational milestones across the wide reading column. Put the November 20 report date beneath them, and keep a vertical list on narrow screens. A browser trial reduced the figure from 412 to 314 CSS pixels at both wide sizes and from 593 to 535 at 375 px. | Keep all four dates and their source records. Keep the 23 hr 50 min interval attached to November 12 at 16:20 through November 13 at 16:10 UTC. Preserve formal closure on November 14 at 04:15 and the date-only precision of the publication. Check chronological reading order, native 200% zoom, and the actual PDF. | 1–2 h |
| **NQ33 · Make four evidence titles reachable by heading navigation** | All three workflow titles and the outage timeline title are styled as headings and rendered as plain divs. At 375 px, the outage timeline and workflow occupy a combined 1,152 CSS pixels with neither title in the heading list. Use level-three headings with the existing names, IDs and appearance. | A heading list exposes each title beneath the right story. Listen in NVDA or VoiceOver, confirm each figure keeps its accessible name, and inspect the exported PDF outline for all previous destinations and an intelligible hierarchy. | 1–2 h |
| **NQ34 · Give each model one provider attribution** | All five rows say the provider twice, for example “OpenAI” immediately above “OpenAI announcement.” Use the existing publisher-named link as the attribution where it unambiguously identifies the provider. The trial reduced the five-row digest from 1,826 to 1,690 CSS pixels on mobile and from 922 to 786 on wide desktop. | Preserve all five model names, providers, dates, changes, access terms and source URLs. Keep model-specific accessible link names and 44 px web targets. A record with a generic or third-party source must continue to show its provider explicitly. Verify each PDF source annotation. | 1–2 h |

[Compare the published timeline and browser prototype](../qa/sprint-12-timeline-comparison.png). The savings above describe rendered geometry. Reader task time and preference were not measured.

## If capacity permits

- **NQ35 · Quiet decorative workflow arrows.** The earlier NVDA transcript announced “right arrow” between already numbered steps. The live accessibility tree exposes seven decorative connectors across the three figures. In a temporary Chrome test, empty spoken alternatives on those connectors preserved the rendered first sequence pixel-for-pixel at 375 and 1920 px and kept the three meaningful outage relationships. Acceptance requires fresh speech output confirming step order, the two named forward connections and the return loop. While proofing color, check whether the noninteractive step numerals read more clearly in each category’s accent. Estimated effort ½–1½ h. [Prior speech evidence](../qa/sprint-11-nvda.json)
- **NQ36 · Shorten the route from the web contents to the lead story.** Beneath the four topic links, the issue introduction repeats the topics and lists the final two in a different order. Suppressing this paragraph on screen moved the lead story start from 1,178 to 1,011 CSS pixels at 375 px and from 849 to 742 at both wide sizes. Keep the introduction in print, where the web contents are absent. Confirm all four topic jumps and keyboard return paths still work. Estimated effort ½–1 h.

## Specialist review

| Simulated role | Contribution |
| --- | --- |
| Editorial / Publication Designer | Checked contents order, article flow, the role of the introduction in print, and where each feature ends. |
| Art Director | Compared wide-screen timeline composition to the existing horizontal treatment in the PDF. |
| Visual Designer | Reviewed category accents, link cues and workflow numerals across the three stories. |
| Editorial Illustrator | Reviewed the cover, original feature illustrations, video poster and three closing illustrations at mobile and wide sizes. The panel recommends keeping the approved artwork. |
| Information / Infographic Designer | Distinguished operational milestones from report publication and preserved the scope, units and qualifiers of each closing statistic. |
| Typographer | Reviewed titles, print hierarchy, narrow-screen wrapping and the repeated provider/source lines. |
| Design Systems Designer | Identified the reusable figure-title change and the provider-label fallback required for future issues. |
| Accessibility Specialist | Checked heading structure, native zoom, source targets and the distinction between visual connectors and meaningful relationships. |

## Published baseline and limits

- **Mobile.** At 375×812 the full issue fit horizontally. The model digest was 1,826 CSS pixels tall. Its five records and the final sources for all three features were present.
- **Wide desktop.** Inspected the cover, all three features, Lab video and digest at 1920×1080 and 2560×1440. The reading column measured 1,216 CSS pixels at both widths. The browser trial also fit at the 1024 px timeline breakpoint.
- **Native 200% zoom.** A 1280 px Chrome window reflowed to a 640 CSS pixel viewport with matching document width. The current evidence titles were absent from heading navigation at this size as well.
- **Actual PDF.** Freshly downloaded and rendered all four pages. The PDF retained ten bookmarks, 18 link annotations, all six editorial illustrations including the cover, and five model records.
- **Promotional thumbnails.** All four live 300×158 PNGs matched the published files. The issue and story titles, illustrations and five model names remained visible at native size.

The live HTML and PDF matched the release files byte-for-byte. This was a simulated specialist review in controlled Chrome sessions, including an emulated phone viewport. The speech recommendation combines prior actual NVDA output and a new browser accessibility-tree trial. Audience behavior, physical-device performance, and cross-reader speech behavior remain unmeasured. The prototype was applied only in review sessions.

[Published issue](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/) · [Published PDF](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/common-devops-november-2026-current.pdf)
