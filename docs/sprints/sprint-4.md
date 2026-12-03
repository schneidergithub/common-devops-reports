# Newsletter Sprint 4

Date: December 3, 2026.

Status: complete; kickoff 21:04 UTC (16:04 America/New_York), accepted and merged December 3, 2026.

## Planning

Goal: prove the monthly production path with a clearly marked December sample, complete the reader exercises, and close every accepted recommendation.

The team selected NL-15 through NL-18. AI-assisted QA owns the reader exercise and measured rehearsal runner; frontend review owns draft-output protection; the delivery lead integrates the workflow, inspects outputs, and verifies release. No external human meeting or usability study is implied.

| Story | Increment | Status |
| --- | --- | --- |
| NL-15 Focused automation | Static/build, browser, export consistency, and reader checks with review artifacts | Done |
| NL-16 Publishing procedure | Starter, brief, source convention, cutoff, preview, release, correction, and revert workflow | Done |
| NL-17 Next-issue rehearsal | Actual sample build, validation, browser preview, and PDF/share export with measured runtime | Done |
| NL-18 Reader experience and closeout | Six reader tasks, defect disposition, complete recommendation mapping, and baseline | Done |

## Decisions

The next-issue sample is synthetic and stays in ignored working directories. Draft output is restricted to repository `tmp/` or `_build/` before writes begin. The starter is the reusable deliverable; no December issue is added to the public archive.

The rehearsal measures the executed production commands. Fixture writing, source research, and visual review are distinct work and must not be represented as automation runtime or a productivity improvement.

## Review, release, and retrospective

[PR 25](https://github.com/schneidergithub/common-devops-reports/pull/25) merged as `78fbf2f368f7ea884b0e5f235e3b6bb77ae113cd`. The final candidate [quality run 47204187490](https://github.com/schneidergithub/common-devops-reports/actions/runs/47204187490) passed every gate.

## Observed rehearsal friction and repairs

The first executed rehearsal in [run 47203002184](https://github.com/schneidergithub/common-devops-reports/actions/runs/47203002184) stopped after 0.151 seconds because the static checker treated the draft's planned canonical URL as a missing published page. The fix distinguishes canonical metadata from actual navigation and applies only to noindex previews in ignored working directories. Four regression cases preserve detection of broken navigation, missing assets, and incorrect published canonicals; all ten validator tests pass. The failed attempt is retained as evidence, not counted as a completed rehearsal.

The exporter change required fresh provenance. November's regenerated five-page PDF is pixel-identical to the reviewed Sprint 3 pages, and the sharing image hash is unchanged. Its updated review manifest passes all source and artifact hash checks.

Independent documentation review identified the need to select each future issue explicitly in browser/export CI. The publishing guide now states that release step and preserves the November research regression audit.

Live verification of the released November page confirmed the requested paragraph and links are absent, all three images and figures load, the research disclosure opens, the current PDF downloads, and November → October → archive → November navigation works. The YouTube player loaded; video playback was not exercised.

## Accepted results and first baseline

The successful rehearsal copied the populated starter, generated the draft, checked one page and 22 references, exercised all four viewport sizes and enlarged text, and exported a four-page PDF and sharing preview. Shared-source hashes were unchanged. The draft remained outside published reports and archive entries.

| Measured stage | Seconds |
| --- | ---: |
| Copy existing sample fixture | 0.021 |
| Generate HTML | 0.036 |
| Static validation | 0.111 |
| Browser checks | 4.460 |
| PDF and sharing export | 1.231 |
| Complete command pipeline, including orchestration | 5.862 |
| Six reader commands | 4.242 |

These are machine execution times. Fixture writing, source research, dependency installation, queueing, and editorial/visual review are excluded. The final artifact-review and release-coordination window was 21:14:32–21:16:53 UTC (141 seconds), not a person-hour estimate. Earlier research and authoring effort was not instrumented; no productivity or engagement improvement is claimed.

All six reader exercises passed: November → October → archive navigation; metric → method/evidence access; the three figure/caption/takeaway sequences at 375 px; actual Tab/Enter skip activation; complete printing of closed method content; and sample issue structure/navigation/noindex behavior. Independent browser review found no clipping or overlap at 320 px, 1280 px, or doubled text. The delivery lead inspected all four draft PDF pages and the sharing image; independent content review matched 47 content items and nine public HTTPS links.

Permanent evidence: [production baseline](../qa/production-baseline-2026-12-03.json), [reader review](../qa/reader-review-2026-12-03.json), and [export acceptance](../qa/2026-11-export-review.json). CI retains screenshots and generated rehearsal artifacts for 14 days; the summaries and reusable source remain in the repository.

## Retrospective and backlog disposition

The rehearsal exposed a real gap between published-page validation and draft metadata. The narrow fix keeps missing navigation and assets detectable. A protected draft destination prevents sample output from replacing published pages, while accepted source/artifact hashes make stale exports visible before release.

The team completed planning, parallel implementation and specialist review, inspection, release, and retrospective for each increment. These were AI-assisted delivery iterations completed on December 3, not four elapsed calendar weeks. Initial effort forecasts remain planning context rather than measured labor.

All NL-01 through NL-18 are accepted. The [backlog closeout](backlog-closeout.md) maps every item to delivered evidence. No accepted recommendation remains deferred or blocked. Full accessibility certification, a human reader study, a CMS migration, mailing infrastructure, and analytics changes were outside this roadmap.

Release verification: [GitHub Pages run 47204933161](https://github.com/schneidergithub/common-devops-reports/actions/runs/47204933161) and [main quality run 47204934034](https://github.com/schneidergithub/common-devops-reports/actions/runs/47204934034) both succeeded for `78fbf2f368f7ea884b0e5f235e3b6bb77ae113cd`. All four sprints are complete and deployed.
