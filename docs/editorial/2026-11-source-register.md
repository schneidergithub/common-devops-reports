# November 2026 source register

Verification date: December 3, 2026. This register supports the three features and monthly model-release digest in the [November web edition](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/). Incident findings and model capability claims remain attributed to the reporting organizations. Engineering takeaways are Common DevOps interpretation.

## Security incident

Primary source: [OPSSHIELD incident disclosure](https://opsshield.com/notice/security-incident-disclosure-servermanage.html), published November 3, 2026.

| Claim | Evidence location | Disposition |
| --- | --- | --- |
| Billing/licensing compromise and stolen update-storage key | Investigation narrative and UTC timeline | Verified as the vendor's findings; the exact initial-access request was not logged |
| About 2,950 customer servers executed the update | Impact table | Retain the approximate count and distinguish it from account exposure |
| Distribution/execution window of 02:08–03:20 UTC on November 2 | UTC timeline | Verified; do not describe this as the full intrusion duration |
| Root-level collection of sensitive files | Fake-update behavior section | Verified; article uses examples rather than reproducing operational indicators |
| About 7,900 billing accounts exposed | Impact table | Separate population from affected servers |
| Corrective updates and credential/key replacement | Remediation sections | Attribute the steps to the vendor; removal of known components is not a claim of complete recovery |

The takeaway about following exposed credentials to other trusting systems is editorial analysis grounded in the vendor's remediation guidance. Historical links to the node-ipc and LiteLLM articles supply related reporting, not evidence that the incidents shared an attacker or identical mechanism.

## Microsoft 365 incident

Source: Microsoft-authored [post-incident report EX1550543/MO1550821](https://www.365fanatic.com/wp-content/uploads/2026/11/postincidentreport-mo1550821.pdf), dated November 20, 2026. The accessible PDF is hosted by 365fanatic, not a Microsoft domain; the article identifies the host.

| Claim | PDF location | Disposition |
| --- | --- | --- |
| Gateway defect, operational load conditions, and redistribution | Pages 2 and 6–8 | Verified; scope to the Exchange Online gateway configuration |
| Nearly 14 percent of gateway capacity unavailable | Page 6 | Retain as capacity, not percentage of customers |
| Global spread in about two hours and more than 80 percent of North American gateways unresponsive at the low point | Page 8 | Retain the geographic and system scope in the visual labels |
| Active impact ended before the incident was declared resolved | Page 5 and recovery timeline | Distinguish November 13 recovery from November 14 closure |
| 23 hours 50 minutes of active customer disruption | Page 5 timestamps | Calculated from November 12 16:20 UTC to November 13 16:10 UTC |
| Enterprise delivery completed; some inactive-consumer messages expired | Page 3 | Correct the overbroad all-email statement |
| Test hardware and traffic differed from the conditions exposing the defect | Page 6 | Verified; supports the production-representativeness lesson |

The report also excludes malicious activity and AI tooling as causes. The concise article attributes the infrastructure defect directly rather than adding an unrelated AI-causation discussion. The testing takeaway is editorial interpretation.

### Incident timeline and feedback figure

The timeline uses the report's explicit timestamps for impact, recovery, and closure. Report publication is a date-only event. The impact interval ends at customer recovery, before monitoring and backlog recovery finished.

| Event | Source value | Evidence location |
| --- | --- | --- |
| Customer disruption begins | November 12, 2026, 16:20 UTC | Page 5, Incident Start Date and Time |
| Active customer impact ends | November 13, 2026, 16:10 UTC | Page 5, final customer-impact recovery milestone |
| Incident declared resolved | November 14, 2026, 04:15 UTC | Page 5, extended monitoring and service stability |
| Report published | November 20, 2026; date only | Page 1, Report Date |

The renderer calculates **23 hours 50 minutes** from the impact and recovery timestamps. It does not use incident closure as the duration endpoint. Date-only publication has no invented time of day.

The feedback figure maps the report's mechanism on pages 6–8: reduced gateway capacity and heavier traffic expose the defect; failed gateways trigger traffic redistribution; requests add load to the remaining gateways. The return connection is labeled **Adds load**. The caption records the distinct testing gap: older hardware, fewer cores, and different traffic conditions.

## November model releases

The digest covers November 1–30, 2026. Each record retains event, announcement, availability, source-publication, and verification dates separately. Access describes the launch announcement or dated release note. Capability and efficiency descriptions summarize the providers' release claims.

| Model | Release event | Access at launch | Primary evidence |
| --- | --- | --- | --- |
| GPT-6 Cyber | November 5, 2026 | API and Codex for selected approved Daybreak Red customers | [OpenAI announcement](https://openai.com/index/introducing-gpt-6-cyber/), publication date and Expanding access to trusted defenders |
| Claude Fable 5.2 | November 9, 2026 | Claude apps, Claude Code, API, and cloud platforms | [Anthropic announcement](https://www.anthropic.com/claude-fable-and-mythos-5-2), introduction and Availability |
| Claude Mythos 5.2 | November 9, 2026 | Cyber and Life Sciences Verification Programs | [Anthropic announcement](https://www.anthropic.com/claude-fable-and-mythos-5-2), introduction and Availability |
| GPT-6.2 Astra | November 17, 2026 | API available; ChatGPT Work and Codex desktop preview | [OpenAI announcement](https://openai.com/index/introducing-gpt-6-2-astra-sol/), [Model Release Notes](https://help.openai.com/en/articles/9624314-model-release-notes), and [ChatGPT release notes](https://help.openai.com/en/articles/6825453-chatgpt-release-notes) |
| GPT-6.2 Sol | November 17, 2026 | API available; ChatGPT Work and Codex desktop preview | The same OpenAI launch article and November 17 release-note entries |

Anthropic states that Fable and Mythos use the same underlying model. Fable has the broadly available safeguards configuration; Mythos access requires verification for the described cybersecurity or life-sciences applications. The two records represent named release variants.

OpenAI's [Product index](https://openai.com/news/product-releases/?display=list) separately confirms that the Astra/Sol launch article was published on November 17. Its Model Release Notes date the API release; the ChatGPT release notes identify the Work and Codex desktop experiences as previews. These access states remain explicit in the digest.

The Sol pricing statement names its comparison baseline: **GPT-6.1 Sol's standard API token prices**. The Astra statement compares token prices with GPT-6 Astra. The digest does not convert vendor-specific capability or price statements into a cross-provider ranking.

## Scientific contribution

- [PR 1513](https://github.com/harbor-framework/terminal-bench-science/pull/1513): opened August 18, 2026 at 19:49:17 UTC; merged November 7 at 04:47:14 UTC. Elapsed time is approximately 80.37 days.
- [Author and task metadata at the merge commit](https://github.com/harbor-framework/terminal-bench-science/blob/0c9b52723f35d39505b57e349c403dc9bdc66e46/tasks/life-sciences/neuroscience/mdd-executive-function/task.toml): Ian Dennis Miller and Aaron Schneider.
- [Merged task instructions](https://github.com/harbor-framework/terminal-bench-science/blob/0c9b52723f35d39505b57e349c403dc9bdc66e46/tasks/life-sciences/neuroscience/mdd-executive-function/instruction.md): reconstruct admissible study comparisons and effect sizes from original articles underlying Snyder's 2013 meta-analysis.
- [Reviewer discussion of discoverability](https://github.com/harbor-framework/terminal-bench-science/pull/1513#issuecomment-6695851133), [author response](https://github.com/harbor-framework/terminal-bench-science/pull/1513#issuecomment-6699821098), and [alternative-interpretation discussion](https://github.com/harbor-framework/terminal-bench-science/pull/1513#issuecomment-6702081852): support the explanation that review examined agent behavior, instructions, and grading assumptions.

The merge date is explicitly UTC. In New York it occurred late on November 6. Task acceptance is distinct from releasing the full benchmark or research paper; the article makes no claim about the current release status of either.

## Research metrics and correction

The [dated evidence snapshot](../../reports/2026-11/pr1513-evidence-2026-12-03.json) was collected on December 3, 2026 at 19:37:38 UTC from the public pull-request record. It contains comment and review indexes plus relevant bot-post excerpts. Result posts were created between August 18 and November 7, before the merge; their retrieved bodies may include later edits. This is not an immutable merge-time archive.

| Measure | Captured result | Definition |
| --- | --- | --- |
| Discussion comments | 230 | Retrievable comment bodies from three paginated REST results |
| PR metadata comment counter | 231 | A distinct API counter; the discrepancy is retained rather than concealed |
| Commits | 216 | PR metadata counter |
| Formal reviews | 6 | Retrieved review submissions |
| Combined activity records | 452 | 216 + 230 + 6; not an exhaustive GitHub timeline-event count |
| Automated job-analysis summaries | 41 across 40 posts | Includes summaries reporting partial or failed analysis |
| Reported trial entries | 136 | Individual trial-result cells, excluding Average columns |
| Entries with numeric costs | 124 | Dollar or cent values, including explicit zero |
| Explicit zero-cost entries | 4 | Included in the 124, not treated as missing |
| Entries without numeric costs | 12 | Unknown; excluded from the cost total |
| Reported cost total | $569.47 USD | Sum of displayed trial costs, using decimal arithmetic |

The previous 117-entry total of $568.79 exactly matches the dollar-formatted subset. Seven entries used cent notation: four zeros plus 16.6, 33.7, and 17.7 cents. Those add $0.68 and bring the result to 124 priced entries and $569.47. This register preserves the correction and links the evidence used to reproduce it.

These are development runs across task revisions, including ordinary, hinted, and adversarial runs. The sum excludes aggregate averages, automated analysis costs, CI, human time, and unreported expenses. It is not total project expenditure or a controlled model comparison.

Identity checks found 91 distinct explicit trial-ID headings and no duplicated job-and-position keys. Stable identifiers are not available for every cell, so the article says "reported trial entries" rather than asserting independently verified distinct executions. The 124 cells with identifiers and the 124 cells with numeric costs are different populations whose counts happen to match.

To reproduce the audit from the repository root:

```bash
python3 scripts/audit_pr1513_metrics.py reports/2026-11/pr1513-evidence-2026-12-03.json
```

The script preserves missing values, converts cents with decimal arithmetic, and reports the available identity checks. The cost total and entry counts were also checked with a separate table parser during Sprint 1.

## Earlier observations resolved without a defect change

The apparent duplicate Microsoft date and repeated "Merged" label in extracted text came from visually hidden and accessibility-hidden spans. The rendered and accessible readings were intentional. Their accessibility structure is preserved; the merge date received a UTC qualification for accuracy.

The maintained November source is `reports/2026-11/index.html` with `november.css`. Its original ten-story Markdown and PDF are historical artifacts. The legacy November builder must not overwrite the revised web edition.
