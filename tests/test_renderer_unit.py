import unittest
from src.playground_gallery.renderer import Renderer

class TestRendererUnit(unittest.TestCase):
    def test_renderer_output(self):
        r = Renderer()
        rendered = r.render("# Title")
        self.assertIn("Title", rendered)

if __name__ == '__main__':
    unittest.main()
