# Newsletter Sprint 5

Date: December 3, 2026. Status: released; stakeholder refinements carried into Sprint 6.

## Planning

Goal: make the current issue easier to scan and read by simplifying repeated borders, removing duplicate explanations, and composing the PDF around related reading units.

Commitment: NQ01, NQ02, NQ03, NQ04, and NQ11 from the [design quality backlog](design-quality-backlog.md). The stakeholder approved this increment and the following two sprints. The AI-assisted team assigns frontend/art direction to layout, editorial/technical SME to copy, and independent QA/art direction to proofing. The delivery lead integrates the increment and verifies release.

## Refinement decisions

- Use one restrained article boundary and open explanatory figures. Keep table rules and meaningful diagram connectors.
- Add concise topic navigation without another enclosing panel.
- Retain the direct research-cost sentence and remove duplicate cost/count metric cards. Update the reader exercise to follow the sentence's adjacent method link.
- Consolidate print presentation in the dedicated stylesheet and render one, two, or three metrics according to their actual count.
- Keep the short takeaway group together and inspect each page ending with the next page opening.
- Preserve the three-story factual selection during this sprint. Verified monthly release records enter Sprint 6.

## Review plan

Run the deterministic build and link checks, then use the candidate quality workflow for responsive captures and fresh exports. Inspect every PDF page and a desktop/mobile proof set. Independent art/QA review must accept the actual candidate output. Commit the reviewed PDF and sharing image with provenance before merging.

## Sprint review and release

Candidate `49bfbc3` passed export, static, responsive, rehearsal, and reader checks in [quality run 47214760896](https://github.com/schneidergithub/common-devops-reports/actions/runs/47214760896). The distribution gate correctly rejected the previous PDF until the reviewed replacement and source manifest were committed.

The AI-assisted review inspected all three PDF pages, desktop/mobile captures, 200% text, and the sharing preview. It found one mobile crop defect; the final candidate restores the native 4:3 framing. Final PDF pages 1 and 2 are pixel-identical to the inspected first proof; page 3 was reinspected after the final copy edit. The PDF is three pages versus the five-page baseline. The 375px capture is 7,260px tall versus 9,832px. These are composition measurements, not reading-speed claims.

Delivery: [pull request #26](https://github.com/schneidergithub/common-devops-reports/pull/26). [Final quality run 47215385932](https://github.com/schneidergithub/common-devops-reports/actions/runs/47215385932) passed. The PR merged as `a843632`; [Pages deployment 47215697878](https://github.com/schneidergithub/common-devops-reports/actions/runs/47215697878) and the main quality run passed. Live browser inspection confirmed the deployed v2 layout and loaded cover.

Subsequent stakeholder review rejected removing the two body illustrations and reducing color. Sprint 6 restores both illustrations and useful color accents. The stakeholder also directed the public issue to omit takeaways, reporting notes, counting detail, and the repeated footer, replacing feature source clutter with two concise links. These refinements supersede the earlier visual acceptance choices; the supporting material remains in the repository.

## Retrospective

The proof gate caught a real crop defect that functional checks did not. For Sprint 6, establish the data contract before parallel authoring, and review dense new components at mobile and print sizes as soon as the first candidate renders. Maintain source-hash provenance so a prose or stylesheet change cannot reuse an unreviewed PDF.
