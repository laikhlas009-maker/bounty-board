import pytest\n\nfrom qgram import bigrams, bigram_score, best_match\n\n\n@pytest.mark.parametrize(
    "input_str,expected",
    [
        ("", ()),
        ("a", ()),
        ("ab", (("a", "b"),)),
        ("abc", (("a", "b"), ("b", "c"))),
    ],
)
def test_bigrams(input_str, expected):
    assert bigrams(input_str) == expected\n\n\n@pytest.mark.parametrize(
    "a,b,expected",
    [
        ("", "", 1.0),
        ("a", "", 0.0),
        ("", "a", 0.0),
        ("ab", "ab", 1.0),
        ("ab", "ba", 0.0),
        ("abcd", "abcf", 0.75),
    ],
)
def test_bigram_score(a, b, expected):
    assert pytest.approx(bigram_score(a, b), 1e-9) == expected\n\n\ndef test_best_match():\n    target = "hello"
    candidates = ["hallo", "hullo", "hell", "yellow"]
    best, score = best_match(target, candidates)
    assert best == "hallo"  # highest Dice coefficient
    assert 0 < score <= 1\n