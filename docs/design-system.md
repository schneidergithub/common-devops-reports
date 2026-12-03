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
| Boundaries | One restrained rule marks an article boundary; internal figures and statistics use space and type |
| Sources and captions | Captions stay beside their images; each feature ends with two descriptive evidence links; each model record retains its primary source |
| Categories | Security, Reliability, and From the Common DevOps Lab remain written labels; color is supplementary |
| Illustration and color | Retain the editorial artwork, brand accents, category colors, and purposeful figure tints through layout simplification |
| Links | Underlined with visible focus; the dark masthead uses a pale focus outline and light content uses blue |
| Statistics | Definition lists with value, meaning, optional scope note, and source; cells stack when space is limited |
| Educational figures | Sequence, decision, and feedback patterns use real HTML labels, connectors, and a text equivalent |
| Timelines | Chronological event lists preserve date precision and keep each date with its event |
| Model releases | A recurring monthly digest aligns date, model, practical change, availability, access, and source |
| Archive | A scoped reading stylesheet improves navigation, wrapping, type size, and focus while retaining each edition's layout |

The palette is paper `#faf8f5`, ink `#191d24`, rule `#b7bec9`, body link `#254eb1`, muted text `#4b5563`, security accent `#84352c`, reliability accent `#265b55`, and Lab accent `#254eb1`. Category tints are security `#f7eeeb`, reliability `#eaf2ee`, and Lab `#edf1f8`. Accent labels use the same written category names in every context. Header blue `#aac3ff` appears on dark ink. Normal body and supporting text target a minimum 4.5:1 contrast ratio.

Simplification reduces redundant separators and improves grouping while preserving valued illustrations and color. Record an artwork removal, replacement, or substantial crop as an explicit editorial decision in the issue brief. Review restored or changed visuals in both web and PDF, including a grayscale proof; color reinforces labels and relationships that remain clear without it.

Text is sized in rem/em so browser text enlargement scales the reading surface. At 320 and 375 CSS pixels, navigation wraps, columns collapse, long headings wrap, and process steps stack. Essential visual information remains real HTML text. The page never uses hidden horizontal overflow to mask a layout defect.

## Source files and build

- `content/issues/2026-11.json`: current November editorial content and metadata.
- `templates/issue.html`: document and section layout.
- `assets/newsletter.css`: shared presentation for generated issues.
- `assets/newsletter-print.css`: the single maintained print layout for browser printing and PDF export.
- `assets/archive.css`: scoped compatibility additions for September and October.
- `scripts/build_issue.py`: deterministic renderer using Python's standard library.

Build from the repository root:

```sh
python3 scripts/build_issue.py content/issues/2026-11.json
python3 scripts/build_issue.py content/issues/2026-11.json --check
```

`--check` compares the expected output without modifying a file and exits with a nonzero status if the output is missing or stale. Generated HTML should be committed with the edited content or template. The public November URL and retained story section IDs remain stable. The old `november.css` path is retained as an import of the shared stylesheet.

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
| `nav_label` | Optional short topic label in the issue contents; the category is the default |
| `sources_html` | Legacy source row; suppressed when `links` is present |
| `related_html` | Legacy related-coverage row; suppressed when `links` is present |
| `links` | Exactly two `{label, url}` entries, rendered together at the feature's end; use one primary-source link and one repository evidence or method link |
| `figure` | `{src, alt, width, height, caption}`; caption is rich HTML, alt is plain text |
| `diagram` | A sequence, decision, or feedback figure; see the workflow contract below. Legacy ordered steps remain supported |
| `timeline` | A chronological event list with sources and an optional measured interval; see the timeline contract below |
| `metrics` | `[{value, label, note?, source_url?, source_label?}]`; values and labels are real text |
| `metrics_label` | Accessible label for the whole statistic group |
| `after_content` | Additional paragraphs after the primary explanation, useful for development activity or evidence context |
| `video` | `{src, url, title}`; embeds the player and provides an ordinary watch link |

Keep the research explanation before effort statistics. Keep a metric's essential unit and population visible; store lengthy scope, counting rules, reporting notes, and editorial takeaways in the repository evidence material reached through the feature's final links.

### Public presentation

The preferred public issue ends each feature with its two-link `links` row and omits closing takeaways, reporting notes, method disclosure, and the repeated issue footer. Three top-level boolean flags control those sections:

| Flag | Effect when `false` |
| --- | --- |
| `show_takeaways` | Omits the takeaway section and its contents-navigation entry |
| `show_reporting_notes` | Omits reporting notes and the research-method disclosure |
| `show_footer` | Omits the closing issue footer |

The flags default to `true` to preserve legacy content and rehearsal examples. November explicitly sets all three to `false`. The source data remains in the repository; the flags govern presentation in generated web and PDF content.

When `story.links` is present, the builder suppresses `sources_html`, `related_html`, and separate source anchors generated for that story's diagram, timeline, and metrics. Captions, data labels, and the underlying source fields remain. Model-release records keep their primary-source links. Use descriptive link labels, verify both destinations, and keep the final row with the feature's preceding content in print.

`cover` accepts `{src, mobile_src?, alt, width, height}`. `share_image` accepts `{src, alt, width, height}`; for example a 1200 × 630 issue image. The builder emits Open Graph and Twitter metadata from the same issue fields. `current_pdf` accepts `{href, label}`, such as `{"href": "common-devops-november-2026-current.pdf", "label": "Download current PDF"}`. Only add this field when that export exists.

`navigation` is an array of `{href, label, rel?}`; use `prev` and `next` on adjacent editions. `briefs` is optional and contains `{title, text, source_url?, source_label?}`. The section disappears when the list is absent or empty. A Lab story is also optional; include one only when original work merits coverage. `research_method` accepts `{id, title, paragraphs}` and renders an expandable disclosure only when reporting notes are shown.

### Monthly model release contract

The optional issue-level `model_releases` object contains `title`, `coverage_start`, `coverage_end`, and `records`. Its optional `presentation` is `digest` (the default) or `timeline`; both presentations use the same records. Each record contains:

| Field | Meaning |
| --- | --- |
| `id` | Unique stable identifier for the release event |
| `event_date` | ISO calendar date of the event being covered |
| `event_type` | `announcement`, `preview`, `release`, or `update` |
| `provider`, `model` | Provider and exact model name/version |
| `change` | One concise practical change |
| `status`, `access` | Sourced availability state and access route, as plain text |
| `source_url`, `source_label?` | Primary announcement or release documentation and an optional descriptive label |
| `announcement_date?`, `availability_date?`, `source_publication_date?`, `verified_on?` | Optional ISO calendar dates that preserve separate milestones and the verification date |

For a published issue, the coverage bounds equal the issue's calendar month and every record's event date lies inside that window. Store differing announcement, availability, and source-publication dates in the source register. Choose `event_date` for the event named by `event_type`; do not substitute the date the editor found the source. One model can have several meaningful events, but each entry must add a distinct change.

A draft may use `reference: true` for records from a completed month. The draft visibly labels them as reference coverage. This supports a next-issue rehearsal without presenting earlier releases as new announcements.

To reuse maintained records without copying them, a draft can use this complete module:

```json
{"source_issue": "2026-11", "reference": true, "presentation": "timeline"}
```

`source_issue` must name a published issue with inline model-release records in `content/issues/YYYY-MM.json`. This form permits only `source_issue`, `reference`, and optional `presentation`; it cannot combine a reference with copied titles, coverage bounds, or records. The builder validates the source module and preserves its original coverage dates. The reference form is restricted to drafts.

### Timeline contract

A story's `timeline` contains `title`, `events`, and optional `timezone`, `interval`, and plain-text `caption`. Events are `{id, at, label, event_type?, detail?, source_url, source_label?}`. `at` is an ISO date or an offset-aware timestamp. Timed events require the timeline's IANA timezone, such as `UTC`; date-only events remain date-only. `event_type` displays as a short text label and defaults to `milestone`. Prefer the specific type: `impact`, `recovery`, `closure`, `report-publication`, or another lowercase hyphenated milestone label.

List events chronologically and keep each ID unique. An optional interval is `{start, end, label}`, where `start` and `end` name two timed event IDs. Its duration is calculated from those endpoints. Use distinct labels for impact, recovery, administrative closure, and report publication.

The component is an ordered chronology. Equal spacing indicates reading order, not equal elapsed time. Use a proportional time axis only when a separately designed chart actually maps its spacing to time. Several events on one date retain their individual labels and sources.

### Workflow contract

The story's `diagram` retains `title`, `steps`, `caption`, and optional `source_url` and `source_label`. New figures set `variant` to `sequence`, `decision`, or `feedback`; `sequence` is the default. Steps are `{id, label, description?}` and connections are `{from, to, label?}`. Keep the figure to six steps or fewer. The renderer creates a text equivalent from its relationships.

| Variant | Supported relationship |
| --- | --- |
| `sequence` | Consecutive steps; connections can be inferred for legacy ordered lists |
| `feedback` | Consecutive steps plus one labeled return from the last step to an earlier step |
| `decision` | Five step IDs: `input`, `decision`, `pass`, `fail`, `output`. Connect input to decision, decision to labeled pass/fail branches, and pass to output. An optional labeled fail-to-decision connection represents correction and retry |

Use connections that the source supports. Label decision outcomes and return paths with their meaning, such as "valid", "invalid", or "correct and retry". Keep an ordinary numbered list when sequence alone answers the question. Complex arbitrary graphs require a separate design decision.

## Visual authoring playbook

### Choose the reader question

| Reader question | Format | Authoring rule |
| --- | --- | --- |
| What happened and why does it matter? | Prose | State the event, mechanism, and practical consequence directly |
| How large is the relevant result? | Key fact | Keep the value with its unit, population, date, and source |
| Which alternative fits the need? | Comparison | Align the same attributes and measurement basis across entries |
| What moves through the process? | Sequence | Name the input, transformations, and output in reading order |
| Which condition changes the next step? | Decision | State the decision and label both outcomes |
| What causes the process to repeat or amplify? | Feedback | Show the return connection and state what it carries |
| When did the events happen? | Timeline | Preserve dates, chronological order, and any measured interval |
| Which models changed this month? | Model digest | Use the recurring release records and the issue's calendar-month window |

Use one principal explanation for a relationship. A figure replaces repeated process prose; its caption supplies context or an implication. Keep captions to one useful sentence where possible. Preserve each figure's evidence in its source fields and repository notes, reached through the feature's final two-link row; keep a model's primary source beside its record. A text equivalent preserves essential relationships for readers who cannot use the visual.

### Prepare and review the visual

1. Reserve the format and its verification owner in the [issue brief](editorial/issue-brief-template.md).
2. Gather source records and separate event dates from publication dates. Record units, populations, availability, and access conditions where they change the meaning.
3. Write short labels that name the actual event or action. Prefer one line on a wide layout; allow natural wrapping on mobile instead of shrinking the type.
4. Populate the supported component contract. Keep the facts in one record set so web and print cannot drift.
5. Ask the relevant SME to verify dates, model names, access status, and each asserted process connection during refinement.
6. Generate the draft, then review its desktop, mobile, enlarged-text, and PDF proofs using [the acceptance gate](qa/acceptance-checks.md).

On narrow screens, records and relationships retain a logical reading order with real text labels. In print, keep an event date with its label, a figure with its caption, the model heading and reference label with the first record, and each feature's final links with its preceding content. Longer groups can continue across pages with useful context. Check the previous page's ending together with the next page's opening.

### Sprint 7 extensions

**Planned:** NQ08 adds the general comparison and key-fact specimens and their detailed formatting rules. NQ09 adds the illustration, crop, caption, and credit standards. The current playbook supplies the selection workflow; the next increment completes those supporting standards and the full issue pilot.

## Archive compatibility

September and October retain their original prose, dates, source anchors, images, and downloads. Both receive an explicit skip link and `archive-issue` body class. Their original styles remain authoritative for their individual presentation; `assets/archive.css` only supplies safe reading and navigation improvements. October's generator emits the same compatibility link, body class, and skip target so a future regeneration retains the changes.

The legacy November generator is not part of this build path. It produces the earlier ten-story edition. Use the shared builder for the maintained November issue.

## Review scope

Release review checks 320, 375, 768, and 1280 CSS-pixel widths, 200% text enlargement, heading order, keyboard reachability and focus visibility, diagram reading order, contrast, source links, preserved anchors, and archive navigation. Confirm that the preferred public issue has no closing notes or takeaway section, that each feature has its two-link evidence row, and that the retained illustrations and colors appear in web and PDF. Inspect grayscale proofs for relationships conveyed by labels, connectors, and type. Automated results support manual visual review; they do not establish complete accessibility conformance or stakeholder aesthetic approval.
