from dataclasses import dataclass
from typing import List

@dataclass
class Sprinkler:
    x: float
    r: float

    def __post_init__(self):
        if self.x < 0:
            raise ValueError("Sprinkler position x must be non-negative")
        if self.r < 0:
            raise ValueError("Sprinkler radius r must be non-negative")

    @property
    def left(self) -> float:
        return self.x - self.r

    @property
    def right(self) -> float:
        return self.x + self.r

@dataclass
class CoverageResult:
    count: int
    positions: List[float]
