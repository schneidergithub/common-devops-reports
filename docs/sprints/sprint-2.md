# Newsletter Sprint 2

Date: December 3, 2026.

Status: implementation and review in progress.

## Planning

Goal: establish a reusable, readable newsletter structure across screen sizes while preserving the published archive.

The team selected NL-06 through NL-09. Frontend implementation, independent QA, and editorial review run as separate AI-assisted workstreams. The existing static GitHub Pages repository remains the publishing system. The increment uses a shared stylesheet and template with issue content in JSON; it introduces no application framework.

Stakeholder feedback added a writing constraint: use direct prose and place detailed research counting rules in the method notes. The main cost sentence becomes: "The 124 trial entries with reported costs totaled $569.47."

| Story | Increment | Status |
| --- | --- | --- |
| NL-06 Visual style | Documented type, spacing, reading width, captions, links, and category accents | In progress |
| NL-07 Reusable template | Content-driven issue generation with optional Lab, brief items, metrics, sources, and navigation | In progress |
| NL-08 Accessible reading | 320/375/768/1280 viewport checks, keyboard focus, enlarged text, contrast, and readable visual equivalents | In progress |
| NL-09 Archive compatibility | Shared navigation and scoped improvements preserving September/October context, assets, downloads, and anchors | In progress |

## Implementation checkpoints

The local environment lacks a usable Chromium executable. The standard Playwright browser download returned HTTP 403. Browser QA is therefore being run in GitHub Actions, with screenshots and machine-readable results preserved for review. A passing script alone does not replace visual inspection or establish complete accessibility conformance.

The quality workflow uses read-only repository permissions and pinned GitHub Action revisions. The automated checks are introduced here to satisfy Sprint 2's release gate and will be consolidated in Sprint 4.

## Review, release, and retrospective

Pending the completed increment and observed QA results.
