# Newsletter PDF and sharing exports

## Source and commands

The PDF prints the maintained, generated issue HTML. The sharing image uses the same issue JSON and unchanged cover artwork. Both render in an isolated Chromium session using local assets and system-font fallbacks. External fonts and embedded services are blocked during export.

Build and export the November edition from the repository root:

```bash
python3 scripts/build_issue.py content/issues/2026-11.json
python3 scripts/export_issue.py content/issues/2026-11.json --output-dir tmp/exports/2026-11
```

Install the pinned dependencies in `requirements-qa.txt`; they include `playwright` and `pypdf` for page, text, and hyperlink structure checks. The runtime also needs Chrome or Chromium. GitHub Actions uses the browser already installed on its Ubuntu runner and passes its path through `--browser-executable "$NEWSLETTER_BROWSER"`. For a local installed browser, pass `--browser-executable /path/to/chromium`.

Do not retry alternate browser download locations when the local environment denies the browser installation. Run the export through the configured Actions workflow and inspect its artifacts before publication.

For a rehearsal, build the draft outside `reports/` and pass its actual HTML path:

```bash
python3 scripts/build_issue.py content/drafts/rehearsal.json --output _build/rehearsal/index.html
python3 scripts/export_issue.py content/drafts/rehearsal.json --page _build/rehearsal/index.html --output-dir tmp/exports/rehearsal
```

The draft source path is illustrative; use the actual starter/rehearsal source in the production guide. Rehearsal HTML and exports stay outside published report directories.

## Output files

| File | Purpose |
| --- | --- |
| `issue.pdf` | A4 reading copy of the generated issue, including figures, captions, metrics, sources, and expanded research-method notes |
| `share.png` | 1200 × 630 sharing image with the exact issue title and existing cover artwork |
| `share.html` | Self-contained HTML preview with editable template text and the cover embedded as a data URL |
| `export-report.json` | UTC generation time, source and artifact hashes, browser version, automated checks, and visual-review status |

The script rejects stale generated HTML. It confines draft pages and exports to repository `tmp/` or `_build/` before any output is written. It checks image loading and converts local article links into canonical public URLs before printing. Video embeds become their readable caption links. The original web HTML remains unchanged.

PDF typography is defined in `assets/newsletter-print.css`. The shared issue template links that stylesheet with `media="print"` for reader-initiated printing. The export script applies the same stylesheet last and expands the research-method notes before printing.

The preview template is `templates/share.html`. Its title, month, year, description, canonical URL, and cover come from JSON. An optional `share_subtitle` overrides the description in the preview image. Long headlines shrink within the fixed canvas; the exporter fails if text still exceeds the available space.

## Inspection and publication

Export success is an automated build result. It does not mark the visual review complete.

1. Render every PDF page to PNG with Poppler and inspect each page at a readable scale.
2. Check paragraph flow, page breaks, figure captions, metric labels, artwork, and page numbers. Confirm there is no clipping or detached heading.
3. Open representative PDF links. They should lead to the public source or issue, never a localhost preview address.
4. Inspect the sharing image at full size and at a small feed-like size. Confirm the title remains complete and readable.
5. Compare the exported issue text and source date with the maintained web edition.
6. Publish the reviewed artifacts under new, clearly named paths and point the issue metadata to them. Preserve existing archived downloads.

Record the inspected artifact hashes and reviewer in the sprint release record. If content, styles, or artwork change after inspection, regenerate and review the changed output before release.

The source-hash report supports reproducibility. Rendering also depends on the recorded Chromium version and installed system fonts; PDF creation timestamps mean byte-for-byte equality is not the content-consistency check.

## Reviewed-output consistency

The committed `docs/qa/2026-11-export-review.json` records accepted visual review, source hashes, and the published PDF/preview hashes and sizes. Run `python3 scripts/check_exports.py docs/qa/2026-11-export-review.json` before release. Source or artifact changes invalidate the previous acceptance and require regeneration and review. A future issue can use the same manifest schema and its own issue code and reviewer identity.

## Story cards and responsive images

Optional issue `promotions` entries specify a unique `id`, a concise `subtitle`, and either an illustrated `story_id` or `module: "model_releases"` with inline records. The exporter derives title, artwork and anchor; export reports retain destinations. Review every full-size PNG and its raster-derived thumbnail before accepting provenance. Pillow is pinned with the QA dependencies for deterministic resampling.

`web_sources` on a story figure lists WebP `src`/`width` pairs in increasing order. They are screen-only; originals remain print/fallback sources. `python scripts/optimize_issue_images.py content/issues/2026-11.json` regenerates configured variants using Pillow, quality 85, method 6, Lanczos resize, full composition. Review the results and deliberately update their appearance-contract hashes. Exports include every variant in provenance.

`python scripts/measure_performance.py --root . --output tmp/qa/performance.json --browser-executable /path/to/chromium --revision REVISION` runs three cold local samples at desktop/mobile and a separate full-issue byte profile. Report its limitations with results; timings are not real-user evidence.
