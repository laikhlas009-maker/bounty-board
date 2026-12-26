import unittest
from api.eligibility import check_eligibility

class TestEligibilityAPI(unittest.TestCase):
    def test_basic_eligibility(self):
        result = check_eligibility({"lanes": 2, "active": True})
        self.assertTrue(result)

    def test_ineligible(self):
        result = check_eligibility({"lanes": 1, "active": False})
        self.assertFalse(result)

if __name__ == '__main__':
    unittest.main()
