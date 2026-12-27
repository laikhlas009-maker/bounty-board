from models.sprinkler import Sprinkler

def validate_length(length: float) -> None:
    if length < 0:
        raise ValueError("Garden bed length must be non-negative")

def validate_sprinklers(sprinklers: list[Sprinkler]) -> None:
    for s in sprinklers:
        if s.x < 0:
            raise ValueError("Sprinkler position x must be non-negative")
        if s.r < 0:
            raise ValueError("Sprinkler radius r must be non-negative")
