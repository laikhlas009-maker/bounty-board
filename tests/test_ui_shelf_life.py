import unittest
from pathlib import Path

class TestUIShelfLifeComponent(unittest.TestCase):
    def test_frontend_hook_exists(self):
        js_file = Path("static/js/bounty-shelf-life.js")
        self.assertTrue(js_file.exists(), "Frontend UI hook script must exist")
        content = js_file.read_text()
        self.assertIn("BountyShelfLifeWidget", content)
        self.assertIn("shelfLifeDays", content)

if __name__ == "__main":
    unittest.main()
