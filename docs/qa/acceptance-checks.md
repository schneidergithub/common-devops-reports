# Newsletter acceptance checks

The release checks cover the changed newsletter and archive behavior. They do not constitute a full accessibility audit or a study with human readers.

## Static publication gate

```sh
python3 scripts/test_check_site.py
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
