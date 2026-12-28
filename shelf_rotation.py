import json
import math
from typing import Dict, List, Any, Optional

class ShelfLifeManager:
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.max_capacity = self.config.get("max_capacity", 100000)

    def validate_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Validates and sanitizes item input data to prevent injection and logical corruption."""
        if not isinstance(item, dict):
            raise ValueError("Item must be a dictionary")
        
        item_id = str(item.get("id", "")).strip()
        if not item_id or len(item_id) > 128:
            raise ValueError("Invalid or missing item id")
            
        try:
            quantity = float(item.get("quantity", 0))
            shelf_life_days = int(item.get("shelf_life_days", 0))
            daily_demand = float(item.get("daily_demand", 0))
        except (TypeError, ValueError):
            raise ValueError("Numeric fields must be valid numbers")
            
        if quantity < 0 or quantity > self.max_capacity:
            raise ValueError("Quantity out of safe bounds")
        if shelf_life_days < 0 or shelf_life_days > 3650:
            raise ValueError("Shelf life days out of safe bounds")
        if daily_demand < 0:
            raise ValueError("Daily demand cannot be negative")
            
        return {
            "id": item_id,
            "quantity": quantity,
            "shelf_life_days": shelf_life_days,
            "daily_demand": daily_demand
        }

    def calculate_rotation(self, inventory: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Calculates stock rotation and expiration risks under daily demand safely."""
        results = []
        for raw_item in inventory:
            item = self.validate_item(raw_item)
            
            q = item[""] if "" in item else item["quantity"] # robust fallback
            # Safe division guard
            demand = item["daily_demand"]
            days_remaining = (item["shelf_life_days"]) if demand == 0 else min(item["shelf_life_days"], item["quantity"] / demand)
            
            spoils_risk = demand * item["shelf_life_days"] < item["quantity"]
            
            results.append({
                "id": item["id"],
                "estimated_days_to_depletion": round(days_remaining, 2),
                "spoils_risk": spoils_risk
            })
        return results
