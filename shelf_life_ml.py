import json
from pathlib import Path
import math

class DemandForecaster:
    def __init__(self, config_path="config.json"):
        self.enabled = False
        self.alpha = 0.3  # Smoothing factor for Exponential Smoothing / EMA
        try:
            cfg_file = Path(config_path)
            if cfg_file.exists():
                cfg = json.loads(cfg_file.read_text())
                ml_cfg = cfg.get("demand_forecast_ml", {}) 
                self.enabled = ml_cfg.get("enabled", False)
                self.alpha = ml_cfg.get("alpha", 0.3)
        except Exception:
            pass

    def forecast(self, historical_demand: list[float]) -> float:
        """
        Forecasts next day demand using Exponential Moving Average (EMA),
        acting as a lightweight online ML forecasting model.
        If disabled or history is empty, returns 0.0 or a safe baseline.
        """
        if not self.enabled or not historical_demand:
            return float(historical_demand[-1]) if historical_demand else 0.0
        
        # Simple Exponential Smoothing (SES)
        s = historical_demand[0]
        for t in historical_demand[1:]:
            s = self.alpha * t + (1 - self.alpha) * s
        return round(float(s), 4)

    def adjust_stock_rotation(self, current_stock: float, shelf_life_days: int, historical_demand: list[float]) -> dict:
        predicted_demand = self.forecast(historical_demand) if self.enabled else (sum(historical_demand)/len(historical_demand) if historical_demand else 0.0)
        
        # Risk score based on stock vs predicted demand over remaining shelf life
        risk_horizon = max(1, shelf_life_days)
        projected_consumption = predicted_demand * risk_horizon
        spoilage_risk = max(0.0, current_stock - projected_consumption)
        
        return {
            "enabled": self.enabled,
            "predicted_daily_demand": predicted_demand,
            "projected_consumption": projected_consumption,
            "spoilage_risk_units": round(spoilage_risk, 2),
            "rotation_priority": "HIGH" if spoilage_risk > 0 and (current_stock / risk_horizon > predicted_demand * 1.5) else "NORMAL"
        }
