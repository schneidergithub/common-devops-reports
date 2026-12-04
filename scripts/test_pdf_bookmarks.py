"""The export may repair bookmark text without shifting the destination or page."""
import io
import unittest

from pypdf import PdfReader, PdfWriter
from pypdf.generic import Fit

from export_issue import correct_bookmark_spacing


class BookmarkSpacingTest(unittest.TestCase):
    def test_repairs_unique_source_headings_only(self):
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=300)
        parent = writer.add_outline_item(title="Firstheading", page_number=0, fit=Fit.xyz(13, 199, 0))
        writer.add_outline_item(title="Unrelated", page_number=0, parent=parent, fit=Fit.xyz(22, 157, 0))
        writer.add_outline_item(title="ABC", page_number=0, parent=parent)
        raw = io.BytesIO()
        writer.write(raw)
        headings = ["First heading", "Unrelated", "A BC", "AB C"]
        result, changed = correct_bookmark_spacing(raw.getvalue(), headings)
        self.assertEqual(changed, ["First heading"])
        reader = PdfReader(io.BytesIO(result))
        title, children = reader.outline
        self.assertEqual((title.title, title.left, title.top), ("First heading", 13, 199))
        self.assertEqual([(c.title, reader.get_destination_page_number(c)) for c in children],
                         [("Unrelated", 0), ("ABC", 0)])
        self.assertEqual((children[0].left, children[0].top), (22, 157))
        self.assertEqual(correct_bookmark_spacing(result, headings), (result, []))
