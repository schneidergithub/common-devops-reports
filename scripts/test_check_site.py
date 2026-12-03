"""Behavioral regression cases for the release validator."""
from pathlib import Path
import tempfile
import unittest

from check_site import check


HTML = """<!doctype html><html lang="en"><head>
<title>Example | Common DevOps</title>
<meta name="description" content="A validator fixture.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="canonical" href="https://www.aaronschneider.org/common-devops-reports/">
</head><body><h1 id="top">Example</h1>{body}</body></html>"""


class PublicationChecks(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.page = self.root / "index.html"

    def tearDown(self):
        self.directory.cleanup()

    def validate(self, body="", template=HTML):
        self.page.write_text(template.format(body=body), encoding="utf-8")
        return check(self.root, [self.page], check_build=False)

    def test_project_absolute_url_and_query_resolve_to_local_anchor(self):
        result = self.validate('<a href="/common-devops-reports/index.html?v=2#top">Top</a>')
        self.assertTrue(result["passed"], result["errors"])

    def test_missing_asset_and_missing_fragment_are_release_errors(self):
        result = self.validate('<img src="absent.jpg" alt="Example"><a href="#absent">Missing</a>')
        self.assertFalse(result["passed"])
        self.assertTrue(any("missing target absent.jpg" in e for e in result["errors"]))
        self.assertTrue(any("missing fragment #absent" in e for e in result["errors"]))

    def test_external_site_sections_are_triage_items(self):
        result = self.validate('<a href="/articles/#monthly-reviews">Main site archive</a>')
        self.assertTrue(result["passed"])
        self.assertIn("/articles/#monthly-reviews", result["external_urls_for_separate_triage"])

    def test_duplicate_ids_heading_jump_and_missing_alt_are_errors(self):
        (self.root / "image.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>')
        result = self.validate('<h3 id="top">Wrong hierarchy</h3><img src="image.svg">')
        self.assertFalse(result["passed"])
        for phrase in ["duplicate IDs", "heading level jumps", "lack an alt attribute"]:
            self.assertTrue(any(phrase in e for e in result["errors"]), phrase)

    def test_missing_description_is_an_error(self):
        result = self.validate(template=HTML.replace('<meta name="description" content="A validator fixture.">', ""))
        self.assertFalse(result["passed"])
        self.assertTrue(any("missing description" in e for e in result["errors"]))

    def test_relative_escape_is_an_error(self):
        result = self.validate('<a href="../../outside.html">Outside</a>')
        self.assertFalse(result["passed"])
        self.assertTrue(any("escapes the publication root" in e for e in result["errors"]))

    def test_noindex_preview_can_name_a_future_publication(self):
        planned = "https://www.aaronschneider.org/common-devops-reports/reports/2026-12/"
        template = HTML.replace('href="https://www.aaronschneider.org/common-devops-reports/"',
                                f'href="{planned}"').replace(
            "</head>", '<meta name="robots" content="noindex, nofollow"></head>')
        for folder in ("tmp", "_build"):
            with self.subTest(folder=folder):
                self.page = self.root / folder / "rehearsal/index.html"
                self.page.parent.mkdir(parents=True)
                result = self.validate(template=template)
                self.assertTrue(result["passed"], result["errors"])

    def test_preview_metadata_exception_does_not_hide_broken_navigation_or_assets(self):
        planned = "https://www.aaronschneider.org/common-devops-reports/reports/2026-12/"
        self.page = self.root / "tmp/rehearsal/index.html"
        self.page.parent.mkdir(parents=True)
        template = HTML.replace('href="https://www.aaronschneider.org/common-devops-reports/"',
                                f'href="{planned}"').replace(
            "</head>", '<meta name="robots" content="noindex, nofollow"></head>')
        result = self.validate(f'<a href="{planned}">Read this issue</a><img src="absent.jpg" alt="Example">',
                               template=template)
        self.assertFalse(result["passed"])
        self.assertTrue(any(f"missing target {planned}" in e for e in result["errors"]))
        self.assertTrue(any("missing target absent.jpg" in e for e in result["errors"]))

    def test_future_canonical_requires_both_noindex_and_preview_directory(self):
        planned = "https://www.aaronschneider.org/common-devops-reports/reports/2026-12/"
        base = HTML.replace('href="https://www.aaronschneider.org/common-devops-reports/"',
                            f'href="{planned}"')
        for folder, robots in (("tmp", ""), ("docs", '<meta name="robots" content="noindex">')):
            with self.subTest(folder=folder, robots=robots):
                self.page = self.root / folder / "index.html"
                self.page.parent.mkdir(parents=True, exist_ok=True)
                result = self.validate(template=base.replace("</head>", robots + "</head>"))
                self.assertFalse(result["passed"])
                self.assertTrue(any(f"missing target {planned}" in e for e in result["errors"]))

    def test_published_canonical_is_checked_even_with_noindex(self):
        planned = "https://www.aaronschneider.org/common-devops-reports/reports/2026-12/"
        self.page = self.root / "reports/2026-11/index.html"
        self.page.parent.mkdir(parents=True)
        template = HTML.replace('href="https://www.aaronschneider.org/common-devops-reports/"',
                                f'href="{planned}"').replace(
            "</head>", '<meta name="robots" content="noindex, nofollow"></head>')
        result = self.validate(template=template)
        self.assertFalse(result["passed"])
        self.assertTrue(any(f"missing target {planned}" in e for e in result["errors"]))
        self.assertTrue(any("canonical URL does not match its permanent issue path" in e for e in result["errors"]))


if __name__ == "__main__":
    unittest.main()
