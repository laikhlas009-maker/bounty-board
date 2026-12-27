import unittest
from mpc_alternative import MPCAlternativeManager

class TestMPCAlternativeManager(unittest.TestCase):
    def setUp(self):
        self.manager = MPCAlternativeManager(min_stake=1000)

    def test_manager_initialization(self):
        self.assertEqual(self.manager.min_stake, 1000)

    def test_node_evaluation(self):
        result = self.manager.evaluate({
            "node_id": "node-999",
            "stake": 2500,
            "offline_proof": "proof_ok",
            "status": "active"
        })
        self.assertTrue(result)

if __name__ == "__main__":
    unittest.main()
