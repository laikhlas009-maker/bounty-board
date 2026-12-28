import unittest
from pathlib import Path
import json
from shelf_life_ml import DemandForecaster

class TestDemandForecaster(unittest.TestCase):
    def setUp(self):
        self.config_path = "test_config_ml.json"
        Path(self.config_path).write_text(json.dumps({"demand_forecast_ml": {"enabled": True, "alpha": 0.4}}))

    def tearDown(self):
        p = Path(self.config_path)
        if p.exists():
            p.unlink()

    def test_forecast_disabled(self):
        forecaster = DemandForecaster(config_path="nonexistent.json")
        self.assertFalse(forecaster.enabled)
        res = forecaster.forecast([10, 20, 30])
        self.assertEqual(res, 30.0)  # fallback to last value

    def test_forecast_enabled_synthetic_data(self):
        forecaster = DemandForecaster(config_path=self.config_path)
        self.assertTrue(forecaster.enabled)
        # Steady increasing demand
        history = [10.0, 12.0, 15.0, 18.0, 22.0]
        prediction = forecaster.forecast(history)
        self.assertGreater(prediction, 15.0)
        self.assertLessEqual(prediction, 22.0)

    def test_stock_rotation_adjustment(self):
        forecaster = DemandForecaster(config_path=self.config_path)
        result = forecaster.adjust_stock_rotation(current_stock=100.0, shelf_life_days=5, historical_demand=[10, 12, 14])
        self.assertIn("predicted_daily_demand", result)
        self.assertIn("spoilage_risk_units", result)
        self.assertIn("rotation_priority", result)

if __name__ == "__main":
    unittest.main()
