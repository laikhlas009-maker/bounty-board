import unittest
from solve import solve_bounty

class TestSolve(unittest.TestCase):
    def test_solve_bounty_basic(self):
        result = solve_bounty()
        self.assertTrue(result)

if __name__ == '__main__':
    unittest.main()
