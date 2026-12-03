#!/usr/bin/env python3
"""Recompute PR 1513 newsletter metrics from the dated evidence excerpt.

Usage:
    python3 scripts/audit_pr1513_metrics.py reports/2026-11/pr1513-evidence-2026-12-03.json

The input records all issue-comment IDs plus exact result-table excerpts,
Job Analysis summary lines, and explicit trial headings from public bot posts.
It is a dated snapshot of currently retrievable comment bodies, not a claim
that comment text is immutable. No Harbor Hub private data is accessed.

Count trial result cells, not aggregate Average columns or analysis costs.
Preserve missing prices as null and explicit zero prices as Decimal("0").
Convert cents with Decimal / 100. Cost calculations use no floating-point arithmetic.
"""
import argparse
from collections import Counter
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re


DOLLARS = re.compile(r"\$([0-9][0-9,]*(?:\.[0-9]+)?)")
CENTS = re.compile(r"([0-9]+(?:\.[0-9]+)?)¢")
JOB = re.compile(r"https://hub\.harborframework\.com/jobs/([a-f0-9-]{36})")


def cells(line):
    return [value.strip() for value in line.split("|")[1:-1]]


def price(cell):
    match = DOLLARS.search(cell)
    if match:
        return Decimal(match.group(1).replace(",", "")), "dollars"
    match = CENTS.search(cell)
    if match:
        return Decimal(match.group(1)) / Decimal("100"), "cents"
    return None, None


def usd(value):
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def extract(data):
    entries = []
    tables = 0
    table_posts = set()
    for comment in data["bot_comment_excerpts"]:
        lines = comment["result_table_excerpt"].splitlines()
        for index, line in enumerate(lines):
            if not line.startswith("|") or "Model" not in line or "Trial" not in line:
                continue
            header = [part.replace("&nbsp;", " ") for part in cells(line)]
            trial_columns = [
                position for position, name in enumerate(header)
                if re.match(r"^(?:Cheat\s*)?Trial", name)
            ]
            if not trial_columns:
                continue
            hub_column = next(
                (position for position, name in enumerate(header) if "Hub" in name),
                None,
            )
            tables += 1
            table_posts.add(comment["id"])
            row_number = 0
            for row in lines[index + 2:]:
                if not row.startswith("|"):
                    break
                values = cells(row)
                if len(values) != len(header):
                    raise ValueError(
                        f"Unexpected row width in comment {comment['id']}: {row}"
                    )
                row_number += 1
                job_match = (
                    JOB.search(values[hub_column]) if hub_column is not None else None
                )
                job_id = job_match.group(1) if job_match else None
                for column in trial_columns:
                    amount, format_name = price(values[column])
                    entries.append({
                        "comment_id": comment["id"],
                        "source_url": comment["url"],
                        "comment_created_at": comment["created_at"],
                        "row": row_number,
                        "model_cell": values[0],
                        "trial_column": header[column],
                        "result_cell": values[column],
                        "job_id": job_id,
                        "job_and_position_key": (
                            f"{job_id}:{header[column]}" if job_id else None
                        ),
                        "reported_cost_usd": str(amount) if amount is not None else None,
                        "cost_format": format_name,
                    })
    priced = [entry for entry in entries if entry["reported_cost_usd"] is not None]
    missing = [entry for entry in entries if entry["reported_cost_usd"] is None]
    dollar_entries = [entry for entry in priced if entry["cost_format"] == "dollars"]
    cent_entries = [entry for entry in priced if entry["cost_format"] == "cents"]

    def total(rows):
        return sum((Decimal(entry["reported_cost_usd"]) for entry in rows), Decimal("0"))

    heading_counts = Counter(
        trial_id
        for comment in data["bot_comment_excerpts"]
        for trial_id in comment["trial_heading_ids"]
    )
    job_keys = Counter(
        entry["job_and_position_key"] for entry in entries
        if entry["job_and_position_key"]
    )
    pr = data["pull_request"]
    opened = datetime.fromisoformat(pr["created_at"].replace("Z", "+00:00"))
    merged = datetime.fromisoformat(pr["merged_at"].replace("Z", "+00:00"))
    result_dates = [
        comment["created_at"] for comment in data["bot_comment_excerpts"]
        if comment["id"] in table_posts
    ]
    analysis_lines = [
        line for comment in data["bot_comment_excerpts"]
        for line in comment["analysis_summary_lines"]
    ]
    return {
        "collected_at_utc": data["collected_at_utc"],
        "population": (
            "Trial-result table cells in public github-actions[bot] issue comments; "
            "includes ordinary, hinted, and adversarial runs across task revisions. "
            "Not independently authenticated distinct executions. Aggregate Average "
            "columns, model-written analysis costs, CI costs, human time, and missing "
            "cost values are excluded from the cost total."
        ),
        "cutoff": (
            "Current retrievable comment bodies collected on the stated date. "
            "All included result posts were created before the merge, but later "
            "comment edits are possible; this is not an immutable merge-time archive."
        ),
        "pr_opened_utc": pr["created_at"],
        "pr_merged_utc": pr["merged_at"],
        "elapsed_days": str(Decimal(str((merged - opened).total_seconds())) / Decimal("86400")),
        "commits_reported_by_pr_metadata": pr["commits"],
        "discussion_comments_captured": len(data["comment_index"]),
        "discussion_comments_counter_in_pr_metadata": pr["comments"],
        "formal_reviews_captured": len(data["review_index"]),
        "combined_activity_records": (
            pr["commits"] + len(data["comment_index"]) + len(data["review_index"])
        ),
        "result_table_count": tables,
        "result_post_count": len(table_posts),
        "earliest_result_post_created_at": min(result_dates),
        "latest_result_post_created_at": max(result_dates),
        "job_analysis_summary_blocks": len(analysis_lines),
        "job_analysis_posts": sum(
            bool(comment["analysis_summary_lines"])
            for comment in data["bot_comment_excerpts"]
        ),
        "analysis_summary_caveat": (
            "Counts Job Analysis summary blocks, including blocks that report failed "
            "or partial analyses; not a count of successful individual trial analyses."
        ),
        "trial_result_entries": len(entries),
        "entries_with_numeric_cost": len(priced),
        "entries_with_explicit_zero_cost": sum(
            Decimal(entry["reported_cost_usd"]) == 0 for entry in priced
        ),
        "entries_with_missing_cost": len(missing),
        "total_reported_cost_usd": usd(total(priced)),
        "dollar_formatted_entries": len(dollar_entries),
        "dollar_formatted_total_usd": usd(total(dollar_entries)),
        "cent_formatted_entries": len(cent_entries),
        "cent_formatted_total_usd": usd(total(cent_entries)),
        "identity_checks": {
            "explicit_trial_id_heading_occurrences": sum(heading_counts.values()),
            "distinct_explicit_trial_ids": len(heading_counts),
            "duplicate_explicit_trial_ids": {
                key: value for key, value in heading_counts.items() if value > 1
            },
            "entries_with_job_and_position_key": sum(job_keys.values()),
            "entries_without_job_and_position_key": sum(
                not entry["job_and_position_key"] for entry in entries
            ),
            "distinct_job_ids": len({
                entry["job_id"] for entry in entries if entry["job_id"]
            }),
            "duplicate_job_and_position_keys": {
                key: value for key, value in job_keys.items() if value > 1
            },
            "interpretation": (
                "No duplicate explicit trial headings or job-and-position keys were "
                "found. Stable individual trial IDs are not available for every "
                "table cell. Use 'reported trial entries' rather than asserting "
                "that all cells represent independently verified distinct trials."
            ),
        },
        "cent_formatted_evidence": cent_entries,
        "trial_result_entries_detail": entries,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    data = json.loads(args.snapshot.read_text(encoding="utf-8"))
    result = extract(data)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

