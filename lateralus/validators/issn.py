"""ISSN check-digit validation."""

from typing import Union


def validate_issn(issn: Union[str, int]) -> bool:
    """
    Validate an ISSN check digit.

    Args:
        issn: The ISSN as a string or integer.

    Returns:
        True if the check digit is valid, False otherwise.
    """
    s = str(issn).replace("-", "").replace(" ", "")
    if len(s) != 8 or not s.isdigit():
        return False
    
    total = sum(int(d) * (8 - i) for i, d in enumerate(s))
    check = (12 - (total % 11)) % 11
    
    if check == 10:
        return s[-1] == 'X'
    return check == int(s[-1])
