# Sprint 10 review and proposed Sprint 11

December 3, 2026 · Reviewed public release `a99865a` and closeout `fe9c6e1` · Approved for Sprint 11 · [Delivery record](sprint-11.md)

**Commit NQ28 and NQ29 first.** Both address problems visible during real reader actions. Temporary browser changes reproduced the improvements on the live issue. Estimated implementation and focused proofing total 1½–3 person-hours.

| Proposed item | Observed behavior | Acceptance | Estimate |
| --- | --- | --- | --- |
| **NQ28 · Keep the opening still while fonts load** | At 375×812 the issue date moved up 35 CSS pixels and the contents links rose about 31. In paired browser runs with font delivery delayed by 650 ms, matching the fallback font more closely to the branded display face reduced the opening layout-shift score from 0.243 to 0.038 at 375 px, from 0.235 to 0.001 at 768 px, and from 0.260 to 0.001 at 900 px. Both versions stayed below 0.004 at 1920 and 2560 px. | In repeat cold and delayed-font runs, target an opening score of 0.10 or less at 375, 768 and 900 px. Check readability with remote fonts blocked, the final branded face with fonts available, and the cover and contents at wide desktop and 200% zoom. | 1–2 hours |
| **NQ29 · Land shared digest links near the top on tall desktops** | The digest heading landed 83 px from the top at 375×812, 217 px at 1920×1080, and 577 px at 2560×1440. At the widest size, 519 px of the preceding Lab feature appeared before the digest section. Focus reached the correct target in every case. Reserving space only when the last section was targeted moved the heading to 82 px at 2560×1440. | Direct entry and the cover contents link put the digest heading within the first 100 CSS pixels at all three sizes. Keyboard return still focuses contents. Check ordinary scrolling, browser Back, 200% zoom and the four-page PDF. | ½–1 hour |

The [live digest](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/#model-releases) and [released stylesheet](https://github.com/schneidergithub/common-devops-reports/blob/fe9c6e1/assets/newsletter.css) are the reference points for these changes.

## If capacity permits

| Proposed item | Evidence and acceptance | Estimate |
| --- | --- | --- |
| **NQ30 · Repair two PDF bookmarks** | The PDF outline displays “security updateran” and “OPSSHIELD’scPGuard”. The visible headings are correct. Use the source heading text for the bookmark labels and retain their destination positions. Check all ten bookmarks, four rendered pages and 18 links in the exported file. | 1–2 hours |
| **NQ31 · Check repeated workflow descriptions with a screen reader** | Chrome exposes the same relationships as both a figure description and a separate list in each of the three workflows. Listen to one figure end to end in VoiceOver or NVDA. If it repeats, expose the relationships once and verify that the step order, branches and feedback loop remain understandable across all three figures. | 1–2 hours including the listening check |

The [actual PDF](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/common-devops-november-2026-current.pdf) and [workflow markup](https://github.com/schneidergithub/common-devops-reports/blob/fe9c6e1/scripts/build_issue.py#L462) support these findings. The browser accessibility tree identifies a possible listening problem. No human screen-reader session was conducted for this review.

## Portfolio archive handoff

The portfolio’s monthly collection lists seven issues from April through October. Each card leads to LinkedIn. The collection has no route into the maintained reports archive or its November edition. A direct maintained-archive link and a November entry would let readers reach either in one action. Keep the existing historical destinations and test both new links by keyboard at mobile and wide sizes. This belongs to the portfolio site owner. Estimated effort is ½–1 hour once the owning source is confirmed. [Portfolio collection](https://www.aaronschneider.org/articles/#monthly-reviews) · [Maintained reports archive](https://www.aaronschneider.org/common-devops-reports/)

## What passed

- Fresh downloads of the public HTML, PDF and all four promotional thumbnails matched the reviewed repository files. On mobile at 375×812 and wide desktop at 1920×1080 and 2560×1440, the issue fit horizontally. The wide reading column remained 1216 CSS pixels. All four November topic links and their keyboard return routes worked at the tested mobile and 1920 px sizes.
- All four PDF pages retained the cover, both body illustrations, category colors and five complete model records. The ten bookmarks landed on the intended headings. All five model names, providers and dates were legible in the actual 300×158 thumbnail, and the other three cards retained their headlines and artwork. Keep the approved card and print typography for this sprint. [Model thumbnail](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/assets/november-share-models-thumbnail.png)

## Review team and evidence limits

| Simulated perspectives | Review focus |
| --- | --- |
| Interaction Designer, UX Researcher, Landing Page Designer, Funnel Designer, Growth Designer, Digital Merchandiser, E-commerce Designer, Exhibition Designer, Environmental Graphic Designer | Story entry, keyboard return, continuity between collections, and wayfinding |
| Design Systems Designer, Frontend Developer, UI Engineer, Design Engineer | Font loading, viewport geometry, anchor behavior and accessibility-tree inspection |
| Presentation Designer, Visual Designer, Brand Identity Designer, Packaging Designer, Paid Media Designer, Ad Creative Designer | PDF pages and outline, thumbnail-size reading, artwork and publication identity |

Browser results came from controlled Chrome sessions, including mobile-sized viewports. The layout-shift scores describe those sessions. Physical-device behavior, audience-wide performance, engagement and reader comprehension remain unmeasured. All effort ranges are planning estimates.
