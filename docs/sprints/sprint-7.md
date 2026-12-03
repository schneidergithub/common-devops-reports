# Newsletter Sprint 7

Date: December 3, 2026. Status: accepted for release; deployment verification pending.

## Planning

Goal: complete the comparison and illustration standards, then prove the complete next-issue production path. Commitment: NQ08, NQ09, and NQ12. The planning estimate is 7–11 person-hours; this is a forecast, not measured labor.

The AI-assisted team assigns the editor/designer the comparison specimen and visual brief, frontend the small semantic table renderer, independent QA the actual proof set, and the delivery lead production measurement, release, and backlog closure.

## Refinement

Use three synthetic record examples to show a passing case and the two independent missing-evidence cases. The decision workflow explains the rule, the comparison shows particular decisions, and the existing six/two metric group reports totals. Remove the redundant explanatory sentence. Keep the one/two/three key-fact specimens.

The illustration standard preserves the stakeholder’s approved images and useful colors. Record the purpose of every image, essential crop subjects, alt text, caption role, source/credit when known, and web/mobile/print inspection. The Microsoft artwork, timeline, and feedback diagram answer different questions and may coexist.

The complete pilot keeps December stories explicitly fictional and reuses the five verified November model records through a draft-only source reference. The original release window remains visible. The draft remains outside public report and archive paths.

## Review and release

[PR #28](https://github.com/schneidergithub/common-devops-reports/pull/28) contains the increment. Candidate `f447ce1` passes all functional stages in [quality run 47220887087](https://github.com/schneidergithub/common-devops-reports/actions/runs/47220887087): 20 tests, generated-output/static checks, responsive checks, the complete draft rehearsal and seven reader journeys. The distribution gate correctly waits for the reviewed PDF and matching source manifest.

The first proof exposed two concrete comparison defects: ordinary words and record identifiers fragmented at narrow/enlarged widths, and a small table split across PDF pages. The corrected renderer preserves native table semantics inside a named keyboard-accessible scroll region, uses readable column widths, and keeps the compact figure together in print. The reader journey reaches the right edge with keyboard input and a visible focus indicator, without widening the document.

Independent AI-assisted QA accepted the corrected proof after inspecting all five draft pages, page joins, 320/375 px and 200% text, both table ends, keyboard-scroll evidence and grayscale. All four published pages render pixel-identically to the accepted Sprint 6 PDF; approved images and color remain intact. The published PDF retains 18 links, no local preview URLs and no blank text pages.

The [pilot review](../qa/production-pilot-2026-12-03.md) and [measurement record](../qa/production-pilot-2026-12-03.json) retain the prioritized defect disposition and actual timings. Initial fixture authoring took 248 seconds of observed task span; standards/comparison/brief authoring took 587 seconds; visual reviews took 131 and 43 seconds. The corrected automated rehearsal took 5.236 seconds. These scopes are recorded separately. The provisional monthly allowance is 30–60 minutes for AI-assisted assembly and QA after verified copy and approved art are ready, including one bounded correction pass.

Final quality, merge, Pages deployment and live verification remain the release steps. NQ08, NQ09 and NQ12 have passed implementation and visual acceptance.

## Retrospective and handover

The pilot demonstrated why functional and visual acceptance need separate decisions: the first comparison passed structural checks but was hard to read. Actual mobile/PDF proofs identified the defects, and a focused keyboard journey verified the resulting scroll behavior. No blocking visual or reader-journey defect remains in the accepted proof.

The repeatable monthly path is now brief → verified records → shared components → automated checks → proof review → bounded correction → accepted exports → release verification. Preserve approved illustrations and useful color while simplifying separators. Keep synthetic production specimens outside the public archive. Record the next three real issues' assembly, review, correction and waiting intervals to refine the provisional monthly allowance.
