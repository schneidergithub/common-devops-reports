# Newsletter design quality backlog

Approved December 3, 2026. This continues the completed four-sprint roadmap with three AI-assisted delivery increments. The stakeholder authorized implementation, review, and release of Sprints 5 through 7.

The [full backlog](https://chatgpt.com/space/page_cc6d3fa24a808191af5489891a6b3367) contains the original review, detailed acceptance criteria, and planning estimates. This repository record maps delivery to source and release evidence. NQ01–NQ12 are complete through PRs #26, #27 and #28; NQ13–NQ22 are approved for Sprints 8–9; the three sprint records contain review, retrospective and live release evidence.

## Delivery board

| Story | Outcome | Sprint | Role owner | Status |
| --- | --- | --- | --- | --- |
| NQ01 | Simplify separators and surfaces | 5 | Frontend and art direction | Done · PR #26; stakeholder corrections in PR #27 |
| NQ02 | Strengthen hierarchy and topic navigation | 5 | Editorial, marketing, frontend | Done · PR #26; stakeholder corrections in PR #27 |
| NQ03 | Remove repeated explanations | 5 | Editor and technical SME | Done · PR #26; stakeholder corrections in PR #27 |
| NQ04 | Compose the PDF as a publication | 5 | Frontend, newspaper editor, QA | Done · PR #26; stakeholder corrections in PR #27 |
| NQ11 | Add visual quality acceptance | 5 | QA and art direction | Done · PR #26; stakeholder corrections in PR #27 |
| NQ05 | Restore the monthly model digest | 6 | Editor, AI model SME, frontend | Done · PR #27 |
| NQ06 | Reusable timeline | 6 | Designer, frontend, subject SME | Done · PR #27 |
| NQ07 | Sequence, decision, and feedback workflows | 6 | Designer, technical SME, frontend | Done · PR #27 |
| NQ10 | Visual authoring playbook and examples | 6 | Editor, designer, frontend | Done · PR #27 |
| NQ08 | Comparison and key-fact formats | 7 | Editor and designer | Done · PR #28 |
| NQ09 | Illustration and caption standards | 7 | Art director and editor | Done · PR #28 |
| NQ12 | Complete draft production pilot | 7 | Editor, AI model SME, frontend, QA | Done · PR #28 |

| NQ13 | Story-specific contents and return navigation | 8 | Interaction, UX, wayfinding | Done · PR #29; live verified |
| NQ14 | Earlier opening discovery | 8 | Landing page, visual, funnel | Done · PR #29; live verified |
| NQ15 | Editorial typography and alignment | 8 | Visual, presentation, UI | Done · PR #29; live verified |
| NQ16 | Aligned model bulletin; all five records intact | 8 | Presentation, merchandising, frontend | Done · PR #29; live verified |
| NQ17 | Recurring publication identity | 8 | Brand, packaging, exhibition | Done · PR #29; live verified |
| NQ20 | Focused visual regression guards | 8 | Design engineer, systems, UI | Done · PR #29; live verified |
| NQ18 | Reading, PDF, archive action hierarchy | 9 | Funnel and e-commerce | Implemented; release checks pending |
| NQ19 | Story-specific sharing assets | 9 | Paid media, ad creative, growth | Implemented; release checks pending |
| NQ21 | Measured loading optimization | 9 | Frontend and design engineer | Implemented; release checks pending |
| NQ22 | Archive discovery and existing follow channel | 9 | Growth and merchandising | Implemented; release checks pending |

## Sprint goals and planning estimates

- **Sprint 5:** improve the current web/PDF reading experience and introduce a visual proof gate; 13–22 person-hours forecast.
- **Sprint 6:** deliver reusable monthly releases, timelines, and workflows through the existing JSON/Python/CSS publishing path; 16–23 person-hours forecast.
- **Sprint 7:** standardize comparisons and artwork, then execute the next-issue draft pilot; 7–11 person-hours forecast.

These ranges are planning estimates, not measured labor or elapsed calendar sprints. Each iteration records its own planning, refinement, implementation, review, release, and retrospective.

The [executed pilot review](../qa/production-pilot-2026-12-03.md) records prioritized defects, actual authoring/review/automation intervals, and a provisional 30–60 minute monthly AI-assisted assembly/QA allowance after verified copy and approved art are ready. The next three real issues will refine that operational allowance; it is separate from the implementation estimates above.

## Definition of done

1. The editor gives narrative, visuals, captions, and statistics distinct jobs and preserves the stakeholder's direct wording and approved removals.
2. The relevant SME verifies facts, dates, model availability, metric scope, and diagram connections.
3. Frontend and QA preserve semantic text, keyboard use, narrow-screen reflow, downloads, and draft isolation.
4. Art direction reviews actual desktop/mobile captures, every PDF page, and page transitions for the candidate revision.
5. Reviewed exports and provenance are committed with the matching generated HTML.
6. The release has a passing quality run, successful Pages deployment, and live verification.

## Scope decisions

Model-release records hold facts once; the digest and timeline render those records. The digest can ship before the timeline renderer. November source leads are checked against primary announcements before publication. The pilot uses a bounded set of verified November releases and clearly identified draft material, outside the public archive.

The visual review gate complements the existing functional suite. Extend tests only for new behavior or a concrete regression risk. Use the existing rehearsal path for component specimens and the production pilot.
