import unittest
from mpc_alternative import validate_offline_eligibility

class TestMPCOfflineValidation(unittest.TestCase):
    def test_valid_eligibility(self):
        node_data = {
            "node_id": "node-001",
            "stake": 5000,
            "offline_proof": "valid_signature_hash_abc123",
            "status": "active"
        }
        self.assertTrue(validate_offline_eligibility(node_data))

    def test_invalid_low_stake(self):
        node_data = {
            "node_id": "node-002",
            "stake": 100,
            "offline_proof": "valid_signature_hash_abc123",
            "status": "active"
        }
        self.assertFalse(validate_offline_eligibility(node_data))

    def test_inactive_node(self):
        node_data = {
            "node_id": "node-003",
            "stake": 5000,
            "offline_proof": "valid_signature_hash_abc123",
            "status": "suspended"
        }
        self.assertFalse(validate_offline_eligibility(node_data))

if __name__ == "__main__":
    unittest.main()
