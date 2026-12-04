# Newsletter reading system

The maintained issue format uses repository-authored JSON, one Python builder, one HTML template, and shared CSS. It stays compatible with GitHub Pages and needs no client-side JavaScript.

## Visual decisions

| Element | Rule |
| --- | --- |
| Masthead | Common DevOps wordmark, dark ink background, pale blue accent, explicit month and year |
| Cover | Condensed headline, a short deck, and existing editorial artwork; one column below 900 CSS pixels |
| Body | Inter with Arial fallback, 18 px at the browser's default 16 px root size, line height 1.65 |
| Reading width | Feature paragraphs, workflow boxes and illustrated endings share a 64rem maximum width. Introductions and captions use a shorter measure. |
| Headings | One issue h1, story and section h2, brief-item h3; long words and source links can wrap |
| Spacing | Shared rem-based rhythm; narrow screens retain at least 16 px inner content padding |
| Boundaries | One restrained rule marks an article boundary; internal figures and statistics use space and type |
| Sources and captions | Ordinary selectable text, 14–15 px at default root size, directly beside the claim or image |
| Categories | Security, Reliability, and From the Common DevOps Lab remain written labels; color is supplementary |
| Links | Underlined with visible focus; the dark masthead uses a pale focus outline and light content uses blue |
| Statistics | Definition lists with value, meaning, optional scope note, and source; cells stack when space is limited |
| Comparisons | Semantic tables align the same attributes, population, time basis, and units; the first column identifies each row |
| Educational figures | Sequence, decision, and feedback patterns use real HTML labels, connectors, and a text equivalent |
| Timelines | Chronological event lists preserve date precision and keep each date with its event |
| Model releases | A recurring monthly digest aligns date, model, practical change, availability, access, and source |
| Archive | A scoped reading stylesheet improves navigation, wrapping, type size, and focus while retaining each edition's layout |

The palette is paper `#faf8f5`, ink `#191d24`, rule `#b7bec9`, body link `#254eb1`, muted text `#4b5563`, security accent `#84352c`, reliability accent `#265b55`, and Lab accent `#254eb1`. Accent labels use the same written category names in every context. Header blue `#aac3ff` appears on dark ink. Normal body and supporting text target a minimum 4.5:1 contrast ratio.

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
| `sources_html` | Descriptive links to the underlying evidence |
| `related_html` | Relevant previous coverage |
| `figure` | `{src, alt, width, height, caption}`; caption is rich HTML, alt is plain text |
| `diagram` | A sequence, decision, or feedback figure; see the workflow contract below. Legacy ordered steps remain supported |
| `timeline` | A chronological event list with sources and an optional measured interval; see the timeline contract below |
| `comparison` | A small table with a shared comparison basis; see the comparison contract below |
| `metrics` | `[{value, label, note?, source_url?, source_label?}]`; values and labels are real text |
| `metrics_label` | Accessible label for the whole statistic group |
| `after_content` | Additional paragraphs after the primary explanation, useful for development activity or evidence context |
| `video` | `{src, url, title}`; embeds the player and provides an ordinary watch link |
| `links` | Exactly two `{label, url}` objects: the primary source and a relevant supporting record; rendered as the final feature link row |

Keep the research explanation before effort statistics. Put the essential population and unit next to the value; keep detailed counting rules in the linked evidence record. When `links` is present, the renderer suppresses duplicate `sources_html`, `related_html`, and diagram, timeline, comparison, and metric source anchors while retaining their source fields in JSON.

`cover` accepts `{src, mobile_src?, alt, width, height}`. `share_image` accepts `{src, alt, width, height}`; for example a 1200 × 630 issue image. The builder emits Open Graph and Twitter metadata from the same issue fields. `current_pdf` accepts `{href, label}`, such as `{"href": "common-devops-november-2026-current.pdf", "label": "Download current PDF"}`. Only add this field when that export exists.

`navigation` is an array of `{href, label, rel?}`; use `prev` and `next` on adjacent editions. `briefs` is optional and contains `{title, text, source_url?, source_label?}`. The section disappears when the list is absent or empty. A Lab story is also optional; include one only when original work merits coverage. `research_method` accepts `{id, title, paragraphs}` and renders an expandable disclosure within the reporting-notes section.

Issue-level `show_takeaways`, `show_reporting_notes`, and `show_footer` booleans default to `true`. November sets all three to `false`, preserving its analytical fields in the repository while omitting those sections from the public edition. `show_reporting_notes: false` also hides the research-method disclosure. Keep the approved cost sentence, restored illustrations, category colors, and stakeholder removals intact when updating the edition.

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

For a published issue, the coverage bounds equal the issue's calendar month and every record's event date lies inside that window. Optional `announcement_date`, `availability_date`, `source_publication_date`, and `verified_on` fields retain their distinct meanings; explain their evidence in the source register. Choose `event_date` for the event named by `event_type`; do not substitute the date the editor found the source. One model can have several meaningful events, but each entry must add a distinct change.

A draft can reference the maintained published records without copying them: `model_releases: {"source_issue": "2026-11", "reference": true, "presentation": "timeline"}`. This reference form contains only those three fields. The resolver retains the original title, coverage window, records, and source links, and the draft visibly labels the reference month. Inline reference records also require `reference: true` and draft status. Earlier releases retain their original month in a next-issue rehearsal.

### Comparison contract

A story's `comparison` contains `title`, `columns`, and `rows`. `columns` is an array of nonempty plain-text headings; `rows` is an array of plain-text cell arrays, each with exactly the same number of cells as the headings. The first column supplies semantic row headers. Optional `basis`, `caption`, `source_url`, and `source_label` fields provide the shared measurement context, a useful reading note, and evidence. A source URL is HTTPS, or a method fragment such as `#sample-method` in a draft.

Keep headers short and put units in the heading when they apply to the whole column. Use `basis` to state the common population, time or review stage, and conditions. The caption adds interpretation or defines an abbreviated header. Use explicit cells such as `Missing`, `Not available`, or `Not applicable` where needed; an absent value is never silently treated as zero.

The [draft starter](../templates/issue-starter.json) compares three selected records from the same six-record first review. Its columns are `Record`, `Config ID`, `Check`, and `Decision`. The table shows a complete record and the two different missing-field cases. It replaces the repeated Lab explanation; the decision figure explains the rule and the metric strip reports the population totals.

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
| How do alternatives or records differ? | Comparison | Align the same attributes, units, population, and time basis across entries |
| What moves through the process? | Sequence | Name the input, transformations, and output in reading order |
| Which condition changes the next step? | Decision | State the decision and label both outcomes |
| What causes the process to repeat or amplify? | Feedback | Show the return connection and state what it carries |
| When did the events happen? | Timeline | Preserve dates, chronological order, and any measured interval |
| Which models changed this month? | Model digest | Use the recurring release records and the issue's calendar-month window |

Use one principal explanatory graphic per feature. Add another only when it answers a distinct reader question: Microsoft's feedback figure explains amplification while its timeline establishes event order and duration. The draft Lab's decision figure states the rule while its comparison shows concrete applications. Record each purpose in the issue brief. A figure replaces repeated process prose; its caption supplies context or an implication. Keep captions to one useful sentence where possible and use the issue's source-link convention. A text equivalent preserves essential relationships for readers who cannot use the visual.

### Prepare and review the visual

1. Reserve the format and its verification owner in the [issue brief](editorial/issue-brief-template.md).
2. Gather source records and separate event dates from publication dates. Record units, populations, availability, and access conditions where they change the meaning.
3. Write short labels that name the actual event or action. Prefer one line on a wide layout; allow natural wrapping on mobile instead of shrinking the type.
4. Populate the supported component contract. Keep the facts in one record set so web and print cannot drift.
5. Ask the relevant SME to verify dates, model names, access status, and each asserted process connection during refinement.
6. Generate the draft, then review its desktop, mobile, enlarged-text, and PDF proofs using [the acceptance gate](qa/acceptance-checks.md).

On narrow screens, records and relationships retain a logical reading order with real text labels. In print, keep an event date with its label, a figure with its caption/source row, and a model heading/reference label with its records. Keep a short takeaway group with its heading when that optional section is shown. Longer groups can continue across pages with useful context. Check the previous page's ending together with the next page's opening.

### Key facts and fair comparisons

Use the existing `metrics` format for one, two, or three useful facts. Keep the value, unit, population, relevant time, and source together. A fraction such as `4 of 4` retains its denominator. A short scope note belongs beside the value; an audit procedure belongs in the linked evidence record. State the result directly and keep its factual scope precise.

Comparison rows must share a measurement basis. Align units, denominators, collection windows, and conditions before comparing numbers. Identify provider-reported model claims and access states; a monthly release digest does not create a benchmark ranking. Separate cards may describe different scenario inputs, such as workers, requests per minute, and retries per request, when every card labels its own unit and purpose.

Avoid repeating the same result in prose, a chart, and a metric strip. Retain a second presentation only when it answers a different question. The draft's one/two/three metric groups demonstrate layout choices; their synthetic labels and method remain visible. Its three-row comparison explains individual inclusion decisions without restating the six-record and two-return totals.

Keep a small comparison together in print. If a longer table continues, preserve header context. At narrow widths and enlarged text, keep normal word wrapping and readable column widths inside the named, keyboard-accessible table scroll region. Preserve native row/column headers and a visible focus indicator; do not split identifiers, hide content, or shrink text below the supporting-text scale. Print removes the scroll constraint. Use the [acceptance gate](qa/acceptance-checks.md) to review the rendered table and statistics.

### Illustration, caption, and crop standards

| Role | Editorial job | Treatment |
| --- | --- | --- |
| Cover illustration | Establish the issue's leading idea and visual identity | Strong focal subject; headline and deck carry the factual claim |
| Story illustration | Give the feature character and context | Keep it when its role differs from the analytical figure |
| Explanatory figure | Show a supported sequence, decision, feedback relationship, chronology, or comparison | Real HTML labels, explicit relationships, and accessible structure |
| Documentary image | Show a relevant source object or observed state | Identify the source and capture context; preserve necessary detail |
| Sharing image | Identify the issue in a compact preview | Keep the month, headline, and focal subject legible at 1200 × 630 |

For every retained image, record the asset path/version, purpose, relevant source or recorded credit, alt text, caption decision, focal elements, and desktop/mobile/print crop behavior. Reuse approved artwork deliberately. Preserve the current November illustrations and color treatments; a workflow's presence alone is not a reason to remove supporting art.

Alt text describes the relevant visible content. A caption supplies useful context or interpretation, usually in one sentence, and should not repeat the alt text or headline. Essential conclusions, source links, and labels remain in HTML even when artwork contains words. Record known creator or license requirements accurately; do not invent an attribution for an existing asset.

November and the draft use the supplied 800 × 600 mobile cover at its native 4:3 ratio. Preserve the approval mark, torn opening, and recognizable keys. The desktop cover fills its existing slot, and the print cover fills a 53 mm slot; inspect those crops separately. Story illustrations retain their full aspect ratio on web and use `contain` within a 53 mm print limit. Keep the image and its HTML caption together.

Retain the publication's category accents, tinted workflow panels, colored key facts, and approved artwork. Written category names, shapes, and labels carry meaning independently of color. Check the actual PDF's color treatment and contrast as well as the screen version. Avoid adding internal rules or boxes merely to separate content that spacing and type already distinguish.

The [November visual specification](editorial/2026-11-visual-spec.md) records the published edition's image and explanatory-visual decisions. The [December pilot brief](editorial/2026-12-pilot-brief.md) records the draft specimens, reference coverage, and proof requirements. Inspect desktop, mobile, enlarged-text, every PDF page and transition, a grayscale proof, and the generated share card for the candidate revision before visual acceptance. AI-assisted visual QA records observed behavior; stakeholder aesthetic approval is a separate decision.

## Archive compatibility

September and October retain their original prose, dates, source anchors, images, and downloads. Both receive an explicit skip link and `archive-issue` body class. Their original styles remain authoritative for their individual presentation; `assets/archive.css` only supplies safe reading and navigation improvements. October's generator emits the same compatibility link, body class, and skip target so a future regeneration retains the changes.

The legacy November generator is not part of this build path. It produces the earlier ten-story edition. Use the shared builder for the maintained November issue.

## Review scope

Release review checks 320, 375, 768, and 1280 CSS-pixel widths, 200% text enlargement, heading order, keyboard reachability and focus visibility, diagram reading order, contrast, source links, preserved anchors, and archive navigation. Automated results support manual visual review; they do not establish complete accessibility conformance.

## Editorial identity and navigation (Sprint 8)

Keep the dark masthead, blue Common DevOps highlight, prominent month/year, Inter body and Barlow Condensed display faces, approved cover artwork, and written category names with their accents. The recurring descriptor is “Monthly engineering briefing.” Web fonts retain fallbacks; print deliberately uses Arial for reproducible exports.

Place the contents beneath the lead deck and before the cover artwork in source order. Each story supplies a concise `nav_label`; fallback is its title. Keep stable story IDs, visible keyboard focus, a focusable contents target, and a return link in the story header, separate from the two final source links. The model module may supply `nav_label`; all records and full access statements remain unchanged.

Use `--editorial-width` for feature paragraphs, workflows and illustrated endings. Use `--measure` for supporting copy and captions, and `--digest-columns` for aligned desktop bulletin headings and rows. On screens up to 36rem, the closing illustration fills the column below the finding. On wider screens it sits beside the finding and grows to 24rem. Mobile digest entries stack. The print timeline uses four chronological columns to keep the outage story, statistic and source links together.

Visual guards run within `qa_site.py`: exact approved art identities, visible rendering, category colors, workflow tints, typography, model-field/source parity and keyboard anchor behavior. Screenshots and actual PDF inspection remain necessary; guards are not a pixel-perfect comparison or full accessibility certification.
