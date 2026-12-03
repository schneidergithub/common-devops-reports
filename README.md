# Common DevOps Reports

Public reports and monthly AI & cybersecurity reviews from Common DevOps.

## Source of truth

Permanent report URLs under `/reports/YYYY-MM/` are the authoritative published editions.

### November 2026 · A fake security update ran on nearly 3,000 servers

[Read the three-story web edition](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/) · [Current PDF](reports/2026-11/common-devops-november-2026-current.pdf) · [Original ten-story PDF](reports/2026-11/common-devops-november-2026.pdf) · [Original Markdown](reports/2026-11/newsletter.md)

Reporting period November 1 to 30, 2026. Edit `content/issues/2026-11.json`, then build the maintained web edition with `scripts/build_issue.py`. The shared layout lives in `templates/issue.html` and `assets/newsletter.css`; artwork remains in `reports/2026-11/assets/`. The generated HTML is committed for GitHub Pages. The original Markdown and PDF are retained as an archive. Do not run `scripts/build_november_report.py` in the working checkout: it overwrites the revised web edition with the original ten-story edition. Use a separate checkout if those archived files need rebuilding.

## Build and review the maintained issue

```sh
python3 scripts/build_issue.py content/issues/2026-11.json
python3 scripts/check_site.py --output tmp/qa/static-results.json
```

The static build requires Python 3.10 or later and no third-party package. [The design and content contract](docs/design-system.md) documents the reusable sections, metadata, assets, and archive compatibility rules.

For isolated browser checks:

```sh
python3 -m pip install -r requirements-qa.txt
python3 -m playwright install --with-deps chromium
python3 scripts/qa_site.py --output-dir tmp/qa
```

For print and sharing exports, see [the export guide](docs/editorial/export-notes.md). The [reuse package](docs/editorial/2026-11-reuse-package.md) contains the prepared summary, caption, and video outline.

The `Newsletter quality` GitHub Actions workflow runs the build and checks on pull requests and relevant changes to `main`. It preserves screenshots and JSON results for visual review. Browser checks cover 320, 375, 640, 768, 960, 1280, 1440, 1920 and 2560 CSS-pixel widths, enlarged text, focus, color pairs, and local downloads. Review the screenshots before merging.

Drafts use `status: "draft"` and an explicit output under ignored `_build/` or `tmp/`; the builder and exporter reject draft destinations outside those working directories. Keep rehearsal output untracked.

## Monthly production

[Completed roadmap and release evidence](docs/sprints/backlog-closeout.md) · [First production baseline](docs/qa/production-baseline-2026-12-03.json)

Use [the publishing guide](docs/publishing.md), [issue brief](docs/editorial/issue-brief-template.md), and [sample starter](templates/issue-starter.json). The next-issue rehearsal is one command after browser dependencies are available:

```sh
python3 scripts/rehearse_issue.py --browser-executable /path/to/chromium
python3 scripts/reader_tasks.py --browser-executable /path/to/chromium --require-draft --output-dir tmp/qa/reader-tasks
python3 scripts/check_exports.py docs/qa/2026-11-export-review.json
```

The Actions workflow uses the runner's installed Chrome. It also runs the rehearsal and reader checks and preserves their results. The export manifest links visual acceptance to exact sources and artifact hashes, so changed content cannot silently ship with an older PDF or preview.

### October 2026 — Cybersecurity Must Keep Pace with AI

**Canonical publication:**
https://www.aaronschneider.org/common-devops-reports/reports/2026-10/

- PDF edition: [reports/2026-10/common-devops-october-2026.pdf](reports/2026-10/common-devops-october-2026.pdf)
- Markdown source: [reports/2026-10/newsletter.md](reports/2026-10/newsletter.md)
- Reporting period: October 1 to November 1, 2026.

### September 2026 — AI Got Cheaper. Control Got Harder.

**Canonical publication:**
https://www.aaronschneider.org/common-devops-reports/reports/2026-09/

- Reports archive: https://www.aaronschneider.org/common-devops-reports/
- Markdown source: [reports/2026-09/newsletter.md](reports/2026-09/newsletter.md)

## Publishing structure

```
index.html
.nojekyll
assets/
  newsletter.css
  archive.css
content/issues/2026-11.json
templates/issue.html
reports/
  index.html
  2026-09/
    index.html
    newsletter.md
  2026-10/
    index.html
    newsletter.md
    common-devops-october-2026.pdf
  2026-11/
    index.html
    november.css
    assets/
    newsletter.md
    common-devops-november-2026.pdf
```

Each monthly issue receives a permanent `reports/YYYY-MM/` URL. The repository root is an archive/index rather than a duplicate copy of the latest report.

## Rebuilding the October edition

Edit `reports/2026-10/newsletter.md`, then run `python3 scripts/build_october_report.py` with ReportLab installed. This updates the HTML and two-page PDF from the same text. Review both editions before publishing. Update the two archive listings when the issue title or summary changes.
