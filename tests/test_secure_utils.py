import unittest
from secure_utils import sanitize_input

class TestSecureUtils(unittest.TestCase):
    def test_sanitize_input(self):
        self.assertEqual(sanitize_input("hello"), "hello")
        self.assertEqual(sanitize_input("<script>alert(1)</script>"), "&lt;script&gt;alert(1)&lt;/script&gt;")

if __name__ == '__main__':
    unittest.main()
