"""Unittest test suite for lateralus_lang round_robin tournament generator."""

import unittest
from lateralus_lang.round_robin import generate_round_robin


class TestRoundRobin(unittest.TestCase):
    def test_even_teams(self):
        teams = ["A", "B", "C", "D"]
        fixtures = generate_round_robin(teams, double_round=False)
        self.assertEqual(len(fixtures), 3)
        # Ensure all unique pairings are covered
        all_matchups = set()
        for rnd in fixtures:
            for home, away in rnd:
                all_matchups.add((home, away))
                all_matchups.add((away, home))
        self.assertEqual(len(all_matchups), 12)  # 4 * 3 directed pairs

    def test_odd_teams_bye(self):
        teams = ["A", "B", "C"]
        fixtures = generate_round_robin(teams, double_round=False)
        self.assertEqual(len(fixtures), 3)  # 3 rounds for 3 teams (+1 bye -> 4 teams)

    def test_double_round(self):
        teams = ["A", "B"]
        fixtures = generate_round_robin(teams, double_round=True)
        self.assertEqual(len(fixtures), 2)
        self.assertEqual(fixtures[0], [("A", "B")])
        self.assertEqual(fixtures[1], [("B", "A")])

    def test_empty_teams(self):
        self.assertEqual(generate_round_robin([]), [])


if __name__ == "__main__":
    unittest.main()
