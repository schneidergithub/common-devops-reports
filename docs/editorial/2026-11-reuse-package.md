# November 2026 reuse package

Prepared December 3, 2026 from the verified [November issue](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/). These are prepared drafts; no social post or message has been sent.

## Short social summary

A security update ran attacker-controlled code as root. A Microsoft 365 outage spread as rerouting increased the load on remaining gateways. Our Terminal-Bench-Science task asks agents to reconstruct a published finding from the original studies.

November's Common DevOps issue connects three engineering practices: replace exposed trust, test production failure conditions together, and trace research findings to their source evidence.

Read the incident explanations and the MDD Executive Function contribution by Ian Miller and Aaron Schneider:

https://www.aaronschneider.org/common-devops-reports/reports/2026-11/

## Visual caption

A trusted update channel delivered malicious code with root privileges. The cPGuard incident shows why credential rotation and SSH trust replacement belong in recovery.

Full story: https://www.aaronschneider.org/common-devops-reports/reports/2026-11/#story-5

## Preview-image content

| Field | Content |
| --- | --- |
| Brand | Common DevOps |
| Issue label | November 2026 |
| Headline | A fake security update ran on nearly 3,000 servers |
| Supporting line | Update security. Resilience testing. Scientific evaluation. |
| Destination | https://www.aaronschneider.org/common-devops-reports/reports/2026-11/ |
| Alternative text | Common DevOps, November 2026. A fake security update ran on nearly 3,000 servers. A marked package spills silver keys. |

Use the existing cPGuard cover artwork and shared publication styling in a 1200 × 630 preview. Keep the headline as editable template text and leave a safe margin around it. The preview must remain readable when reduced to a small feed image.

## Discussion or video outline

Suggested length: six to eight minutes. Use the three educational figures as the visual sequence.

| Segment | Discussion points | On-screen material |
| --- | --- | --- |
| Opening | Trust depends on the process behind an update, a service, or a research result. Introduce the three November stories. | Issue title and three topic labels |
| cPGuard | Trace the stolen update key through malicious publication and root execution. Explain why recovery includes credentials and SSH trust. | Compromised update-path figure; about 2,950 customer servers |
| Microsoft 365 | Explain the combined capacity and traffic conditions, gateway defect, and rerouting amplification. Compare production conditions with the load-test environment. | Outage feedback figure; active disruption of 23 hr 50 min |
| Terminal-Bench-Science | Introduce the MDD Executive Function task and credit Ian Miller and Aaron Schneider. Explain how agents locate original studies, select admissible comparisons, and reconstruct group differences from the 2013 meta-analysis. | Three-step task figure and PR 1513 |
| Engineering actions | Follow exposed credentials to trusting systems. Exercise production-like failures together. Trace research conclusions back to original studies. | Three takeaways from the issue |
| Closing question | Which dependency in your current work deserves a closer check: its update path, its failure conditions, or its source evidence? | Canonical issue URL |

## Evidence for reuse

- cPGuard: [OPSSHIELD incident disclosure](https://opsshield.com/notice/security-incident-disclosure-servermanage.html).
- Microsoft 365: [Microsoft report EX1550543/MO1550821](https://www.365fanatic.com/wp-content/uploads/2026/11/postincidentreport-mo1550821.pdf), hosted by 365fanatic.
- Scientific contribution: [PR 1513](https://github.com/harbor-framework/terminal-bench-science/pull/1513) and [authorship metadata](https://github.com/harbor-framework/terminal-bench-science/blob/0c9b52723f35d39505b57e349c403dc9bdc66e46/tasks/life-sciences/neuroscience/mdd-executive-function/task.toml).
- Definitions, dates, and corrections: [November source register](2026-11-source-register.md).

Before reusing this package after another factual correction, compare its numbers and causal wording with the maintained issue and source register.

## Story-specific distribution assets (Sprint 9)

Use the matching destination when attaching a PNG. A fragment link does not give social crawlers a separate Open Graph image; upload the chosen card explicitly. These assets are prepared, not posted. Full images are 1200×630; companion `-thumbnail.png` files show the reviewed 300×158 crop-free reduction.

| Asset | Destination |
| --- | --- |
| [Monthly cover](../../reports/2026-11/assets/november-share-v3.png) | [Complete November issue](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/) |
| [Microsoft outage](../../reports/2026-11/assets/november-share-outage.png) | [Reliability story](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/#story-2) |
| [Terminal-Bench-Science](../../reports/2026-11/assets/november-share-research.png) | [Research story](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/#terminal-bench-science) |
| [Model bulletin](../../reports/2026-11/assets/november-share-models.png) | [Five-model digest](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/#model-releases) |

The model card contains the five existing names/providers/event dates. Full availability and primary links remain in the digest. Artwork is reused from approved issue sources; no new incident or performance claim is added.
