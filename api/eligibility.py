"""Eligibility check for a two-lane ferry loading Python port."""

def check_eligibility(data: dict) -> bool:
    """Checks if the ferry loading port configuration is eligible (two lanes and active)."""
    if not isinstance(data, dict):
        return False
    return data.get("lanes") == 2 and bool(data.get("active", False))
