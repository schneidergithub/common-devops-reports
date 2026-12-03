# Newsletter acceptance checks

The release checks cover the changed newsletter and archive behavior. They do not constitute a full accessibility audit or a study with human readers.

## Static publication gate

```sh
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/check_site.py --output tmp/qa/static-results.json
```

The standard-library validator checks the public index pages for local files and fragments, duplicate IDs, heading order, image alternatives, required page metadata, generated-output drift, and the dated November research calculation. Project-relative and canonical project URLs resolve against the repository. Paths elsewhere on the parent website and third-party URLs are listed separately for editorial triage; the checker makes no network requests.

Use `--page path/to/index.html` one or more times to check a specific draft. Use `--skip-build` only when inspecting HTML independently of the content builder; the release gate normally includes generated-output comparison.

## Browser acceptance gate

```sh
python3 -m pip install -r requirements-qa.txt
python3 -m playwright install --with-deps chromium
python3 scripts/qa_site.py --output-dir tmp/qa
```

The browser runner creates its own temporary local HTTP server and headless Chromium session. It does not attach to a user's browser. An installed browser can be selected with `--browser-executable /path/to/chromium`.

The default scope is November, October, and September at 320, 375, 768, and 1280 CSS pixels. It records:

- Actual viewport/document widths, overflow candidates, loaded images, and heading order.
- Keyboard Tab samples with visible-focus properties and native disclosure activation.
- Normal-text and large-text contrast calculated from the applied foreground and composited solid backgrounds.
- Native local download results with byte counts and SHA-256 digests.
- A 200% text-enlargement check in an isolated test document, doubling each element's original computed font size.
- Full-page screenshots for each viewport, plus keyboard-focus and enlarged-text screenshots.

JSON output is written to `tmp/qa/browser-results.json`. The runner exits nonzero when a tested requirement fails or when it cannot start the browser. A runner failure is not a successful check.

For a draft, use the same command with `--page tmp/rehearsal/index.html`. The output directory and draft remain outside the deployed publication.

## Visual review

Inspect the generated images before release. Check wrapping, heading and paragraph rhythm, captions, metric labels, figure text, and navigation. Investigate the overflow candidates in the JSON even if page-wide overflow is absent. Verify focus is easy to see in its actual background.

### Proof set

Use the existing browser and export artifacts from the candidate commit. Assemble a contact sheet or open the views together; inspect text and labels at their actual reading size as well as the overall composition.

| View | Evidence to inspect |
| --- | --- |
| Desktop | The 1280 px opening and one complete feature, including its figure and source |
| Mobile | The 375 px issue and the 320 px views of long headings, figures, timelines, and model entries |
| Enlarged text | The existing 200% text capture and its overflow findings |
| PDF | Every rendered page, each page ending beside the following page opening, and the sharing preview |
| New components | One-, two-, and three-value metric groups; long labels; same-day events; each workflow pattern used in the issue or draft |

Retain the source commit, artifact hashes, proof paths, reviewer role, observed defects, repairs, and final disposition in the sprint record. Reuse the current capture pipeline; add a capture only when a specific new component or interaction is missing from the evidence.

### Composition acceptance

| Review area | Acceptance condition |
| --- | --- |
| Boundaries and hierarchy | An article has a clear boundary. Its figure, metric group, and next article do not create a stack of rules around the same transition. Heading, body, caption, and source have distinct emphasis. |
| Editorial economy | Each figure answers a reader question. Prose, steps, captions, and metric groups do not repeat the same complete explanation without a separate purpose. |
| Reading units | Headings stay with useful opening text; figures stay with captions and near the text introducing them. The public issue ends each feature with two concise source links; supporting notes remain in the repository when the issue display flags disable them. |
| PDF flow | Page transitions preserve context. Metric columns reflect the number of values. No avoidable blank column, detached caption, clipped label, or stranded source row remains. |
| Visual meaning | Sequence, decision branches, and feedback connections match the source. Timeline order and date precision are correct; proportional spacing represents elapsed time only when the axis actually uses that scale. |
| Accessibility | Labels remain readable at narrow widths and enlarged text sizes. Text equivalents convey each relationship. Grayscale preserves meaning through labels, structure, or shape. PDF text remains selectable. |
| Artwork and color | The crop, caption, and placement support the story. Preserve approved illustrations and useful brand/category/figure colors while simplifying separators. Essential meaning is available outside small embedded text and without relying on color alone. |

Compare revisions with equivalent content and body type size. Record changes in scroll height or PDF page count as observations; accept the composition on readability and information value.

### Specialist participation and reader review

At sprint planning, assign an editor, an art or graphic-design reviewer, a frontend developer, and QA to the selected work. Include the relevant subject expert for incident mechanisms, research methods, or model-release facts. During refinement, that expert checks proposed labels, dates, and relationships before rendering. At sprint review, the same roles inspect the actual web and PDF evidence and record their disposition.

Run these focused reader exercises when the relevant component is present:

- Find the month's model releases from the opening, then identify one model's change, event date, availability, and source.
- Explain the incident sequence or workflow from the graphic, including its branch or feedback path.
- Follow a statistic or timeline event to its evidence and confirm its units, scope, and date.
- Read across each PDF page transition and follow each feature’s two source links to the primary and supporting records.
- Confirm restored artwork loads in web and print, useful color accents remain, and disabled notes/takeaways/footer are absent from the public issue.

Record observed answers and navigation results. Keep **functional acceptance** and **editorial/visual acceptance** as separate dispositions; both must pass for release. Label AI-assisted reviews accurately. An absent relevant component is recorded as not applicable; an uninspected artifact remains pending. Resolve readability, meaning, and page-flow defects before accepting the increment.

Complex text backgrounds, such as gradients or images, are explicitly reported for manual review instead of receiving an invented solid-background contrast result. Automated contrast and layout checks cannot establish meaning, reading order, or complete assistive-technology compatibility. Inspect educational figures and their text equivalents against the editorial source register.

Use [W3C Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html), [Contrast Minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), and [Resize Text](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html) as the acceptance references. Ordinary text needs 4.5:1 contrast; qualifying large text needs 3:1. This gate checks the widths in the backlog and a text-enlargement condition; it does not simulate every browser, device, or assistive technology.

## Release evidence

Keep the actual command, commit, runner/browser version, results, and visual-review disposition with the sprint record. Retain CI screenshots and JSON as build artifacts. Investigate a third-party link failure before changing an editorial claim or deleting its citation. Record any remaining improvement with an owner and reason.

## Rehearsal and reader gate

```sh
python3 scripts/rehearse_issue.py --browser-executable /path/to/chromium
python3 scripts/reader_tasks.py --browser-executable /path/to/chromium --output-dir tmp/qa/reader-tasks --require-draft
python3 scripts/check_exports.py docs/qa/2026-11-export-review.json --output tmp/qa/export-consistency.json
```

The rehearsal executes the complete sample production path and records measured durations without modifying shared layout files. Inspect every draft PDF page and the preview after the run. Reader tasks use actual links and keyboard input; the team separately reviews whether the scan sequence conveys the event, mechanism, and lesson. These are internal AI-assisted exercises.

The export consistency check compares reviewed source and artifact hashes. It cannot be satisfied by merely generating a new unreviewed artifact. Keep the acceptance notes tied to the files inspected.
