"""MPC alternative module for control-node offline validation and eligibility."""

def validate_offline_eligibility(node_data: dict, min_stake: int = 1000) -> bool:
    if not isinstance(node_data, dict):
        return False
    if node_data.get("status") != "active":
        return False
    if node_data.get("stake", 0) < min_stake:
        return False
    if not node_data.get("offline_proof"):
        return False
    return True

class MPCAlternativeManager:
    def __init__(self, min_stake: int = 1000):
        self.min_stake = min_stake

    def evaluate(self, node_data: dict) -> bool:
        return validate_offline_eligibility(node_data, self.min_stake)
