# Newsletter reading system

The maintained issue format uses repository-authored JSON, one Python builder, one HTML template, and shared CSS. It stays compatible with GitHub Pages and needs no client-side JavaScript.

## Visual decisions

| Element | Rule |
| --- | --- |
| Masthead | Common DevOps wordmark, dark ink background, pale blue accent, explicit month and year |
| Cover | Condensed headline, a short deck, and existing editorial artwork; one column below 900 CSS pixels |
| Body | Inter with Arial fallback, 18 px at the browser's default 16 px root size, line height 1.65 |
| Reading width | Prose is limited to 70 characters; article and media columns may share a wider shell |
| Headings | One issue h1, story and section h2, brief-item h3; long words and source links can wrap |
| Spacing | Shared rem-based rhythm; narrow screens retain at least 16 px inner content padding |
| Sources and captions | Ordinary selectable text, 14–15 px at default root size, directly beside the claim or image |
| Categories | Security, Reliability, and From the Common DevOps Lab remain written labels; color is supplementary |
| Links | Underlined with visible focus; the dark masthead uses a pale focus outline and light content uses blue |
| Statistics | Definition lists with value, meaning, optional scope note, and source; cells stack when space is limited |
| Educational figures | Ordered HTML steps with caption/source; optional feedback band states loops or reviewer checks in words |
| Archive | A scoped reading stylesheet improves navigation, wrapping, type size, and focus while retaining each edition's layout |

The palette is paper `#faf8f5`, ink `#191d24`, tinted article background `#e9edf3`, body link `#254eb1`, muted text `#4b5563`, security accent `#84352c`, reliability accent `#265b55`, and Lab accent `#254eb1`. Accent labels use the same written category names in every context. Header blue `#aac3ff` appears on dark ink. Normal body and supporting text target a minimum 4.5:1 contrast ratio.

Text is sized in rem/em so browser text enlargement scales the reading surface. At 320 and 375 CSS pixels, navigation wraps, columns collapse, long headings wrap, and process steps stack. Essential visual information remains real HTML text. The page never uses hidden horizontal overflow to mask a layout defect.

## Source files and build

- `content/issues/2026-11.json`: current November editorial content and metadata.
- `templates/issue.html`: document and section layout.
- `assets/newsletter.css`: shared presentation for generated issues.
- `assets/archive.css`: scoped compatibility additions for September and October.
- `scripts/build_issue.py`: deterministic renderer using Python's standard library.

Build from the repository root:

```sh
python3 scripts/build_issue.py content/issues/2026-11.json
python3 scripts/build_issue.py content/issues/2026-11.json --check
```

`--check` compares the expected output without modifying a file and exits with a nonzero status if the output is missing or stale. Generated HTML should be committed with the edited content or template. The public November URL and all previously published section IDs remain stable. The old `november.css` path is retained as an import of the shared stylesheet.

For a preview at a different location:

```sh
python3 scripts/build_issue.py content/issues/2026-11.json --output _build/preview/index.html
```

Relative assets and local navigation are rebased to the alternate output file. Serve the repository root to inspect the preview with working shared assets. The content's canonical URL remains the intended publication URL. A rehearsal source uses `status: "draft"`; drafts require `--output` outside `reports/`, display a sample-content banner, and receive `noindex, nofollow` metadata. Keep `_build/` outside the deployed site artifact.

## Content contract

Required issue fields are `schema_version: 1`, `issue` (`YYYY-MM`), `month`, `year`, `title`, `deck`, `description`, `canonical`, `intro`, and `stories`. Set `status` explicitly to `published` for a production issue or `draft` for a rehearsal. `title_html` can highlight a short phrase in the cover; `title` supplies plain-text metadata. `updated` records the last material editorial update.

`intro`, `paragraphs`, `after_content`, `takeaways`, and `reporting_notes` contain arrays of rich HTML strings. This is trusted editorial content stored in the repository. It must never accept unsanitized text from a form or a reader submission. Plain titles, labels, and attribute values are escaped by the builder.

Each story supplies a unique `id`, unique `heading_id`, plain `title`, `category`, and `paragraphs`. Optional properties are:

| Property | Shape and purpose |
| --- | --- |
| `category_key` | `security`, `reliability`, `lab`, or another lowercase key; selects an optional accent |
| `date_html` | A short visible date/status line with semantic `time` elements |
| `sources_html` | Descriptive links to the underlying evidence |
| `related_html` | Relevant previous coverage |
| `figure` | `{src, alt, width, height, caption}`; caption is rich HTML, alt is plain text |
| `diagram` | `{title, steps: [{label, description}], feedback?, caption, source_url?, source_label?}`; descriptions, feedback, and caption can use rich HTML |
| `metrics` | `[{value, label, note?, source_url?, source_label?}]`; values and labels are real text |
| `metrics_label` | Accessible label for the whole statistic group |
| `after_content` | Additional paragraphs after the primary explanation, useful for development activity or evidence context |
| `video` | `{src, url, title}`; embeds the player and provides an ordinary watch link |

Keep the research explanation before effort statistics. Scope and counting details belong next to a metric or in the research-method disclosure when they are too long for the main narrative.

`cover` accepts `{src, mobile_src?, alt, width, height}`. `share_image` accepts `{src, alt, width, height}`; for example a 1200 × 630 issue image. The builder emits Open Graph and Twitter metadata from the same issue fields. `current_pdf` accepts `{href, label}`, such as `{"href": "common-devops-november-2026-current.pdf", "label": "Download current PDF"}`. Only add this field when that export exists.

`navigation` is an array of `{href, label, rel?}`; use `prev` and `next` on adjacent editions. `briefs` is optional and contains `{title, text, source_url?, source_label?}`. The section disappears when the list is absent or empty. A Lab story is also optional; include one only when original work merits coverage. `research_method` accepts `{id, title, paragraphs}` and renders an expandable disclosure.

## Archive compatibility

September and October retain their original prose, dates, source anchors, images, and downloads. Both receive an explicit skip link and `archive-issue` body class. Their original styles remain authoritative for their individual presentation; `assets/archive.css` only supplies safe reading and navigation improvements. October's generator emits the same compatibility link, body class, and skip target so a future regeneration retains the changes.

The legacy November generator is not part of this build path. It produces the earlier ten-story edition. Use the shared builder for the maintained November issue.

## Review scope

Release review checks 320, 375, 768, and 1280 CSS-pixel widths, 200% text enlargement, heading order, keyboard reachability and focus visibility, diagram reading order, contrast, source links, preserved anchors, and archive navigation. Automated results support manual visual review; they do not establish complete accessibility conformance.
