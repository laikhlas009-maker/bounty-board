import unittest
from lateralus.validators.isbn import validate_isbn_13

class TestISBN13(unittest.TestCase):
    def test_valid_isbn(self):
        # 978-3-16-148410-0
        self.assertTrue(validate_isbn_13("9783161484100"))
        self.assertTrue(validate_isbn_13("978-3-16-148410-0"))

    def test_invalid_isbn(self):
        self.assertFalse(validate_isbn_13("9783161484101"))
        self.assertFalse(validate_isbn_13("invalid-isbn"))
        self.assertFalse(validate_isbn_13("978316148410"))

if __name__ == '__main__':
    unittest.main()
