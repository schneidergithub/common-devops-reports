# Sprint 20 · Wider story text and illustrations

All three November features use the security workflow as their width reference. Introductory and follow-up paragraphs and the illustrated ending share both edges of that box. On narrow screens, the illustration fills the space beneath the finding. Above 36rem it sits beside the finding. Both source links follow the panel.

| Viewport width | Workflow | Paragraph, before → after | Ending panel, before → after | Illustration, before → after |
| --- | --- | --- | --- | --- |
| 390px | 342px | 342 → 342px | 342 → 342px | 192 → 302px |
| 768px | 690px | 690 → 690px | 690 → 690px | 208 → 260px |
| 1920px | 1024px | 749.5 → 1024px | 750 → 1024px | 192 → 384px |

These are rounded browser measurements from the previous public issue and the release candidate. The same browser tab was resized through 28 settings from 320 × 568 to 3440 × 1440, including phone rotation and both sides of the illustration breakpoint. Every paragraph and illustrated ending aligned to the workflow within one CSS pixel. No horizontal overflow was observed.

The simulated visual design reviewer found the Microsoft finding wrapped to seven lines when the candidate switched to two columns at 481px. Stacking through 576px gives the text and artwork the full inner width at that size. At desktop the 768px original images supply two source pixels per displayed CSS pixel. The longer paragraphs can exceed 100 characters per line on wide displays.

This increment publishes the web layout. The issue keeps its previously reviewed PDF and sharing assets. Mobile verification used browser viewports.

## Publication

[PR #56](https://github.com/schneidergithub/common-devops-reports/pull/56) merged after the release check passed. The [main quality run](https://github.com/schneidergithub/common-devops-reports/actions/runs/47285575620) and [Pages deployment](https://github.com/schneidergithub/common-devops-reports/actions/runs/47285575683) succeeded for `b933f4daa1ca`. The public HTML, its linked screen stylesheet and all three closing illustrations matched the release files.

The browser measured the same widths on the live site as in the candidate at all 28 sizes. Every feature paragraph and ending shared both edges of the workflow box. The independent WebKit check covered 12 resizes through 3440px. At 481px the Microsoft finding wrapped to four lines, compared with seven in the first candidate. [Mobile capture](../qa/sprint-20-390.jpg) · [Wide desktop capture](../qa/sprint-20-1920.jpg) · [Live measurements](../qa/sprint-20-live.json)
