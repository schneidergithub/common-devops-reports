# Sprint 15 design review and Sprint 16 recommendations

December 4, 2026. Simulated senior frontend, UI and UX reviewers inspected the [live November issue](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/) on phones and wide desktops. The review included 320, 375, 1920 and 3440 CSS pixels. Phone sizes used Chrome emulation. The UX reviewer also compared grayscale views of the cover, stories, workflows, video and digest. No participant or eye-tracking study was conducted.

## Story endings and section spacing

Keep the Sprint 15 section spacing. On mobile, the dark panel closes the story, two sources follow, and the next category rule marks the transition. All six source targets measured at least 44 pixels tall. At 1920 and 3440 pixels each dark panel measured 750 × 160 pixels, with a 192 × 128 illustration and sources alongside. The findings, step numbers, incident markers and written digest statuses remained distinguishable in grayscale. On the live issue, workflow accent contrast against its tint ranged from 6.61:1 to 7.28:1.

## Workflow redesign · NQ42 and NQ43

In the live Microsoft diagram the return line begins 46.5 pixels below the “Traffic reroutes” description. A first candidate added a dot and refined the small arrows between text columns. After stakeholder review, the design team replaced the detached arrows with a continuous route between numbered stops. Each circle marks the origin of the next connection. Headings and explanations sit beneath their stops on desktop and to their right on phones. Decorative connectors are excluded from speech and keyboard focus.

The desktop return travels above the three stops, with “Adds load” written on the line and an arrowhead at step 1. On mobile, the forward path runs vertically and the figure closes with “Back to step 1. Rerouted requests added load to the remaining gateways.” The two named forward relationships remain available to assistive technology.

The team compared Lucide ArrowRight and MoveRight at reading size. ArrowRight’s larger head was easier for the reviewers to distinguish beside a numbered stop. One locally bundled icon provides the directional tips. The diagrams retain the article category colors. [Lucide ArrowRight](https://lucide.dev/icons/arrow-right) · [Lucide MoveRight](https://lucide.dev/icons/move-right)

[Before and after on wide desktop](../qa/sprint-16-workflow.jpg) · [375-pixel phone view](../qa/sprint-16-mobile.png)

The web candidate was measured at ten widths from 320 to 3440 pixels, including 900 and 901 on either side of the layout change. All seven connectors ended four pixels from the next stop, and the overhead return aligned within one pixel of the originating and receiving stops. Chrome’s forced-color view retained the numbers, lines and arrowheads. The four regenerated PDF pages matched Sprint 15 at 144 dpi. All eight promotional PNGs matched byte for byte.

## Further Sprint 16 recommendations

| Priority | Proposed change | Acceptance | Estimated effort |
| --- | --- | --- | --- |
| 1 · NQ44 | End the desktop Microsoft incident timeline at the closure checkmark. At 1920 pixels the horizontal rule continues roughly 325 pixels beyond “Incident declared resolved,” suggesting another event. | The line meets the last checkmark and stops. All three milestone labels and the separate publication date remain visible. Compare the existing mobile ending. | 20–40 minutes |
| 2 · NQ45 | Give the video button an accessible name beginning with its visible label, “Play discussion.” It currently starts with “Play video.” | Check the button name and activate playback from the keyboard. Preserve the original poster and video title. | 15–30 minutes |
| 3 · NQ46 | Try left-aligning the three illustrations beneath their claims on phones. At 375 pixels the claim starts 20 pixels inside the panel and the illustration begins about 68 pixels in. Keep the current 192-pixel width for the small green checks. | Compare all three endings at 320, 375 and 390 pixels. Choose the alignment that groups each finding with its illustration most clearly. | 20–40 minutes |

Effort estimates include focused proofing. NQ42 and NQ43 are implemented in the review branch. NQ44 through NQ46 are proposals. The mobile illustration alignment is an optical preference to test.
