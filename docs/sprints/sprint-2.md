# Newsletter Sprint 2

Date: December 3, 2026.

Status: complete and deployed.

## Planning

Goal: establish a reusable, readable newsletter structure across screen sizes while preserving the published archive.

The team selected NL-06 through NL-09. Frontend implementation, independent QA, and editorial review run as separate AI-assisted workstreams. The existing static GitHub Pages repository remains the publishing system. The increment uses a shared stylesheet and template with issue content in JSON; it introduces no application framework.

Stakeholder feedback added a writing constraint: use direct prose and place detailed research counting rules in the method notes. The main cost sentence becomes: "The 124 trial entries with reported costs totaled $569.47."

| Story | Increment | Status |
| --- | --- | --- |
| NL-06 Visual style | Documented type, spacing, reading width, captions, links, and category accents | Done |
| NL-07 Reusable template | Content-driven issue generation with optional Lab, brief items, metrics, sources, and navigation | Done |
| NL-08 Accessible reading | 320/375/768/1280 viewport checks, keyboard focus, enlarged text, contrast, and readable visual equivalents | Done |
| NL-09 Archive compatibility | Shared navigation and scoped improvements preserving September/October context, assets, downloads, and anchors | Done |

## Implementation checkpoints

The local environment lacks a usable Chromium executable. The standard Playwright browser download returned HTTP 403. Browser QA is therefore being run in GitHub Actions, with screenshots and machine-readable results preserved for review. A passing script alone does not replace visual inspection or establish complete accessibility conformance.

The quality workflow uses read-only repository permissions and pinned GitHub Action revisions. The automated checks are introduced here to satisfy Sprint 2's release gate and will be consolidated in Sprint 4.

## Review, release, and retrospective

[PR 23](https://github.com/schneidergithub/common-devops-reports/pull/23) merged as `4da13e5961ea7e697af80b421e7c0f488512a259`. [GitHub Pages deployment 47200321873](https://github.com/schneidergithub/common-devops-reports/actions/runs/47200321873) succeeded.

The [final candidate quality run 47199358373](https://github.com/schneidergithub/common-devops-reports/actions/runs/47199358373) passed with Chrome 158.0.8127.88. It covered 12 viewport cases across November, October, and September at 320, 375, 768, and 1280 px; all three 200% text cases; keyboard focus and disclosure activation; and native research JSON/October PDF downloads. Five pages and 63 local references passed static checks; six validator regression cases and the research-cost audit passed.

The independent QA workstream inspected the archive screenshots and enlarged-text cases. The delivery lead inspected final November desktop, mobile, and enlarged-text screenshots, including the stakeholder's removal of the specified paragraph and link pair. No blocking defects remained. Solid-background contrast checks passed; the November gradient received a separate conservative color calculation and visual review.

Retrospective: reusing the runner's installed browser removed repeated browser-install setup and produced reviewable evidence. Shared CSS and a deterministic builder now keep article structure consistent. The next increment adds explanatory figures and exports using the same source. Sprint 4 will exercise complete reader journeys and a new-issue rehearsal; these checks do not constitute a human usability study or a complete accessibility audit.
