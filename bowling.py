class BowlingGame:
    def __init__(self):
        self.rolls = []

    def roll(self, pins: int):
        if not 0 <= pins <= 10:
            raise ValueError("Pins must be between 0 and 10")
        self.rolls.append(pins)

    def score(self) -> int:
        score = 0
        roll_index = 0
        for frame in range(10):
            if self._is_strike(roll_index):
                score += 10 + self._strike_bonus(roll_index)
                roll_index += 1
            elif self._is_spare(roll_index):
                score += 10 + self._spare_bonus(roll_index)
                roll_index += 2
            else:
                score += self._sum_of_balls_in_frame(roll_index)
                roll_index += 2
        return score

    def _is_strike(self, roll_index: int) -> bool:
        return roll_index < len(self.rolls) and self.rolls[roll_index] == 10

    def _is_spare(self, roll_index: int) -> bool:
        return (roll_index + 1 < len(self.rolls) and 
                self.rolls[roll_index] + self.rolls[roll_index + 1] == 10)

    def _strike_bonus(self, roll_index: int) -> int:
        bonus = 0
        if roll_index + 1 < len(self.rolls):
            bonus += self.rolls[roll_index + 1]
        if roll_index + 2 < len(self.rolls):
            bonus += self.rolls[roll_index + 2]
        return bonus

    def _spare_bonus(self, roll_index: int) -> int:
        return self.rolls[roll_index + 2] if roll_index + 2 < len(self.rolls) else 0

    def _sum_of_balls_in_frame(self, roll_index: int) -> int:
        val = 0
        if roll_index < len(self.rolls):
            val += self.rolls[roll_index]
        if roll_index + 1 < len(self.rolls):
            val += self.rolls[roll_index + 1]
        return val
