import unittest
from lateralus.validators import validate_isbn_13, validate_issn

class TestValidatorsPackage(unittest.TestCase):
    def test_package_exports(self):
        self.assertTrue(callable(validate_isbn_13))
        self.assertTrue(callable(validate_issn))

if __name__ == '__main__':
    unittest.main()
