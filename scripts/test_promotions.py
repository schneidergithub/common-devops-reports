"""Protect source-derived sharing identities and responsive export provenance."""
import copy
import json
import unittest
from build_issue import ROOT, validate, render_issue
from export_issue import share_html, source_files

class PromotionTests(unittest.TestCase):
    def setUp(self):
        self.path = ROOT / 'content/issues/2026-11.json'
        self.data = json.loads(self.path.read_text())

    def test_story_promotion_preserves_art_and_anchor(self):
        story = self.data['stories'][1]
        rendered = share_html(self.data, {'title':story['title'], 'subtitle':'Outage', 'art':story['figure'], 'anchor':'#'+story['id']})
        self.assertIn('art--landscape', rendered)
        self.assertIn(self.data['canonical']+'#story-2', rendered)
        self.assertIn(story['title'], rendered)

    def test_model_card_uses_each_record_event_month(self):
        record = {**self.data["model_releases"]["records"][0], "event_date":"2026-12-05"}
        rendered = share_html(self.data, {"models":[record], "anchor":"#model-releases"})
        self.assertIn("Dec 5", rendered)

    def test_invalid_or_ambiguous_target_is_rejected(self):
        for change in ({'story_id':'missing'}, {'id':'issue'}, {'module':'model_releases'}):
            data = copy.deepcopy(self.data)
            data['promotions'][0].update(change)
            with self.assertRaises(ValueError): validate(data)

    def test_responsive_art_is_screen_only_and_provenance_complete(self):
        page = ROOT / 'reports/2026-11/index.html'
        rendered = render_issue(self.data, page)
        self.assertNotIn('class="story-art"', rendered)
        for story in self.data['stories']:
            story.pop('show_figure', None)
        rendered = render_issue(self.data, page)
        self.assertEqual(rendered.count('<source media="screen" type="image/webp"'), 2)
        sources = source_files(self.path, page, self.data)
        for story in self.data['stories']:
            for variant in story.get('figure',{}).get('web_sources',[]):
                self.assertIn('reports/2026-11/'+variant['src'], sources)

if __name__ == '__main__': unittest.main()
