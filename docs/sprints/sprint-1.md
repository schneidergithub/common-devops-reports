# Newsletter Sprint 1

Date: December 3, 2026.

Goal: improve the November newsletter's evidence, explanations, original-research coverage, and navigation while preserving its current visual design and public links.

## Planning session

The session used AI-assisted cybersecurity and reliability editing, scientific-evaluation review, and frontend/QA review. Aaron's approved roadmap supplied the product goal and acceptance criteria.

The team selected NL-01 through NL-05. Planning decisions were to edit the canonical three-story HTML directly, preserve artwork and archived exports, verify claims before changing them, and make only the CSS additions needed for the new editorial content. Broader design, new illustrations, PDF redesign, and publishing automation remain in Sprints 2–4.

| Story | Sprint increment |
| --- | --- |
| NL-01 Baseline and evidence | Source register, source-of-truth clarification, dated public research snapshot, and reproducible metrics audit |
| NL-02 Incident reporting | Expanded cPGuard explanation; qualified Microsoft mail recovery and active-impact duration; production-testing lesson and source provenance |
| NL-03 Scientific contribution | Direct evidence links, authorship, task-acceptance scope, methodological explanation, UTC merge date, and corrected cost metrics |
| NL-04 Narrative and takeaways | Issue introduction, three engineering takeaways, and relevant historical crosslinks |
| NL-05 Navigation and metadata | Archive/adjacent-issue links across all three editions, preserved anchors, and synchronized October generator navigation |

## Implementation findings

The current November page is maintained independently of the original ten-story Markdown and PDF. Its legacy builder would overwrite the revised page. The README now identifies the actual stylesheet and warns against that rebuild path.

Source verification confirmed a substantive mail-delivery qualification and exposed a cost-parser omission: cent-formatted trial entries were missing from the old total. Both have explicit corrections. Apparent duplicated date/status text was an extraction artifact, so the accessibility markup was retained.

The research cost audit now handles both dollar and cent notation, keeps explicit zero distinct from missing, and labels the population as reported entries. Detailed evidence and limits are in the [source register](../editorial/2026-11-source-register.md).

## Review results

The incident SME accepted the source fidelity and takeaways. The scientific reviewer accepted the contribution, metrics, and method after a small wording change to avoid implying causation from study-group comparisons. QA found no blocking static defects.

Completed checks:

- All pre-existing section IDs remain available.
- New archive, adjacent-issue, and historical-context links resolve.
- Local images, styles, evidence data, and existing PDF links resolve.
- Archived Markdown, PDFs, and image files remain unchanged.
- October's HTML and generator contain equivalent navigation.
- The research audit reproduces 124 priced entries totaling $569.47 and 12 entries with missing costs.

The static pass checked 51 internal file and fragment references, found no broken targets, and passed `git diff --check`. The cost calculation was independently reproduced from the original table excerpts.

## Release and sprint closure

Status: NL-01 through NL-05 completed and deployed on December 3, 2026. The AI-assisted QA closeout found no remaining blocker to the Sprint 1 acceptance criteria.

- [PR #22](https://github.com/schneidergithub/common-devops-reports/pull/22) merged the increment.
- Deployed commit: `320c6ba7c72dcc15e80b9a9f119976d36e7d10f2`.
- [GitHub Pages run 47189006267](https://github.com/schneidergithub/common-devops-reports/actions/runs/47189006267) completed successfully.
- [Live November issue](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/) shows the corrected reporting, introduction, takeaways, and source notes.

Live verification confirmed the desktop layout at a 1363-pixel viewport, no horizontal overflow, all three images loaded, the research-method disclosure expanded correctly, and navigation worked from November to October to September and back. The [public evidence endpoint](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/pr1513-evidence-2026-12-03.json) loaded as `application/json` with the December 3 collection timestamp.

Verification limits: the browser's download-event wait timed out, so successful operation of the download control was not confirmed independently of the working evidence URL. The available browser controls did not provide a narrower viewport; mobile rendering was not verified. Broader responsive, keyboard, zoom, and contrast checks remain in Sprint 2.

The original November Markdown and PDF remain historical exports of the earlier edition. This release updates the maintained website; synchronized print/PDF output remains in the later roadmap.

The sprint used asynchronous planning, implementation checkpoints, independent SME review, QA, release verification, and this retrospective. These were AI-assisted working reviews, not a meeting with external human participants. Sprint 2 has not started.

## Retrospective

What worked: parallel source review found an evidence defect that an ordinary copy edit would have missed. QA identified the legacy-builder hazard before it could overwrite the maintained page.

What slowed the work: a text-only review had conflated accessibility markup with visible duplication, and the remote browser could not reach the local preview.

Process change for Sprint 2: record the maintained source and inspect the rendered/accessibility views before classifying text defects. Keep a reproducible, dated evidence snapshot for changing research figures. Confirm a usable preview path before beginning broader responsive-design work.

Sprint 2 should build on these verified claims and navigation changes. It should not rerun the legacy November generator or replace the dated research snapshot without a new collection date and audit.
