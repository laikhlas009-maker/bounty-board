"""Lateralus-lang Python port: Round-robin tournament fixture generator."""

from typing import Any, List, Tuple


def generate_round_robin(teams: List[Any], double_round: bool = False) -> List[List[Tuple[Any, Any]]]:
    """Generates round-robin tournament fixtures using the circle method.

    Parameters:
    - teams: List of team identifiers (strings, numbers, objects).
    - double_round: If True, generates home-and-away fixtures (rounds * 2).

    Returns:
    - A list of rounds, where each round is a list of (home, away) tuples.
    """
    if not teams:
        return []

    # Work on a copy and pad with None for a bye if odd number of teams
    participants = list(teams)
    if len(participants) % 2 != 0:
        participants.append(None)  # None represents a bye

    num_teams = len(participants)
    num_rounds = num_teams - 1
    half_size = num_teams // 2

    rounds: List[List[Tuple[Any, Any]]] = []

    for round_idx in range(num_rounds):
        current_round_matches: List[Tuple[Any, Any]] = []
        for i in range(half_size):
            home = participants[i]
            away = participants[num_teams - 1 - i]

            # Alternate home/away for fairness or skip byes
            if home is not None and away is not None:
                if round_idx % 2 == 0:
                    current_round_matches.append((home, away))
                else:
                    current_round_matches.append((away, home))

        rounds.append(current_round_matches)

        # Rotate participants (keeping index 0 fixed)
        participants = [participants[0]] + [participants[-1]] + participants[1:-1]

    if double_round:
        # Generate return fixtures reversing home/away
        return_rounds: List[List[Tuple[Any, Any]]] = []
        for round_matches in rounds:
            return_round = [(away, home) for home, away in round_matches]
            return_rounds.append(return_round)
        rounds.extend(return_rounds)

    return rounds
