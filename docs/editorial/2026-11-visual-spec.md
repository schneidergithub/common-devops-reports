# November 2026 visual specification

Updated December 3, 2026 for the completed visual formats and stakeholder refinements. The maintained [issue source](../../content/issues/2026-11.json) and [source register](2026-11-source-register.md) hold the content and verification evidence for the [November edition](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/).

## Editorial and display decisions

Retain the cover, Microsoft map, Terminal-Bench-Science illustration, and publication colors. Supporting artwork gives each story an identity; the explanatory figures carry the mechanism, chronology, or task. Each feature has one principal explanatory graphic. Microsoft's additional timeline answers a separate question about timing and duration.

The public edition omits takeaways, reporting notes, the counting disclosure, and the repeated footer. Their supporting fields remain in the repository. Each feature ends with two links: its primary source and a relevant repository evidence record. Figure and metric evidence remains in source data; repeated source rows are suppressed. The model digest retains each record's primary source.

Keep the approved sentence **The 124 trial entries with reported costs totaled $569.47.** Keep the removed task-evaluation paragraph and its two public links absent. No cost or trial-count card repeats that sentence.

## Illustration decisions

All artwork below is reused from the existing approved repository assets. Its file history records the asset version. No new creator or licensing attribution is inferred.

### Cover: trusted package and exposed keys

- **Assets:** [960 × 1200 desktop cover](../../reports/2026-11/assets/fake-update-cover.jpg) and [800 × 600 mobile cover](../../reports/2026-11/assets/fake-update-phone.jpg).
- **Purpose:** Establish the leading security story through an approval mark, a breached package, and exposed keys.
- **Alt:** “A box marked as approved spills silver keys through a red-lit opening.”
- **Caption:** None; the headline and deck supply the factual context.
- **Crop:** Mobile keeps the native 4:3 composition. Preserve the complete approval mark, torn opening, and recognizable keys. Inspect the desktop fill crop and the 53 mm print slot separately for those same focal elements.
- **Color:** Retain the blue approval mark and red opening as part of the illustration. The mark, opening, keys, headline, and alt text also establish meaning without color.

### Microsoft 365: global services

- **Asset:** [1200 × 800 map and service icons](../../reports/2026-11/assets/outage-global-color-icons.jpg).
- **Purpose:** Establish geographic reach and the range of affected services. The feedback figure explains amplification; the timeline explains event order.
- **Alt:** “World map with arcs extending from North America, above symbols for email, meetings, and documents.”
- **Caption:** “One infrastructure failure affected mail, meetings, and documents.”
- **Crop:** Preserve the full 3:2 image, including North America, the arcs, destination regions, and all three service icons. Web uses natural image height; print uses `contain` within a 53 mm height limit.
- **Color:** Retain the blue/coral map and colored service icons. The icons and caption identify the services independently of color.

### Terminal-Bench-Science: review and criticism

- **Asset:** [1536 × 1024 reviewers and robot](../../reports/2026-11/assets/terminal-bench-science-book-of-criticisms.jpg).
- **Purpose:** Give the contribution a recognizable editorial image centered on scientific review. The sequence below the story explains the agent's task.
- **Alt:** “Five smiling men and two frowning androids watch a tiny blue robot type at a burning computer. The men have green checks, the androids have red Xs, and one holds a thick Book of Criticisms.”
- **Caption:** “Review examines the reasoning behind a result.”
- **Crop:** Preserve the full 3:2 composition, including the human reviewers, androids, central robot, review marks, and criticism book. Web uses natural height; print uses `contain` within a 53 mm height limit.
- **Color:** Retain the colorful illustration and green checks/red crosses. Shape, alt text, and the caption preserve the review theme without relying on color.

### Sharing image

- **Asset:** [1200 × 630 current issue preview](../../reports/2026-11/assets/november-share-v3.png).
- **Purpose:** Identify the publication, month, and leading story in a compact preview.
- **Alt:** “Common DevOps, November 2026. A fake security update ran on nearly 3,000 servers. A marked package spills silver keys.”
- **Caption:** None; social metadata supplies the accessible description.
- **Crop:** Review the complete generated card for a legible month and headline and intact cover focal elements. Keep the generated image paired with its export provenance.

## Explanatory visual plan

| Feature / module | Visual | Reader question | Evidence and distinct purpose |
| --- | --- | --- | --- |
| cPGuard | Four-step sequence | How did the compromised infrastructure reach customer servers? | Vendor incident disclosure; follows the update path |
| cPGuard | One key fact | How many customer servers executed the update? | About 2,950 servers in the stated execution window |
| Microsoft 365 | Feedback workflow | Why did rerouting amplify the gateway failures? | Microsoft report, pages 6–8; shows the return of load |
| Microsoft 365 | Incident timeline | When did impact, recovery, closure, and publication occur? | Microsoft report, pages 1 and 5; preserves distinct event meanings and date precision |
| Microsoft 365 | One key fact | How severe was peak regional gateway impact? | More than 80% of North American gateways unresponsive at peak |
| Terminal-Bench-Science | Three-step sequence | What scientific work must the agent reconstruct? | MDD Executive Function contribution; source selection through effect sizes |
| Terminal-Bench-Science | One key fact | How long did the pull request take to reach merge? | About 80 days from opening to merge |
| Terminal-Bench-Science | Existing discussion video | Where can readers watch the contribution commentary? | Named video and ordinary watch link; separate from the analytical figure |
| Monthly model releases | Five-record digest | Which named releases changed in November, and how could they be accessed? | Primary announcements and dated release notes; no cross-provider ranking |

### cPGuard sequence and key fact

**Title:** How the update channel exposed server credentials.

The steps are **Billing server compromised → Update key stolen → Malicious update published → Servers ran the update as root**. They describe the vendor-reported sequence without inventing an initial exploit. The caption supplies the implication: **The stolen key turned a trusted update channel into the route to customer servers.**

The key fact is **About 2,950 customer servers that ran the malicious update**, scoped to **November 2, 2026, 02:08–03:20 UTC**. Billing-account records are a different population and remain in prose.

The final links are [OPSSHIELD disclosure](https://opsshield.com/notice/security-incident-disclosure-servermanage.html) and [Security evidence](2026-11-source-register.md#security-incident).

### Microsoft feedback, chronology, and key fact

**Title:** How rerouting amplified the outage.

The nodes are **Less capacity, more traffic → Gateway failures → Traffic reroutes**. The return connection runs from **Traffic reroutes** to **Less capacity, more traffic**, labeled **Adds load**. The figure's caption records a separate testing gap: **Microsoft's load tests used older machines with fewer cores and different traffic conditions.**

**Timeline title:** Incident timeline. All timed events display in UTC.

| Event | Source value | Precision |
| --- | --- | --- |
| Customer disruption begins | November 12, 2026, 16:20 UTC | Timed |
| Active customer impact ends | November 13, 2026, 16:10 UTC | Timed |
| Incident declared resolved | November 14, 2026, 04:15 UTC | Timed |
| Post-incident report published | November 20, 2026 | Date only |

The interval uses **impact → recovery**, producing **23 hours 50 minutes**. Closure is a later event, and publication has no invented time. The timeline replaces the former duration card. Its even spacing shows reading order rather than an elapsed-time scale.

The remaining key fact is **More than 80% of North American gateways unresponsive at peak**, scoped to the November 12–13 disruption. The final links are the [Microsoft incident report](https://www.365fanatic.com/wp-content/uploads/2026/11/postincidentreport-mo1550821.pdf), hosted by 365fanatic, and [Incident evidence](2026-11-source-register.md#microsoft-365-incident).

### Terminal-Bench-Science sequence and key fact

**Title:** Reconstructing the published finding.

The steps are **Find the original studies → Apply the inclusion rules → Calculate the group differences**. The caption is **The workflow connects original research papers to a reproducible calculation.** It describes reconstruction of study comparisons and effect sizes.

The task status remains **merged November 7, 2026 UTC**. The key fact is **About 80 days, pull request opening to merge**, scoped to August 18–November 7. The direct reported-cost sentence stays in prose. Detailed counting rules and the evidence snapshot remain in the linked repository record.

The final links are [Merged pull request](https://github.com/harbor-framework/terminal-bench-science/pull/1513) and [Research data and method](2026-11-source-register.md#research-metrics-and-correction). The existing discussion video retains a descriptive title and ordinary watch link.

### Model digest

The digest covers **November 1–30, 2026** and contains GPT-6 Cyber, Claude Fable 5.2, Claude Mythos 5.2, GPT-6.2 Astra, and GPT-6.2 Sol. Keep the limited Cyber access, Mythos verification programs, and Astra/Sol API-versus-app-preview distinction explicit. Sol's price comparison names GPT-6.1 Sol; Astra's names GPT-6 Astra. The [model source register](2026-11-source-register.md#november-model-releases) records verification and date provenance.

## Color, text, and proof requirements

Retain the security, reliability, and Lab accents, tinted workflow panels, colored key facts, and approved artwork. Avoid adding repeated internal rules or boxes. The category labels, node labels, event types, metric scopes, and source links remain real text.

For candidate acceptance, review desktop, 375 px and 320 px mobile views, 200% text enlargement, every PDF page and transition, a grayscale proof, and the sharing image. Confirm focal elements survive cover cropping, full body illustrations and captions stay together, source rows stay with their content, the model heading/reference stays with its records, feedback remains explicit when layout stacks, dates stay attached to events, and public section removals remain applied. Use the [visual acceptance gate](../qa/acceptance-checks.md); this specification records intent, while candidate proofs record the observed result. AI-assisted QA and stakeholder aesthetic approval remain distinct.
