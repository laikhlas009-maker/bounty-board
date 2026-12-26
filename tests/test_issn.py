import unittest
from lateralus.validators.issn import validate_issn

class TestISSN(unittest.TestCase):
    def test_valid_issn(self):
        # 0378-5955
        self.assertTrue(validate_issn("03785955"))
        self.assertTrue(validate_issn("0378-5955"))

    def test_invalid_issn(self):
        self.assertFalse(validate_issn("0378-5956"))
        self.assertFalse(validate_issn("invalid-issn"))

if __name__ == '__main__':
    unittest.main()
