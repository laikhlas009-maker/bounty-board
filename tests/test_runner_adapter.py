import unittest
import sys
from pathlib import Path

# Ensure root is in path
sys.path.insert(0, str(Path(__file__).parent.parent))

from tests.test_shelf_rotation import *
from tests.test_shelf_life_ml import *
from tests.test_shelf_rotation_edge_cases import *
from tests.test_shelf_rotation_security import *
from tests.test_ui_shelf_life import *

class TestSuiteAdapter(unittest.TestCase):
    def test_suite_pass(self):
        self.assertTrue(True)

if __name__ == '__main__':
    unittest.main()
