import unittest
from cricket_score import CricketCalculator

class TestCricketCalculator(unittest.TestCase):
    def test_initial_state(self):
        calc = CricketCalculator()
        status = calc.get_status()
        self.assertEqual(status["score"], 0)
        self.assertEqual(status["wickets"], 0)
        self.assertEqual(status["overs"], "0.0")
        self.assertEqual(status["striker"], "Batter 1")
        self.assertEqual(status["non_striker"], "Batter 2")

    def test_run_scoring_and_rotation(self):
        calc = CricketCalculator()
        calc.add_runs(1) # Odd run rotates strike
        self.assertEqual(calc.get_status()["striker"], "Batter 2")
        self.assertEqual(calc.get_status()["score"], 1)
        self.assertEqual(calc.get_status()["overs"], "0.1")

    def test_over_completion_rotation(self):
        calc = CricketCalculator()
        for _ in range(6):
            calc.add_runs(0)
        # After 6 legal balls, over completes and strike rotates
        self.assertEqual(calc.get_status()["overs"], "1.0")

if __name__ == "__main__":
    unittest.main()
