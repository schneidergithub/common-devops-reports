# Sprint 19 · Incident timeline and accessible reading order

The green checkmark aligns with the vertical line beside “Incident declared resolved.” The line extends to the marker on stacked layouts. At 1024 CSS pixels the timeline switches to a horizontal row. The Microsoft workflow now presents its three numbered steps, the explanation of repeated failures and the load-testing caption. The two repeated relationship labels were removed from the November issue data.

## Sprint review

| Simulated reviewer | Acceptance finding |
| --- | --- |
| Frontend developer and CSS specialist | Repeated resizing across the 1023/1024-pixel threshold restored the expected geometry in both directions. The horizontal timeline ended at closure. |
| UI and visual designer | Reviewed the painted checkmark in portrait, landscape and wide desktop. A short extension preserves the shape of the green check and visually attaches it to the timeline. |
| UX and accessibility reviewer | The feedback explanation appeared once after the three steps. Keyboard focus on an incident source survived resizing, and Tab and Shift+Tab still reached both sources. |

The candidate was checked in one loaded browser tab through 19 width–height settings from 320 × 568 to 3440 × 1440, including phone rotation and short desktop windows. At 1× pixel density the stacked timeline had two clear pixel rows between the painted line and checkmark, compared with eight or nine before the change. The page had zero horizontal overflow in all 19 settings. Mobile checks used browser emulation. Accessibility results describe browser reading order and keyboard interaction.

The 29-test suite, responsive checks and reader journeys passed. All four PDF pages matched the prior issue pixel for pixel at 144 dpi. The PDF retained its 13 bookmarks and 16 link destinations. All eight promotional images matched the previous release byte for byte. [Export record](../qa/2026-11-export-review.json)
