# Monthly newsletter publishing

Use this process to assemble, verify, and release a Common DevOps issue through the existing GitHub Pages repository. The maintained November issue demonstrates the shared format. Historical editions keep their original publication context and downloads.

## 1. Set the editorial brief

Start with [the issue brief](editorial/issue-brief-template.md). Record the issue window, content cutoff, audience, connecting theme, candidate lead, and useful original work. Select stories using [the editorial criteria](editorial/story-selection.md): practical relevance, evidence quality, explanatory value, and original contribution.

Write direct sentences. Lead with the event or contribution, explain the mechanism, and connect it to an engineering implication. Keep distinctions that change the outcome, such as enterprise recovery versus consumer-message expiry. Put long counting rules and methodological detail in source notes. Omit optional Lab or In brief sections when there is no material that earns the space.

After the cutoff, accept factual corrections and consequential developments. Move routine new items to the next issue. A word count or story count is an editing guide, not a quota.

## 2. Create the content source

The [issue starter](../templates/issue-starter.json) is a complete December rehearsal with three fictional features, three workflow patterns, an incident timeline, one/two/three-value metric groups, three briefs, and a reused cover. Its `status` is `draft`. Story events and measurements are explicitly synthetic. Its separate November model reference resolves the five verified records from the published issue; those records retain their November dates and coverage label.

Copy the starter to an ignored working location for rehearsal:

```sh
mkdir -p tmp/rehearsal/2026-12
cp templates/issue-starter.json tmp/rehearsal/2026-12/source.json
python3 scripts/build_issue.py tmp/rehearsal/2026-12/source.json --output tmp/rehearsal/2026-12/index.html
```

The draft builder adds a sample-content banner and `noindex, nofollow`, and restricts draft HTML and export destinations to repository `tmp/` or `_build/` before writing. Do not add an archive entry for the rehearsal. Its canonical URL is planned metadata; generating the draft does not publish that URL.

For a real issue, create `content/issues/YYYY-MM.json` from the same structure. Replace the sample material with verified reporting, set the correct title, dates, canonical URL, artwork, and adjacent-issue navigation, then set `status` to `published` only for the release candidate. The content model is described in [the design system](design-system.md). Generated HTML belongs at `reports/YYYY-MM/index.html`.

Use `model_releases.source_issue` only in a draft with `reference: true` to reuse verified monthly records. The renderer resolves their original title and coverage without copying records; the export and rehearsal provenance include the referenced issue. Choose `presentation: "digest"` or `"timeline"` from the same records.

For the maintained reader edition, set `show_takeaways`, `show_reporting_notes`, and `show_footer` to `false`; keep those supporting fields and the source register in the repository. Give each feature exactly two `links` entries: a primary source and its supporting evidence record. The renderer consolidates duplicate figure and metric sources into that row. Preserve substantive media and narrative links.

Keep `id` and `heading_id` values stable after publication. They are the targets of readers' deep links. JSON and the shared template are the maintained sources; edit them and rebuild instead of hand-editing generated HTML.

## 3. Preserve the evidence

Create a compact source register under `docs/editorial/YYYY-MM-source-register.md`. For each material claim, record:

| Field | Record |
| --- | --- |
| Claim | The statement, number, attribution, or relationship being checked |
| Source | Publisher, descriptive title, and the direct URL or pinned repository artifact |
| Relevant evidence | Page, section, table, commit, review, or concise passage locator |
| Event date | When the reported event happened |
| Publication date | When the source was published or updated |
| Collection date | When changing records were retrieved; include timezone when relevant |
| Disposition | Verified, attributed, narrowed, removed, or awaiting evidence |
| Calculation | Population, denominator, inclusion rules, units, missing values, and reproducible method |

Prefer the primary record. Identify a third-party host when it supplies the accessible copy of an original report. Distinguish a project's task acceptance, release, and paper publication dates. A source link by itself does not establish that every claim beside it is supported.

For changing research data, keep a dated snapshot and a repeatable calculation. Preserve explicit zero values separately from missing data, and include mixed units such as dollars and cents correctly. Recollection creates a new snapshot date and a documented change; do not silently overwrite the provenance of a published number.

The November example is [the source register](editorial/2026-11-source-register.md), with its public evidence snapshot and audit script. Do not copy its research figures into a later issue as new measurements.

## 4. Build and preview

The HTML build requires Python 3.10 or later and uses the standard library:

```sh
python3 scripts/build_issue.py content/issues/2026-11.json
python3 scripts/build_issue.py content/issues/2026-11.json --check
python3 scripts/check_site.py --output tmp/qa/static-results.json
```

`--check` makes no changes and fails when generated HTML differs. The static check detects local missing assets, broken local links or anchors, missing metadata, and other deterministic defects. External URLs are listed for separate triage; a failed remote request is not automatically a broken publication link.

Preview the repository from a local development machine:

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Open `http://127.0.0.1:8765/reports/2026-11/` or the generated rehearsal path. Serve the repository root so shared styles and rebased rehearsal assets resolve. Do not start a public tunnel to work around an unavailable local preview.

For isolated browser checks, install the pinned QA dependencies and Chromium:

```sh
python3 -m pip install -r requirements-qa.txt
python3 -m playwright install chromium
python3 scripts/qa_site.py --output-dir tmp/qa
```

The script serves the repository temporarily, captures responsive views, and checks reading, focus, and download behavior. Review the result JSON and screenshots at 320, 375, 768, and 1280 CSS pixels, plus enlarged text. Inspect the content order and visual relationships yourself; an automated pass is not a complete accessibility-conformance claim.

If the local runtime cannot run or install a browser, use the candidate pull request's **Newsletter quality** workflow. Inspect its result and download the `newsletter-quality-<commit>` artifact. Review the screenshots and JSON for that exact commit before merging. Do not report mobile, keyboard, or export checks as passed solely because the files exist or the HTML builds.

## 5. Create visuals and exports

Keep important labels, metrics, and process steps as real HTML text. Use the shared figure and metric patterns before adding custom artwork. Keep approved editorial illustrations and color accents when reducing rules; judge borders, color, and artwork as separate design decisions. The [visual authoring playbook](design-system.md) covers format choice and field examples. Each explanatory visual needs a caption, source, and readable explanation of its meaning. Preserve image aspect ratios and provide meaningful alternatives. See [the November visual specification](editorial/2026-11-visual-spec.md) for examples.

Export from the same generated page and JSON:

```sh
python3 scripts/export_issue.py content/issues/2026-11.json --output-dir tmp/exports/2026-11
```

Install the dependencies from `requirements-qa.txt` before exporting. The exporter uses pypdf to reconcile Chromium bookmark spacing with unique print headings. It retains the original destinations.

This produces `issue.pdf`, `share.png`, a reusable share preview, and an export report. The export script rejects stale HTML. Inspect every PDF page for clipping, awkward breaks, detached captions, missing images, and useful links; inspect the 1200 × 630 preview at sharing size. The report records provenance and flags that visual review is required. PDF inspection can use `pypdf` or `pdfplumber` for text and links, plus Poppler's `pdftoppm` for rendering; text extraction alone is insufficient.

Preserve these existing historical files exactly:

- `reports/2026-11/common-devops-november-2026.pdf`: the original ten-story November export.
- `reports/2026-11/newsletter.md`: the original November Markdown.
- `reports/2026-10/common-devops-october-2026.pdf`: the original October download.

The maintained November export uses a separate filename, `common-devops-november-2026-current.pdf`; do not overwrite the original PDF. Set `current_pdf` to the reviewed current export and `share_image` to the reviewed preview, then rebuild and rerun validation. Confirm that final export content still matches the release candidate after those metadata changes.

After visual acceptance, record `source_sha256`, published artifact paths/hashes/byte counts, and the accepted reviewer/date/notes in `docs/qa/YYYY-MM-export-review.json`. Use the November manifest as the example. Check it before release:

```sh
python3 scripts/check_exports.py docs/qa/2026-11-export-review.json --output tmp/qa/export-consistency.json
```

A changed source or artifact fails the check. Regenerate and inspect the affected outputs before updating the manifest; do not update hashes to conceal stale artifacts.

Do not run `scripts/build_november_report.py` on the maintained issue. It is the legacy generator for the earlier ten-story edition. October's generator remains specific to October and must not become the starter for new issues.

To measure movement while the opening fonts load, run the optional networked check below. It repeats fresh browser sessions with normal, delayed and blocked font delivery. Pass `--url` to test the published edition.

```sh
python3 scripts/qa_font_loading.py --browser-executable /path/to/chromium --output tmp/qa/opening-fonts.json
```

## 6. Rehearse the complete production path

Use the fully populated draft from step 2. The measured runner copies the starter, then executes the build, static check, browser check, and export without changing shared layout code:

```sh
python3 scripts/rehearse_issue.py --browser-executable /path/to/chromium
python3 scripts/reader_tasks.py --browser-executable /path/to/chromium --require-draft --output-dir tmp/qa/reader-tasks
```

The rehearsal report records commands, results, UTC timestamps, per-stage duration, output hashes, and unchanged shared-file hashes. Its timer covers the executed commands; record source research, fixture writing, review, and queue time separately. The reader report records actual navigation, statistic/source access, narrow-screen figures, keyboard skip activation, print disclosure visibility, and sample navigation.

The equivalent individual commands are:

```sh
python3 scripts/build_issue.py tmp/rehearsal/2026-12/source.json --output tmp/rehearsal/2026-12/index.html --check
python3 scripts/check_site.py --page tmp/rehearsal/2026-12/index.html --output tmp/rehearsal/2026-12/static-results.json
python3 scripts/qa_site.py --page tmp/rehearsal/2026-12/index.html --output-dir tmp/rehearsal/2026-12/qa
python3 scripts/export_issue.py tmp/rehearsal/2026-12/source.json --page tmp/rehearsal/2026-12/index.html --output-dir tmp/rehearsal/2026-12/export
```

Inspect the draft, browser evidence, every PDF page, and the share preview. Open a source, interpret a statistic and its definition, navigate to November and the archive, and follow the page with the keyboard. Record actual elapsed time, time waiting for automation, manual work performed, defects, and repairs. If a tool prevents a step, record the blocked step and its effect on acceptance. Do not substitute a checklist or an estimated time for an executed rehearsal.

Keep all sample HTML and exports under ignored `tmp/rehearsal/`. They must not enter the published issue directory, archive listings, or deployment artifact. The reusable JSON starter remains in `templates/`; it is clearly labeled sample source.

## 7. Review and publish

Use one pull request for a reviewable increment. Include the problem, changes, evidence, test results, and any concrete limitations. Ask a second reviewer to inspect changed claims, diagram relationships, metric scope, and the reader tasks. Label AI-assisted review accurately.

Before merging, require the generated build and focused checks to pass, inspect the screenshots and final exports for the candidate commit, confirm all old deep links and downloads still work, and review both archive editions when shared presentation changes. When the issue is ready to publish, use its published status to generate both archive listings. Commit content, generated HTML, shared assets, and reviewed distribution assets together.

For each real new issue, explicitly include its published page in browser acceptance; the default runner list currently covers November, October, and September:

```sh
python3 scripts/build_archive.py
python3 scripts/build_archive.py --check
python3 scripts/qa_site.py --output-dir tmp/qa
python3 scripts/rehearse_archive.py --browser-executable /path/to/chromium
```

Both archive indexes derive dates, topics, titles and PDF links from published issue sources. Use the optional `archive_summary` for archive-specific copy. Historical September and October listings live in `content/archive-legacy.json`. The workflow selects the latest published JSON month with `scripts/build_archive.py --latest`, exports that issue, and checks its dated review manifest. The browser suite covers both indexes and every listed issue. November's editorial and research checks remain dated regression fixtures. The disposable archive rehearsal checks draft exclusion, promotion, topic destinations and downloads.

Merge through the existing GitHub workflow. Confirm the GitHub Pages deployment succeeds for the merged revision, then check the live canonical page, previous/next navigation, a primary-source link, the PDF, the evidence download, and the sharing metadata. Record the PR, deployed commit, workflow run, findings, and remaining backlog disposition in the sprint record.

## 8. Correct or roll back a release

For a correction, edit the source JSON or shared template, regenerate the HTML and affected exports, and repeat the relevant validation. Add a concise dated notice for a material factual change. Minor spelling or punctuation edits do not need an elaborate notice. Preserve the old evidence snapshot when the collection date or counting method changes.

For rollback, identify the last known-good deployed commit and the release PR being reversed. Create a branch from current `main` and use `git revert` to produce a reviewable inverse change. For a squash-merged release, revert its squash commit. For a merge commit, inspect the parent relationship and use the appropriate mainline option. Include any follow-up release commits needed to restore content and exports as a consistent set.

Open a rollback PR, run the focused checks, inspect the restored output, merge, and verify the resulting Pages deployment. Record why rollback was needed and which version was restored. Do not rewrite shared branch history, reset the remote branch, or force-push as a rollback procedure.

## 9. Close the cycle

Record preparation and review time, material corrections, broken references found before release, reader-task observations, and one improvement for the next edition. Keep completed work, deferred improvements, and blocked evidence explicit. Report measured outcomes; do not claim engagement or productivity gains without a baseline.
