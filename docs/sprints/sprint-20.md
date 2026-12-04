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
