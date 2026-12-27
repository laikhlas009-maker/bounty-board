import os
import tempfile
import unittest

from src.playground_gallery.gallery import GalleryManager

class TestGalleryManager(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.storage_path = os.path.join(self.temp_dir, "test_gallery.json")
        self.manager = GalleryManager(self.storage_path)

    def tearDown(self):
        if os.path.exists(self.storage_path):
            os.remove(self.storage_path)
        os.rmdir(self.temp_dir)

    def test_add_and_get_item(self):
        item_id = self.manager.add_item("Test Title", "print('hello')", "hello")
        item = self.manager.get_item(item_id)
        self.assertIsNotNone(item)
        self.assertEqual(item.title, "Test Title")
        self.assertEqual(item.code, "print('hello')")
        self.assertEqual(item.output, "hello")

    def test_list_items(self):
        self.manager.add_item("Item 1", "code1", "output1")
        self.manager.add_item("Item 2", "code2", "output2")
        items = self.manager.list_items()
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0].title, "Item 2")  # Most recent first

    def test_delete_item(self):
        item_id = self.manager.add_item("Test", "code", "output")
        self.assertTrue(self.manager.delete_item(item_id))
        self.assertIsNone(self.manager.get_item(item_id))

    def test_delete_nonexistent_item(self):
        self.assertFalse(self.manager.delete_item("nonexistent"))

    def test_persistence(self):
        self.manager.add_item("Persisted", "code", "output")
        new_manager = GalleryManager(self.storage_path)
        items = new_manager.list_items()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "Persisted")

    def test_empty_gallery(self):
        items = self.manager.list_items()
        self.assertEqual(len(items), 0)