class CricketCalculator:
    def __init__(self):
        self.score = 0
        self.wickets = 0
        self.balls = 0
        self.striker = "Batter 1"
        self.non_striker = "Batter 2"
        self.batter_scores = {self.striker: 0, self.non_striker: 0}
        self.batter_balls = {self.striker: 0, self.non_striker: 0}

    def add_runs(self, runs: int, is_legal: bool = True):
        if is_legal:
            self.balls += 1
            self.batter_balls[self.striker] += 1
        
        self.score += runs
        self.batter_scores[self.striker] += runs

        # Rotate strike on odd runs
        if runs % 2 != 0:
            self.rotate_strike()

        # Rotate strike at the end of an over (6 legal balls)
        if is_legal and self.balls > 0 and self.balls % 6 == 0:
            self.rotate_strike()

    def rotate_strike(self):
        self.striker, self.non_striker = self.non_striker, self.striker

    def get_status(self):
        overs = self.balls // 6
        balls_in_over = self.balls % 6
        return {
            "score": self.score,
            "wickets": self.wickets,
            "overs": f"{overs}.{balls_in_over}",
            "striker": self.striker,
            "non_striker": self.non_striker,
        }
