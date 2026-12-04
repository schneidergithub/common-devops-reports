"""Mutation checks for the existing browser QA visual contract.

CI supplies NEWSLETTER_BROWSER. Local runs without an explicitly selected
browser skip these integration tests; qa_site.py remains the release check.
"""
import json
import os
import unittest

from playwright.sync_api import sync_playwright

from qa_site import ROOT, VISUAL_CONTRACT, load_page, local_server, set_review_media


@unittest.skipUnless(os.environ.get("NEWSLETTER_BROWSER"), "Set NEWSLETTER_BROWSER for visual mutation checks")
class VisualGuardrailMutationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = local_server(ROOT)
        cls.origin = cls.server.__enter__()
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(headless=True, executable_path=os.environ["NEWSLETTER_BROWSER"])
        cls.data = json.loads((ROOT / "content/issues/2026-11.json").read_text())

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.__exit__(None, None, None)

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1280, "height": 900})
        self.context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(self.origin + "/") else route.abort())
        self.page = self.context.new_page()
        load_page(self.page, self.origin + "/reports/2026-11/index.html")

    def tearDown(self):
        self.context.close()

    def contract(self, media="screen"):
        set_review_media(self.page, media)
        return self.page.evaluate(VISUAL_CONTRACT, {"data": self.data, "media": media})

    def test_hidden_and_replaced_art_are_rejected(self):
        baseline = self.contract()
        self.assertTrue(baseline["passed"], baseline["errors"])
        self.page.locator(".cover-art").evaluate("el=>el.style.display='none'")
        self.assertIn("Approved image hidden, missing or too small: .cover-art img", self.contract()["errors"])
        self.page.locator(".cover-art").evaluate("el=>el.style.removeProperty('display')")
        self.page.locator("#story-2 .ending-panel img").evaluate("el=>el.src='assets/fake-update-cover.jpg'")
        self.assertIn("Approved image replaced: #story-2 .ending-panel img", self.contract()["errors"])
        self.page.locator("#terminal-bench-science .ending-panel").evaluate("el=>el.style.opacity='0'")
        self.assertIn("Approved image hidden, missing or too small: #terminal-bench-science .ending-panel img", self.contract()["errors"])

    def test_removed_accents_and_tints_are_rejected_on_screen_and_print(self):
        for media in ("screen", "print"):
            with self.subTest(media=media):
                baseline = self.contract(media)
                self.assertTrue(baseline["passed"], baseline["errors"])
                rule = self.page.add_style_tag(content=".category-security { --story-accent: #191d24 !important; --story-tint: #fff !important; }")
                errors = self.contract(media)["errors"]
                self.assertIn("security story boundary color lost", errors)
                self.assertIn("security workflow tint lost", errors)
                rule.evaluate("el=>el.remove()")

    def test_closure_marker_shape_and_alignment(self):
        selector = '.timeline-figure--incident [data-event-type="closure"]::before'
        for width, layout in [(390, "Stacked"), (1920, "Horizontal")]:
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 800})
                self.assertTrue(self.contract()["passed"])
                rule = self.page.add_style_tag(content=selector + """ {
                    background: transparent; border: solid #21633f; border-width: 0 0 2px 2px;
                    border-radius: 0; transform: rotate(-45deg);
                }""")
                self.assertIn("Incident closure must have a solid green circle", self.contract()["errors"])
                rule.evaluate("el => el.remove()")
                rule = self.page.add_style_tag(content=selector + " { top: 2rem; }")
                self.assertIn(f"{layout} incident rail must end at the center of the closure circle",
                              self.contract()["errors"])
                rule.evaluate("el => el.remove()")

    def test_model_access_and_source_loss_are_rejected(self):
        baseline = self.contract()
        self.assertTrue(baseline["passed"], baseline["errors"])
        self.page.locator('[data-release-id="gpt-6-cyber"] .release-access p').evaluate("el=>el.textContent='Available to everyone'")
        self.page.locator('[data-release-id="gpt-6-2-sol"] .release-identity a').evaluate("el=>el.remove()")
        errors = self.contract()["errors"]
        self.assertIn("Release gpt-6-cyber field differs: .release-access p", errors)
        self.assertIn("Release source differs: gpt-6-2-sol", errors)


if __name__ == "__main__":
    unittest.main()
