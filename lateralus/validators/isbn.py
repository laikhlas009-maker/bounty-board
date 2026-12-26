"""ISBN-13 check-digit validation."""

from typing import Union


def validate_isbn13(isbn: Union[str, int]) -> bool:
    """
    Validate an ISBN-13 check digit.

    Args:
        isbn: The ISBN-13 as a string or integer.

    Returns:
        True if the check digit is valid, False otherwise.
    """
    s = str(isbn).replace("-", "").replace(" ", "")
    if len(s) != 13 or not s.isdigit():
        return False
    
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(s))
    check = (10 - (total % 10)) % 10
    return check == int(s[-1])
