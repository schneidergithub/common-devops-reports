# Newsletter production pilot review

Date: December 3, 2026. Scope: NQ08, NQ09 and NQ12 in Sprint 7. The [pilot brief](../editorial/2026-12-pilot-brief.md) defines the content and visual choices; the [measurement record](production-pilot-2026-12-03.json) preserves timings, source hashes and artifact metadata.

## Pilot outcome

The complete December draft exercises three fictional features, three briefs, sequence/decision/feedback workflows, a six-event recovery timeline, one/two/three-value metric groups, a three-row comparison, and five verified November model records displayed as a November reference timeline. Its draft banner, synthetic-content labels and `noindex, nofollow` metadata remain visible. No December report or archive entry is published.

The comparison adds concrete inclusion decisions to the Lab feature. Its decision diagram explains the rule, its table shows selected records, and its metrics report population totals. The authoring standard now defines comparable units, denominators, time windows, missing values, image purposes, crops, captions, alt text and color retention.

The final functional candidate is `f447ce1c51d2d059e634b966de981cee9b83edf4`, exercised by [quality run 47220887087](https://github.com/schneidergithub/common-devops-reports/actions/runs/47220887087). All functional stages pass: 20 unit tests, generated-output/static checks, responsive acceptance, the complete rehearsal and seven reader journeys. The export gate requires the separately reviewed distribution files and manifest before release.

The reviewed PDF and source manifest then passed [final quality run 47221688342](https://github.com/schneidergithub/common-devops-reports/actions/runs/47221688342). [PR #28](https://github.com/schneidergithub/common-devops-reports/pull/28) merged as `1889aa1`; main quality and Pages deployment passed. Live inspection confirmed the restored artwork and colors, concise feature links and removed closing sections. The public PDF download matches the reviewed file's byte count and SHA-256 hash. The [Sprint 7 record](../sprints/sprint-7.md) contains the release identifiers.

## Prioritized defect disposition

P1 identifies a publication or reader-meaning blocker. P2 identifies a bounded composition defect. The table includes the earlier findings that shaped the production rules used by this pilot.

| Priority | Observed defect | Correction and evidence | Disposition |
| --- | --- | --- | --- |
| P1 | Simplification removed body illustrations and useful color that the stakeholder wanted retained | Sprint 6 restored Microsoft and TBS artwork, category accents, tinted figures and colored facts; live and PDF inspection confirmed them | Resolved in PR #27 |
| P1 | Public takeaways and audit notes exceeded the stakeholder's requested reader-facing scope | November display flags suppress those sections and the repeated footer; each feature ends with two links; details remain in the repository | Resolved in PR #27 |
| P1 | A date-only event could interrupt validation between two timed events and allow backward chronology | Preserve the last timed instant across date-only entries; focused regression test | Resolved in PR #27 |
| P1 | Comparison words and record identifiers fragmented at 320/375 px and 200% text | Preserve readable column widths and normal word wrapping inside a named, focusable local scroll region; native headers remain; keyboard journey reaches the right edge | Resolved in the accepted PR #28 proof |
| P2 | The mobile cover crop clipped essential artwork | Retain the supplied mobile image at its native 4:3 ratio | Resolved in PR #26 |
| P2 | A Microsoft source row was stranded across a PDF page break | Keep the metric and source row together through the print break rule | Resolved in PR #27 |
| P2 | The draft model heading/reference label separated from its entries | Keep the compact model module together in print | Resolved in PR #27 |
| P2 | The small comparison split across draft PDF pages 2 and 3 | Keep the title, basis, three rows, caption and source together; retain repeated headers for longer tables | Resolved in the accepted PR #28 proof |

The first Sprint 7 visual review rejected the comparison even though functional checks passed. The corrected proof places the complete comparison on draft page 3. The 375 px reader journey scrolls from 0 to 107 px using the keyboard, with a 3 px focus outline and a 375 px document width. Paired screenshots show both ends of the table. Print removes the scrolling constraints.

## Proof coverage

The proof set contains 4 published PDF pages and 5 draft pages. All published pages render pixel-identically to the accepted Sprint 6 PDF when both files use the same renderer and settings. The published PDF has 18 links, no local preview URLs and no blank text pages. The draft has 22 links and no local preview URLs or blank text pages.

Independent AI-assisted review covers every draft page, page transitions, narrow and enlarged text, model/reference grouping, grayscale diagram meaning and sharing previews. The published sharing image retains the previously accepted hash. Functional and visual acceptance are recorded separately; this review is an internal AI-assisted exercise.

Final corrected-proof visual disposition: **accepted**. Independent QA recorded the focused corrected review from 22:48:40 to 22:49:23 UTC (43 seconds). Both comparison defects are resolved; no blocking visual defect remains.

## Measured task spans

| Segment | Recorded interval or run | Observed elapsed time | Measurement scope |
| --- | --- | ---: | --- |
| Initial draft authoring | 22:18:04–22:22:12 UTC | 4 min 8 sec | AI-assisted fixture authoring and validation, including interleaved stakeholder corrections |
| Standards, comparison and brief authoring | 22:28:39–22:38:26 UTC | 9 min 47 sec | AI-assisted editorial work, including one-time standards and coordination |
| First Sprint 7 visual review | 22:41:49–22:44:00 UTC | 2 min 11 sec | Actual proof inspection that found the two comparison defects |
| Corrected visual review | 22:48:40–22:49:23 UTC | 43 sec | All draft pages, affected joins, narrow/enlarged comparison, keyboard evidence and grayscale |
| First Sprint 7 automated rehearsal | Run 47219729350 | 8.364 sec | Copy existing fixture, build, static checks, browser checks and export |
| Corrected automated rehearsal | Run 47220887087 | 5.236 sec | Same automated stages after the comparison correction |

The corrected rehearsal comprises 0.018 sec copying, 0.039 sec building, 0.103 sec static checking, 3.869 sec browser checking and 1.204 sec exporting. Recorded stage rounding can differ slightly from the total. It leaves shared source files unchanged.

These are selected elapsed task spans. They do not measure human labor or the complete production calendar. The automation excludes authoring, research, dependency installation, queue time and visual review. Comparison correction implementation time was not independently timed.

## Monthly planning allowance

Allow **30–60 minutes for AI-assisted assembly and QA** of an issue with three features and four to six model records after verified copy and approved artwork are ready. This provisional allowance includes one bounded correction cycle:

| Activity | Planning allowance |
| --- | ---: |
| Assemble verified stories and records in the established formats | 10–20 min |
| Generate outputs, run checks and inspect web/PDF/share proofs | 10–20 min |
| Correct a bounded layout issue and inspect fresh proofs | 10–20 min |

The recorded spans calibrate this allowance, and the actual comparison defects justify retaining correction time. Primary-source research, new artwork, stakeholder waiting and CI queue delays need separate scheduling. The original Sprint 5–7 estimates of 36–56 person-hours remain planning estimates for implementing the backlog; they are unrelated to measured monthly throughput.

For the next three real issues, record assembly, automated execution, visual review, corrections and waiting separately. Revise the allowance using the observed median and range.

## Repeatable production path

1. Complete the [issue brief](../editorial/issue-brief-template.md), including model-release cutoff, verification owner and each visual's question.
2. Populate the shared issue JSON and use the established components. Retain approved art and color independently of separator simplification.
3. Build and run the existing [acceptance checks](acceptance-checks.md). Review actual mobile, enlarged-text, PDF and sharing proofs.
4. Resolve reader-meaning and composition defects; regenerate only the affected candidate proofs and required gates.
5. Commit accepted exports and provenance, pass the distribution gate, deploy and verify the live report.

The existing JSON/Python/HTML/CSS publishing path supports this workflow. The draft fixture remains reusable and isolated from the public archive.
