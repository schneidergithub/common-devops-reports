# December 2026 draft production pilot brief

Prepared December 3, 2026. This is an AI-assisted publishing pilot using the [draft starter](../../templates/issue-starter.json). The three feature stories and their measurements are synthetic. The model module references verified November releases.

## Scope and owners

- **Issue identifier:** December 2026; `status: draft`.
- **Purpose:** Exercise a complete issue through the shared build, visual formats, reading checks, PDF/share export, and candidate review.
- **Publication:** No December archive release. Draft HTML and exports remain under ignored `tmp/` or `_build/`, with the draft banner and `noindex, nofollow` metadata.
- **Editorial source cutoff:** December 3, 2026, 22:28:39 UTC, when this Sprint 7 authoring task began. The source baseline is commit `2a3241c5010422dcb72c12d68a624593190d72d2` and its maintained November records. No additional model announcements are selected during this pilot.
- **Editor / technical and AI-model verification:** The AI-assisted editorial/SME agent, with delivery-lead confirmation of the primary model sources in Sprint 6.
- **Implementation / acceptance:** Frontend owns the shared renderer; independent QA checks the data contracts and actual proofs; the delivery lead owns integration, provenance, and release evidence.
- **Review distinction:** AI-assisted visual acceptance records observed layout and reading results. Stakeholder aesthetic approval remains a separate judgment.

## Selected features and synthetic inputs

| Feature | Reader question | Synthetic population / time basis | Source |
| --- | --- | --- | --- |
| Recovery drill | What belongs in a reproducible rollback target? | One invented drill, December 1–3; four verification checks after recovery | `#sample-method` |
| Lab validation | Which release records meet the evidence rule? | Six invented records at their first review; two require correction | `#sample-method` |
| Capacity exercise | How do retries return work to a busy service? | Eight workers, 120 new requests/minute before retries, maximum two additional attempts per original request | `#sample-method` |

The recovery timeline uses invented planning and report dates, plus disruption/diagnosis at 09:00 UTC, recovery at 09:18, and closure at 09:30 on December 2. Its 18-minute interval is explicitly **impact → recovery**. Date-only events stay date-only; the two 09:00 events remain separate records.

The Lab comparison uses these selected rows from the same six-record first review:

| Record | Config ID | Check | Decision |
| --- | --- | --- | --- |
| R01 | cfg-101 | Recorded | Include |
| R05 | Missing | Recorded | Return for correction |
| R06 | cfg-106 | Missing | Return for correction |

“Check” means that the record contains a completed recovery check. R01–R04 contain both required fields. R05 lacks the configuration identity; R06 lacks the completed check. R05 and R06 return for correction and revalidation. The table replaces the redundant Lab sentence and adds concrete examples to the decision rule. It does not add a second population or duplicate the six/two totals.

## November model reference

- **Coverage:** November 1–30, 2026, inclusive calendar dates. These dates remain attached to November.
- **Verification date:** December 3, 2026, as recorded in each maintained release record.
- **Selection cutoff:** November 30 for release-event dates; the editorial snapshot above fixes the records used by this pilot.
- **Verification owner:** Editorial / AI-model SME, with delivery-lead primary-source confirmation.
- **Presentation:** Timeline with the visible label **Reference roundup · November 2026**.
- **Data reuse:** `model_releases` contains only `source_issue: "2026-11"`, `reference: true`, and `presentation: "timeline"`. The renderer resolves the five records from the published November issue without copying them into the starter.

| Named release | Release event | Access at the cited release | Primary evidence |
| --- | --- | --- | --- |
| GPT-6 Cyber | November 5 | Limited release through API and Codex for selected approved Daybreak Red customers | [OpenAI announcement](https://openai.com/index/introducing-gpt-6-cyber/) |
| Claude Fable 5.2 | November 9 | Claude apps, Claude Code, API, and cloud platforms | [Anthropic announcement](https://www.anthropic.com/claude-fable-and-mythos-5-2) |
| Claude Mythos 5.2 | November 9 | Cyber and Life Sciences Verification Programs | [Anthropic announcement](https://www.anthropic.com/claude-fable-and-mythos-5-2) |
| GPT-6.2 Astra | November 17 | API available; ChatGPT Work and Codex desktop preview | [OpenAI announcement](https://openai.com/index/introducing-gpt-6-2-astra-sol/) |
| GPT-6.2 Sol | November 17 | API available; ChatGPT Work and Codex desktop preview | [OpenAI announcement](https://openai.com/index/introducing-gpt-6-2-astra-sol/) |

The [November source register](2026-11-source-register.md#november-model-releases) records supporting release notes and publication-date evidence. Preserve the API/app-preview distinction and verified-access requirements. Sol's price baseline remains GPT-6.1 Sol; Astra's remains GPT-6 Astra. The reference timeline reports no December model news.

## Visual plan

| Module | Format and principal question | Distinct supporting purpose |
| --- | --- | --- |
| Recovery | Sequence: select a matched application/configuration pair, restore it, check behavior | Timeline answers when the drill events occur and measures impact to recovery; one metric reports four of four checks |
| Lab | Decision: are both required fields present? | Three-row comparison shows individual applications; two metrics report the six-record population and two returns |
| Capacity | Feedback: busy workers → waiting requests → retries → more requests | Three metrics define the worker count, incoming rate, and retry limit |
| Models | Reference timeline: which verified November releases occurred when? | Each record retains the provider's practical change, access state, and source |

The workflow and timeline sources resolve to the visible sample method. Every synthetic value is labeled. Preserve all three metric groups at **one, two, and three values**. Keep three briefs and the takeaways; the draft's reporting notes and method explain its synthetic scope.

## Artwork, caption, crop, and color decisions

- **Cover assets:** Reuse `fake-update-cover.jpg` and the 800 × 600 `fake-update-phone.jpg` from the November assets. Their purpose is to exercise the established cover and export path.
- **Cover alt:** “An approved package spills silver keys. Existing November artwork reused for this publishing rehearsal.” No extra cover caption; the draft heading, deck, and notes establish context.
- **Focal elements:** Keep the approval mark, torn opening, and recognizable keys. Mobile uses the native 4:3 image; review the desktop fill crop and 53 mm print slot separately.
- **Body artwork:** Omitted. The sequence, decision, feedback, comparison, and timeline carry the explanation as real text and structured relationships.
- **Component captions:** The comparison defines “Check”; the population and review stage appear in its basis. Workflow titles and sources supply context without repeated step summaries.
- **Sharing preview:** Existing November artwork remains the draft metadata placeholder. Review the pilot's generated 1200 × 630 share card with the draft title and its export provenance; no December social publication is part of this pilot.
- **Color:** Retain the publication masthead, reliability/Lab accents, tinted figure panels, and colored metric values. Labels and relationships remain understandable in grayscale.
- **Credit:** Reused repository artwork retains its recorded asset history. No additional creator or license attribution is invented.

## Acceptance and measurement

Run the shared build, static checks, focused component tests, reader tasks, browser checks, and PDF/share export against one candidate revision. Review 1280 px desktop, 375 px and 320 px mobile views, 200% text enlargement, every PDF page and transition, and the share image. Include a grayscale proof. Keep comparison rows with their headers, event dates with labels, captions/source rows with their figures, and the model heading/reference label with the model records.

The complete pilot must preserve the draft banner, source-method access, reference-month label, all three workflow patterns, same-time and date-only events, long labels, comparison semantics, and metric group sizes. Confirm that no December archive entry or published draft output is created. Root records the candidate-specific functional and independent visual results in the Sprint 7 delivery evidence.

`tmp/s7-authoring-log.json` records the actual UTC start/end and observed elapsed span for this editorial task. The earlier Sprint 6 log records the initial draft creation separately. The rehearsal automation report measures its own run. These are observed AI-assisted task and automation spans, not measured human labor or the original planning estimates.
