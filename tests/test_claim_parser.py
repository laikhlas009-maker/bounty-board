import pytest
from claim import parse_claim_command

@pytest.mark.parametrize(
    "text,expected",
    [
        ("/claim 123", 123),
        ("/claim #456", 456),
        ("Please /claim   789 now", 789),
        ("/CLAIM 42", 42),
        ("random text", None),
        ("/claim -5", None),
        ("/claim 0", None),
        ("/claim abc", None),
        ("/claim", None),
        ("/claim #", None),
    ],
)
def test_parse_claim_command(text, expected):
    assert parse_claim_command(text) == expected

def test_parse_claim_command_non_string():
    assert parse_claim_command(None) is None
    assert parse_claim_command(123) is None
