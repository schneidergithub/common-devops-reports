# Newsletter Sprint 4

Date: December 3, 2026.

Status: execution and review in progress; kickoff 21:04 UTC (16:04 America/New_York).

## Planning

Goal: prove the monthly production path with a clearly marked December sample, complete the reader exercises, and close every accepted recommendation.

The team selected NL-15 through NL-18. AI-assisted QA owns the reader exercise and measured rehearsal runner; frontend review owns draft-output protection; the delivery lead integrates the workflow, inspects outputs, and verifies release. No external human meeting or usability study is implied.

| Story | Increment | Status |
| --- | --- | --- |
| NL-15 Focused automation | Static/build, browser, export consistency, and reader checks with review artifacts | In progress |
| NL-16 Publishing procedure | Starter, brief, source convention, cutoff, preview, release, correction, and revert workflow | In progress |
| NL-17 Next-issue rehearsal | Actual sample build, validation, browser preview, and PDF/share export with measured runtime | In progress |
| NL-18 Reader experience and closeout | Six reader tasks, defect disposition, complete recommendation mapping, and baseline | In progress |

## Decisions

The next-issue sample is synthetic and stays in ignored working directories. Draft output is restricted to repository `tmp/` or `_build/` before writes begin. The starter is the reusable deliverable; no December issue is added to the public archive.

The rehearsal measures the executed production commands. Fixture writing, source research, and visual review are distinct work and must not be represented as automation runtime or a productivity improvement.

## Review, release, and retrospective

Pending actual rehearsal, candidate checks, and final release.

## Observed rehearsal friction and repairs

The first executed rehearsal in [run 47203002184](https://github.com/schneidergithub/common-devops-reports/actions/runs/47203002184) stopped after 0.151 seconds because the static checker treated the draft's planned canonical URL as a missing published page. The fix distinguishes canonical metadata from actual navigation and applies only to noindex previews in ignored working directories. Four regression cases preserve detection of broken navigation, missing assets, and incorrect published canonicals; all ten validator tests pass. The failed attempt is retained as evidence, not counted as a completed rehearsal.

The exporter change required fresh provenance. November's regenerated five-page PDF is pixel-identical to the reviewed Sprint 3 pages, and the sharing image hash is unchanged. Its updated review manifest passes all source and artifact hash checks.

Independent documentation review identified the need to select each future issue explicitly in browser/export CI. The publishing guide now states that release step and preserves the November research regression audit.

Live verification of the released November page confirmed the requested paragraph and links are absent, all three images and figures load, the research disclosure opens, the current PDF downloads, and November → October → archive → November navigation works. The YouTube player loaded; video playback was not exercised.
