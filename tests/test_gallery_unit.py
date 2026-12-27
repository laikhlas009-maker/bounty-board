import unittest
from src.playground_gallery.gallery import Gallery

class TestGalleryUnit(unittest.TestCase):
    def test_gallery_initialization(self):
        g = Gallery()
        self.assertIsNotNone(g)

    def test_gallery_add_snippet(self):
        g = Gallery()
        g.add_snippet("test", "print('hello')")
        self.assertEqual(len(g.snippets), 1)

if __name__ == '__main__':
    unittest.main()
