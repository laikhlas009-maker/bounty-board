import unittest
from unittest.mock import patch, MagicMock
import claim

class TestClaimSecurity(unittest.TestCase):
    def test_validate_repo_name(self):
        self.assertTrue(claim.validate_repo_name("Bx1-dev/bounty-board"))
        self.assertFalse(claim.validate_repo_name("malicious; rm -rf /"))
        self.assertFalse(claim.validate_repo_name("../etc/passwd"))

    def test_assign_input_validation(self):
        with self.assertRaises(ValueError):
            claim.assign("123; DROP TABLE users;", "valid_user")
        with self.assertRaises(ValueError):
            claim.assign(123, "invalid user name!")

    def test_comment_input_validation(self):
        with self.assertRaises(ValueError):
            claim.comment("abc/123", "hello")

if __name__ == "__main__":
    unittest.main()
