# Newsletter Sprint 3

Date: December 3, 2026.

Status: complete and deployed.

## Planning

Goal: explain the three November stories through source-backed figures and useful statistics, then deliver matching web, print, and sharing outputs.

The team selected NL-10 through NL-14. Editorial/scientific review, layout/export implementation, and independent QA are separate AI-assisted roles. The stakeholder's direct-writing instruction and removal request apply to every public output.

| Story | Increment | Status |
| --- | --- | --- |
| NL-10 Educational visuals | Three text-based figures explaining the compromised update path, outage amplification, and scientific task | Done |
| NL-11 Prominent metrics | Values with units, populations, dates, and source or method links | Done |
| NL-12 Recurring sections | Lab and optional In brief patterns, with selection criteria and no quota padding | Done |
| NL-13 Current PDF | Print stylesheet and a reviewed PDF generated from maintained November content | Done |
| NL-14 Sharing package | 1200 × 630 image, canonical/social metadata, summary, caption, and video outline | Done |

## Implementation checkpoints

Figures use ordered HTML text, captions, and source links so the explanation remains available at narrow widths and without images. Microsoft outage amplification includes an explicit feedback statement. The scientific figure describes the task steps and excludes the removed review discussion.

November retains its three verified stories. The optional brief format is available for future issues; the production rehearsal will demonstrate it with clearly identified sample content.

The exporter uses an isolated browser, local assets, and system-font fallbacks. It records source/artifact hashes and canonicalizes PDF links. The current PDF uses a new filename; the original archived November PDF remains unchanged.

## Review, release, and retrospective

Independent editorial review accepted the figure relationships, metric definitions, direct cost sentence, and requested removals. Export artifact inspection and final candidate checks completed as recorded below.

The first export matched all 69 checked content items and retained public HTTPS links. Visual review found a crowded label in the printed Microsoft figure; the print column gap was increased before the final export. The initial draft CI correctly flagged the PDF/share references until the reviewed artifacts are committed.

Final export review accepted the five-page PDF and 1200 × 630 sharing image from [run 47201672460](https://github.com/schneidergithub/common-devops-reports/actions/runs/47201672460). Reviewed hashes and source provenance are in [the export review manifest](../qa/2026-11-export-review.json). The original archived downloads remain byte-identical. Final browser acceptance and merge completed as recorded below.

[PR 24](https://github.com/schneidergithub/common-devops-reports/pull/24) merged as `b19f87306f314d3580d1875ee8beea424a5de192`. [Final candidate run 47202103790](https://github.com/schneidergithub/common-devops-reports/actions/runs/47202103790) passed all 12 viewport cases, three enlarged-text checks, keyboard/disclosure checks, and current PDF/evidence/October PDF downloads. Independent review accepted the new figure and metric layouts at 320 px, 200% text, and 1280 px; the delivery lead inspected 375 px.

Retrospective: source-backed HTML figures preserve explanations across screen and print. Actual PDF inspection found a defect that build success did not reveal; increasing column spacing resolved it. A dedicated current-edition filename preserves historical exports while making the revised article portable. The next sprint makes this validation path repeatable and records a measured baseline.

[GitHub Pages deployment 47202684277](https://github.com/schneidergithub/common-devops-reports/actions/runs/47202684277) and the main-branch quality run succeeded for the merged Sprint 3 revision.
