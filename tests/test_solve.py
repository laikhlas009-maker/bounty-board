import unittest
from solve import solve_problem

class TestSolve(unittest.TestCase):
    def test_solve_basic(self):
        res = solve_problem("ferry")
        self.assertIsNotNone(res)

if __name__ == '__main__':
    unittest.main()
