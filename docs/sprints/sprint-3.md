# Newsletter Sprint 3

Date: December 3, 2026.

Status: implementation and review in progress.

## Planning

Goal: explain the three November stories through source-backed figures and useful statistics, then deliver matching web, print, and sharing outputs.

The team selected NL-10 through NL-14. Editorial/scientific review, layout/export implementation, and independent QA are separate AI-assisted roles. The stakeholder's direct-writing instruction and removal request apply to every public output.

| Story | Increment | Status |
| --- | --- | --- |
| NL-10 Educational visuals | Three text-based figures explaining the compromised update path, outage amplification, and scientific task | In progress |
| NL-11 Prominent metrics | Values with units, populations, dates, and source or method links | In progress |
| NL-12 Recurring sections | Lab and optional In brief patterns, with selection criteria and no quota padding | In progress |
| NL-13 Current PDF | Print stylesheet and a reviewed PDF generated from maintained November content | In progress |
| NL-14 Sharing package | 1200 × 630 image, canonical/social metadata, summary, caption, and video outline | In progress |

## Implementation checkpoints

Figures use ordered HTML text, captions, and source links so the explanation remains available at narrow widths and without images. Microsoft outage amplification includes an explicit feedback statement. The scientific figure describes the task steps and excludes the removed review discussion.

November retains its three verified stories. The optional brief format is available for future issues; the production rehearsal will demonstrate it with clearly identified sample content.

The exporter uses an isolated browser, local assets, and system-font fallbacks. It records source/artifact hashes and canonicalizes PDF links. The current PDF uses a new filename; the original archived November PDF remains unchanged.

## Review, release, and retrospective

Independent editorial review accepted the figure relationships, metric definitions, direct cost sentence, and requested removals. Export artifact inspection and final candidate checks remain.

The first export matched all 69 checked content items and retained public HTTPS links. Visual review found a crowded label in the printed Microsoft figure; the print column gap was increased before the final export. The initial draft CI correctly flagged the PDF/share references until the reviewed artifacts are committed.

Final export review accepted the five-page PDF and 1200 × 630 sharing image from [run 47201672460](https://github.com/schneidergithub/common-devops-reports/actions/runs/47201672460). Reviewed hashes and source provenance are in [the export review manifest](../qa/2026-11-export-review.json). The original archived downloads remain byte-identical. Final browser acceptance and merge remain.
