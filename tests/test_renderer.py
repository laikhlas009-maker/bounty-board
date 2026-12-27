import unittest

from src.playground_gallery.gallery import GalleryItem
from src.playground_gallery.renderer import GalleryRenderer

class TestGalleryRenderer(unittest.TestCase):
    def setUp(self):
        self.items = [
            GalleryItem(id="1", title="Test 1", code="code1", output="output1"),
            GalleryItem(id="2", title="Test 2", code="code2", output="output2")
        ]

    def test_render_html(self):
        html = GalleryRenderer.render_html(self.items)
        self.assertIn("<div class='gallery'>", html)
        self.assertIn("Test 1", html)
        self.assertIn("Test 2", html)

    def test_render_html_empty(self):
        html = GalleryRenderer.render_html([])
        self.assertIn("No items in gallery.", html)

    def test_render_markdown(self):
        md = GalleryRenderer.render_markdown(self.items)
        self.assertIn("# Playground Gallery", md)
        self.assertIn("## Test 1", md)
        self.assertIn("## Test 2", md)

    def test_render_markdown_empty(self):
        md = GalleryRenderer.render_markdown([])
        self.assertIn("No items in gallery.", md)