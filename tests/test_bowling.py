import unittest
from bowling import BowlingGame

class TestBowlingGame(unittest.TestCase):
    def setUp(self):
        self.game = BowlingGame()

    def roll_many(self, pins, rolls):
        for pin in rolls:
            self.game.roll(pin)

    def test_gutter_game(self):
        self.roll_many(20, [0] * 20)
        self.assertEqual(self.game.score(), 0)

    def test_all_ones(self):
        self.roll_many(20, [1] * 20)
        self.assertEqual(self.game.score(), 20)

    def test_one_spare(self):
        self.game.roll(5)
        self.game.roll(5) # spare
        self.game.roll(3)
        self.roll_many(17, [0] * 17)
        self.assertEqual(self.game.score(), 16)

    def test_one_strike(self):
        self.game.roll(10) # strike
        self.game.roll(3)
        self.game.roll(6)
        self.roll_many(16, [0] * 16)
        self.assertEqual(self.game.score(), 28)

    def test_perfect_game(self):
        self.roll_many(12, [10] * 12)
        self.assertEqual(self.game.score(), 300)

if __name__ == '__main__':
    unittest.main()
