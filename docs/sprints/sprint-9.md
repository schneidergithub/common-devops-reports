# Newsletter Sprint 9

Date: December 3, 2026. Status: released. Base: merged Sprint 8 `c1afcab`. Commitment: NQ18, NQ19, NQ21 and NQ22.

## Planning and refinement

Keep the follow-on bounded to supporting actions, story distribution, measured image delivery and archive discovery. The same 19 simulated design perspectives inform this increment. Funnel/e-commerce/interaction prioritize reading links before compact supporting actions; growth/merchandising/wayfinding prioritize an understandable archive and an existing channel; paid-media/ad-creative/packaging/brand prioritize recognizable story cards at real thumbnail size; frontend/UI/design engineering prioritize measured improvements and reviewable exports. UX/presentation/visual/exhibition/design systems review the integrated reading sequence. These are AI-assisted reviews, not human research.

## Delivered candidate

- “Browse issues” and “PDF edition” distinguish supporting actions from story links. Both archive entry points share scoped CSS, the latest issue marker, all four November topic links, monthly dates and clear read/PDF labels. Historical issue designs remain scoped separately.
- Four sharing assets use the existing template: monthly cover, Microsoft outage, Terminal-Bench-Science and the five-model bulletin. Story images use contain fitting; their full compositions remain. Optional `promotions` records derive exact titles/art/anchors from source content. The reuse package maps each image to its destination. No posts were sent.
- Screen-only WebP variants at 640, 960 and original widths preserve original files, composition and print sources. The source/appearance contracts explicitly cover reviewed derivatives. The authoring helper reproduces quality-85, method-6 variants with Lanczos sizing; no cropping/upscaling.
- A discreet archive link uses the existing https://www.youtube.com/@commondevops channel. Verified December 3: HTTP 200 and page title “commondevops - YouTube”; prior September/October links establish continuity. It does not promise every newsletter appears there. No email/RSS channel was invented and no subscribe/sales UI was added.

## Measured performance

Baseline is Sprint 8 `c1afcab`, compared with the Sprint 9 candidate. Three cold fresh-browser samples per viewport, plus a separate full-image profile; Chrome 158.0.8127.89, unthrottled localhost, external fonts/embeds blocked. Body-byte counts include first-party HTML/CSS/images, not HTTP headers.

| Viewport | Initial body bytes, before → after | Full-issue body bytes, before → after | Full-issue reduction | Median observed LCP, before → after |
| --- | --- | --- | --- | --- |
| Desktop | 380,788 → 215,613 | 972,368 → 279,601 | 71.2% | 52 → 56 ms |
| Mobile | 129,034 → 129,773 | 911,996 → 219,229 | 76.0% | 60 → 64 ms |

Initial mobile bytes increased by 739 because of responsive markup/style overhead; body images remain lazy until approaching the viewport. Desktop initial request count remains five and mobile four. Observed initial-window CLS is zero in both versions. LCP samples overlap and are noisy; the candidate median is 4 ms higher in each case. We claim measured byte reduction, not faster perceived loading or improved engagement. No real-user, mobile-device, throttled-network, remote-font or full-session performance result is implied. The existing two web fonts remain; this evidence does not justify a font rewrite. Raw samples and methods are in the before/after JSON records. Original-main measurements are retained separately.

## Review and corrections

The initial browser thumbnail export produced repeated horizontal strips in two cards; a later model full-size capture also showed a stale strip. Final export disables GPU compositing, waits for settled paint and derives thumbnails directly from the full PNG pixels using pinned Pillow. The corrected four full-size cards and thumbnails were inspected. A print check also found Chromium retained a cached 640px picture candidate across media changes; the exporter now removes screen-only picture sources, awaits decoding, and verifies original print selections. Embedded artwork dimensions are 960×1200, 1200×800 and 1536×1024. Every final PDF page is pixel-identical to Sprint 8. This was an observed defect, not an assumed risk.

All four actual PDF pages remain pixel-identical to the accepted Sprint 8 proof. The cover, both body illustrations, category colors, tints, direct cost sentence, prior removals, five full model records and two final feature sources remain intact. The PDF has four pages, 18 links, no blank pages and no local preview URLs. Final checks include 27 tests, five-page responsive/contrast/focus/download checks at nine widths (320, 375, 640, 768, 960, 1280, 1440, 1920 and 2560px) and separate 200% text, draft rehearsal, eight reader journeys, static checks and export provenance.

Local Playwright 1.60.0 and pypdf 7.2.0 differ from CI pins 1.62.0 and 6.21.4; CI remains the publication gate. 640 CSS pixels models 1280px-at-200% reflow; browser-menu zoom is not automated. The tests are not full accessibility certification. Live video playback and actual reader comprehension were not evaluated.

Local checks passed, including 27 tests, all five pages at nine viewport widths, complete draft rehearsal, eight reader journeys and 18-source/9-artifact provenance. Wide visual review at 1920/2560 accepted the opening, illustrated feature, digest and both archive layouts: bounded reading width, centered alignment, proportional artwork and no clipping. [PR #30](https://github.com/schneidergithub/common-devops-reports/pull/30) passed [quality run 47227402135](https://github.com/schneidergithub/common-devops-reports/actions/runs/47227402135) and merged as `6b88e18`. Main quality run 47227671872 and [Pages deployment 47227670309](https://github.com/schneidergithub/common-devops-reports/actions/runs/47227670309) passed. Live verification records the deployed HTML, CSS, PDF, both archive indexes and three story-specific cards matching the merged revision byte-for-byte. Live mobile and 1440/1920/2560 desktop reflow, all loaded illustrations, category colors, five model records, two final sources per feature, four archive topics and the existing YouTube destination passed. See [live evidence](../qa/sprint-9-live.json).

## Retrospective

Measure the dominant payload before changing infrastructure. Image variants delivered a large reproducible byte reduction without changing print/art originals. Actual asset inspection caught a compositor defect absent from layout measurements; keep both checks. The next real reader study can test comprehension and archive discovery; this increment makes no engagement claim.
