# November 2026 educational visuals

Prepared December 3, 2026. These treatments use the verified claims in the [source register](2026-11-source-register.md). They explain the three stories in the [November issue](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/).

## Shared treatment

Use an HTML `figure` with a short title, an ordered list of steps, and a caption. Keep every label and number as real text. The ordered list provides the text equivalent; decorative arrows should be hidden from assistive technology. On a narrow screen, stack the steps in reading order. The caption and source link stay beside the figure in web and print output.

Use the shared publication colors and typography. Keep the existing illustrations as supporting artwork. Each educational figure should explain a relationship that the artwork does not convey on its own.

## 1. cPGuard: the compromised update path

**Figure title:** How the update channel exposed server credentials

| Step | Label | Supporting text |
| --- | --- | --- |
| 1 | Billing server compromised | An attacker reached OPSSHIELD's billing and licensing server. |
| 2 | Update key stolen | The attacker obtained a key for update storage. |
| 3 | Malicious update published | The stolen key enabled a fake cPGuard update. |
| 4 | Servers ran the update as root | The script copied sensitive files, including SSH keys and database credentials. |

**Relationship:** The arrows show the vendor-reported sequence from compromise through update execution. They do not identify the initial exploit or imply that the exposed billing accounts were customer servers.

**Caption:** The compromised update channel delivered attacker-controlled code with root privileges. OPSSHIELD's recovery guidance covered credential rotation and SSH trust replacement.

**Source:** [OPSSHIELD incident disclosure, November 3, 2026](https://opsshield.com/notice/security-incident-disclosure-servermanage.html), investigation, impact, and remediation sections.

**Metric:** About **2,950 customer servers ran the malicious update**. Place the scope directly below the value: **November 2, 02:08–03:20 UTC**. The 7,900 billing-account records belong to a separate population and need no additional metric card.

**Plain-language reading:** An attacker stole an update-storage key after compromising OPSSHIELD's billing and licensing server. The key let the attacker publish a malicious update. Customer servers ran the update as root, and the script copied credentials.

## 2. Microsoft 365: load amplified the gateway failure

**Figure title:** How rerouting amplified the outage

| Stage | Label | Supporting text |
| --- | --- | --- |
| Trigger | Less capacity, more traffic | Routine updates removed nearly 14% of gateway capacity. Redirected Teams traffic and peak demand added load. |
| Failure | Gateway defect exposed | A Windows defect affected Exchange Online gateways on newer hardware. |
| Amplification | Traffic moved to remaining gateways | Automatic rerouting increased load on gateways still serving requests. |

**Feedback relationship:** Connect amplification back to the failure stage with the visible label **More load, more gateway failures**. A stacked layout can use a final text row: **Rerouting fed load back into the remaining gateways.** Keep that relationship explicit when arrows are omitted on mobile or in print.

**Caption:** Reduced capacity and heavier traffic exposed the gateway defect. Automatic rerouting added load to the remaining gateways, spreading disruption worldwide in about two hours.

**Source:** [Microsoft report EX1550543/MO1550821, November 20, 2026](https://www.365fanatic.com/wp-content/uploads/2026/11/postincidentreport-mo1550821.pdf), pages 6–8; PDF hosted by 365fanatic.

**Metrics:**

| Value | Label | Scope beside the value |
| --- | --- | --- |
| 23 hr 50 min | Active customer disruption | November 12, 16:20 to November 13, 16:10 UTC |
| More than 80% | North American gateways unresponsive at peak | Peak unresponsiveness during the November 12–13 disruption |

The recovery timestamps come from page 5. Keep the later November 14 incident closure in the article, separate from the active-impact metric.

**Plain-language reading:** Reduced capacity, redirected traffic, and peak demand exposed a gateway defect. Failed gateways caused traffic to move to remaining gateways. The extra load amplified the failures.

## 3. Terminal-Bench-Science: reconstruct the published finding

**Figure title:** Reconstructing the published finding

| Step | Label | Supporting text |
| --- | --- | --- |
| 1 | Find the original studies | Trace the relevant evidence behind the 2013 meta-analysis. |
| 2 | Apply the inclusion rules | Select admissible study comparisons. |
| 3 | Calculate the group differences | Reconstruct effect sizes from the selected evidence. |

**Relationship:** The three steps describe the agent's scientific task: locate the evidence, select the comparisons, and reconstruct effect sizes.

**Caption:** The task retraces the original studies, selects the required comparisons, and reconstructs group differences from a 2013 meta-analysis.

**Source:** [MDD Executive Function, PR 1513](https://github.com/harbor-framework/terminal-bench-science/pull/1513).

**Status treatment:** **Task merged · November 7, 2026 UTC**. This identifies the delivered milestone directly. Keep the distinction between task acceptance and broader benchmark/paper release in reporting notes.

**Metric selection:** Explain the scientific task above these figures. Use a compact group of at most three cards:

| Value | Label | Source and scope |
| --- | --- | --- |
| About 80 days | Pull request opening to merge | August 18 to November 7, 2026 UTC; [PR 1513](https://github.com/harbor-framework/terminal-bench-science/pull/1513) |
| 124 | Trial entries with reported costs | Public record captured December 3, 2026 |
| $569.47 USD | Sum of reported trial costs | Same 124 entries; [counting method](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/#research-method) |

**Narrative sentence:** The 124 trial entries with reported costs totaled $569.47.

The research-method notes retain the complete population of 136 reported entries, 12 missing costs, explicit zeros, cent conversion, collection time, and excluded cost categories. These definitions belong with the method rather than between the story and its lesson.

**Plain-language reading:** The agent must locate original studies, select eligible comparisons, and calculate effect sizes.

## Editorial review checklist

- Each arrow represents a relationship supported by the linked source.
- Event dates, report dates, and collection dates have separate labels.
- Server, account, gateway, and trial-entry counts retain their population labels.
- Research wording describes group comparisons without making a new causal health claim.
- Captions communicate a lesson and identify the source without repeating a paragraph of the article.
- The visual's essential information survives without color, arrows, or an image.
- Figures and cards remain readable at the agreed narrow widths and in the exported PDF.
