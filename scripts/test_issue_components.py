#!/usr/bin/env python3
"""Focused regressions for sourced dates, workflow meaning, and reader controls."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from check_site import Document
from build_issue import render_issue, resolve_model_releases, validate, validate_timeline, workflow_parts


def issue():
    return {
        "schema_version": 1, "status": "published", "issue": "2026-11",
        "month": "November", "year": 2026, "title": "Component check",
        "deck": "Test fixture", "description": "Test fixture",
        "canonical": "https://example.org/reports/2026-11/", "intro": ["Test fixture."],
        "stories": [{"id": "sample", "heading_id": "sample-title", "title": "Sample",
                     "category": "Engineering", "paragraphs": ["Sample content."]}],
    }


def releases():
    return {
        "title": "November models", "coverage_start": "2026-11-01", "coverage_end": "2026-11-30",
        "records": [{"id": "example-model", "event_date": "2026-11-09", "event_type": "release",
                     "provider": "Example", "model": "Example model", "change": "A sample change.",
                     "status": "Available", "access": "API", "source_url": "https://example.org/release"}],
    }


def event(identifier, at):
    return {"id": identifier, "at": at, "label": identifier, "source_url": "https://example.org/report"}


class ComponentContracts(unittest.TestCase):
    def test_each_stylesheet_changes_its_own_cache_key(self):
        with TemporaryDirectory() as directory, patch("build_issue.ROOT", Path(directory)):
            assets = Path(directory) / "assets"
            assets.mkdir()
            screen, paper = assets / "newsletter.css", assets / "newsletter-print.css"
            for sheet in (screen, paper):
                sheet.write_text("body { color: black; }")

            def urls():
                document = Document(render_issue(issue()))
                return [url for url, tag in document.references
                        if tag == "link" and url.startswith("../../assets/newsletter")]

            first = urls()
            self.assertEqual(len(first), 2)
            screen.write_text("body { color: navy; }")
            second = urls()
            self.assertNotEqual(first[0], second[0])
            self.assertEqual(first[1], second[1])
            paper.write_text("body { color: grey; }")
            third = urls()
            self.assertEqual(second[0], third[0])
            self.assertNotEqual(second[1], third[1])
            self.assertEqual(third, urls())

    def test_provider_attribution_and_unknown_access(self):
        data = issue()
        data["model_releases"] = releases()
        row = data["model_releases"]["records"][0]
        row.update(source_is_provider=True, source_label="Example announcement", status="Mixed access")
        html = render_issue(data)
        self.assertNotIn("<p>Example</p>", html)
        self.assertIn('data-access-state="neutral"', html)
        for confirmed, label in [(False, "Example announcement"), (True, "Source"), (True, "Third-party report")]:
            row.update(source_is_provider=confirmed, source_label=label)
            self.assertIn("<p>Example</p>", render_issue(data))

    def test_model_month_and_reference_rules(self):
        data = issue()
        data["model_releases"] = releases()
        validate(data)
        data["issue"] = "2026-12"
        with self.assertRaisesRegex(ValueError, "calendar month"):
            validate(data)
        data["model_releases"]["reference"] = True
        with self.assertRaisesRegex(ValueError, "only in drafts"):
            validate(data)
        data["status"] = "draft"
        validate(data)
        self.assertIn("Reference roundup · November 2026", render_issue(data))

    def test_model_dates_and_identifiers(self):
        for replacement, message in (("2026-12-01", "outside coverage"), ("2026-11-31", "Invalid")):
            data = issue()
            data["model_releases"] = releases()
            data["model_releases"]["records"][0]["event_date"] = replacement
            with self.subTest(date=replacement), self.assertRaisesRegex(ValueError, message):
                validate(data)
        data = issue()
        data["model_releases"] = releases()
        data["model_releases"]["records"] *= 2
        with self.assertRaisesRegex(ValueError, "Duplicate model"):
            validate(data)

    def test_reference_reads_one_published_dataset(self):
        data = issue()
        data.update(status="draft", issue="2026-12")
        data["model_releases"] = {"source_issue": "2026-11", "reference": True, "presentation": "timeline"}
        resolved = resolve_model_releases(data)
        self.assertEqual(resolved["coverage_start"], "2026-11-01")
        self.assertEqual(resolved["presentation"], "timeline")
        self.assertTrue(resolved["records"])
        for change in ({"source_issue": "../2026-11"}, {"records": []}):
            invalid = deepcopy(data)
            invalid["model_releases"].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                resolve_model_releases(invalid)

    def test_timed_order_survives_intervening_day_precision(self):
        timeline = {"title": "Chronology", "timezone": "UTC", "events": [
            event("first", "2026-11-12T16:00:00Z"), event("day", "2026-11-12"),
            event("last", "2026-11-12T10:00:00Z"),
        ]}
        with self.assertRaisesRegex(ValueError, "timed events must be chronological"):
            validate_timeline(timeline)

    def test_time_precision_and_duration_guards(self):
        timeline = {"title": "Precision", "timezone": "UTC", "events": [event("day", "2026-11-12"), event("timed", "2026-11-13T12:00:00Z")]}
        validate_timeline(timeline)
        timeline["interval"] = {"start": "day", "end": "timed", "label": "Duration"}
        with self.assertRaisesRegex(ValueError, "two timed"):
            validate_timeline(timeline)
        timeline["events"][0]["at"] = "2026-11-12T16:00:00"
        with self.assertRaisesRegex(ValueError, "UTC offset"):
            validate_timeline(timeline)

    def test_elapsed_duration_uses_utc_across_dst(self):
        data = issue()
        data["stories"][0]["timeline"] = {
            "title": "Clock change", "timezone": "America/New_York",
            "events": [event("start", "2026-11-01T00:30:00-04:00"), event("end", "2026-11-01T02:30:00-05:00")],
            "interval": {"start": "start", "end": "end", "label": "Elapsed duration"},
        }
        self.assertIn("<strong>3 hr</strong>", render_issue(data))

    def test_workflow_connections_preserve_pattern_meaning(self):
        feedback = {"variant": "feedback", "title": "Loop", "steps": [{"id": name, "label": name} for name in ("load", "fail", "route")],
                    "connections": [{"from": "load", "to": "fail"}, {"from": "fail", "to": "route"}, {"from": "route", "to": "load", "label": "Adds load"}]}
        workflow_parts(feedback)
        broken = deepcopy(feedback)
        broken["connections"][-1]["to"] = "unknown"
        with self.assertRaisesRegex(ValueError, "endpoint"):
            workflow_parts(broken)
        broken = deepcopy(feedback)
        del broken["connections"][-1]["label"]
        with self.assertRaisesRegex(ValueError, "nonempty label"):
            workflow_parts(broken)
        decision = {"variant": "decision", "title": "Validation", "steps": [{"id": name, "label": name} for name in ("input", "decision", "pass", "fail", "output")],
                    "connections": [{"from": "input", "to": "decision"}, {"from": "decision", "to": "pass", "label": "Valid"}, {"from": "decision", "to": "fail", "label": "Invalid"}, {"from": "pass", "to": "output"}]}
        workflow_parts(decision)
        del decision["connections"][1]["label"]
        with self.assertRaisesRegex(ValueError, "nonempty label"):
            workflow_parts(decision)

    def test_sequence_steps_expose_order_and_preserve_meaningful_edge_labels(self):
        data = issue()
        data["stories"][0]["diagram"] = {"title": "Legacy process", "steps": [{"label": "Read"}, {"label": "Publish"}]}
        result = render_issue(data)
        self.assertIn('class="process-figure workflow workflow--sequence"', result)
        self.assertIn('<ol class="process-steps workflow-steps"', result)
        self.assertLess(result.index("<strong>Read</strong>"), result.index("<strong>Publish</strong>"))
        self.assertNotIn('class="workflow-relationships', result)
        data["stories"][0]["diagram"]["connections"] = [
            {"from": "step-1", "to": "step-2", "label": "On approval"}
        ]
        self.assertIn("Read → Publish (On approval).", render_issue(data))

    def test_comparison_headers_rows_and_final_links(self):
        data = issue()
        story = data["stories"][0]
        story["comparison"] = {
            "title": "Record decisions", "columns": ["Record", "Decision"],
            "rows": [["<R01>", "Include"], ["R05", "Return for correction"]],
            "basis": "Two of the same six records.", "caption": "First review.",
            "source_url": "https://example.org/comparison", "source_label": "Review record",
        }
        result = render_issue(data)
        self.assertIn('<div class="comparison-scroll" role="region" tabindex="0" aria-labelledby="sample-comparison-title">', result)
        self.assertIn('<table class="comparison-table" aria-labelledby="sample-comparison-title">', result)
        self.assertIn('<th scope="col">Record</th>', result)
        self.assertIn('<th scope="row">&lt;R01&gt;</th><td>Include</td>', result)
        self.assertIn('href="https://example.org/comparison"', result)
        story["links"] = [{"label": "Primary source", "url": "https://example.org/source"}, {"label": "Supporting record", "url": "https://example.org/record"}]
        result = render_issue(data)
        self.assertNotIn("https://example.org/comparison", result)
        self.assertIn("Two of the same six records.", result)
        self.assertIn("First review.", result)
        for replacement, message in (({"columns": ["Record", " "]}, "nonempty headers"), ({"rows": [["R01"]]}, "one string cell per column"), ({"rows": [["R01", 1]]}, "one string cell per column")):
            invalid = deepcopy(data)
            invalid["stories"][0]["comparison"].update(replacement)
            with self.subTest(replacement=replacement), self.assertRaisesRegex(ValueError, message):
                validate(invalid)

    def test_reader_controls_keep_two_final_links(self):
        data = issue()
        data.update(show_takeaways=False, show_reporting_notes=False, show_footer=False,
                    takeaways=["A takeaway"], reporting_notes=["A reporting note"],
                    research_method={"id": "method", "title": "Counting method", "paragraphs": ["Method detail"]})
        story = data["stories"][0]
        story.update(sources_html="Old source block", related_html="Old related block",
                     links=[{"label": "Primary source", "url": "https://example.org/source"}, {"label": "Supporting record", "url": "https://example.org/record"}],
                     metrics=[{"label": "Example", "value": "1", "source_url": "https://example.org/old"}],
                     diagram={"title": "Flow", "steps": [{"label": "Start"}, {"label": "Finish"}], "source_url": "https://example.org/old"})
        result = render_issue(data)
        for absent in ("Old source block", "Old related block", 'class="metric-source"', "https://example.org/old", 'class="issue-takeaways"', 'class="reporting-notes"', "<footer", "Counting method"):
            self.assertNotIn(absent, result)
        self.assertIn('class="story-links"', result)
        self.assertEqual(result.count('href="https://example.org/source"'), 1)
        self.assertEqual(result.count('href="https://example.org/record"'), 1)
        story["links"].pop()
        with self.assertRaisesRegex(ValueError, "exactly two"):
            validate(data)


if __name__ == "__main__":
    unittest.main()
