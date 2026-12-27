import pytest
from lateralus_lang.round_robin import generate_round_robin_fixtures


def test_empty_competitors():
    assert generate_round_robin_fixtures([]) == []


def test_even_competitors():
    competitors = ["A", "B", "C", "D"]
    fixtures = generate_round_robin_fixtures(competitors)
    # For 4 competitors, expect 3 rounds
    assert len(fixtures) == 3
    # Verify all unique pairs are covered
    all_pairs = set()
    for r in fixtures:
        for home, away in r:
            all_pairs.add((home, away))
            all_pairs.add((away, home))
    
    expected_pairs = {
        ("A", "B"), ("A", "C"), ("A", "D"),
        ("B", "A"), ("C", "A"), ("D", "A"),
        ("B", "C"), ("C", "B"),
        ("B", "D"), ("D", "B"),
        ("C", "D"), ("D", "C")
    }
    assert all_pairs == expected_pairs


def test_odd_competitors():
    competitors = [1, 2, 3]
    fixtures = generate_round_robin_fixtures(competitors)
    # For 3 competitors, expect 3 rounds (each gets a bye once)
    assert len(fixtures) == 3
    for r in fixtures:
        assert len(r) == 1
