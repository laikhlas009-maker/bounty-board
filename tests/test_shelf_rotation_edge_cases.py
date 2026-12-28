import unittest
from datetime import date, timedelta
from shelf_rotation import ShelfRotationManager, StockItem, DailyDemand

class TestShelfRotationEdgeCases(unittest.TestCase):
    def setUp(self):
        self.manager = ShelfRotationManager()

    def test_zero_demand(self):
        item = StockItem(id="item-001", name="Milk", batch="B1", shelf_life_days=5, remaining_days=5, quantity=100)
        demand = DailyDemand(item_id="item-001", date=date.today(), quantity=0)
        result = self.manager.process_daily_demand(item, demand)
        self.assertEqual(result.remaining_quantity, 100)
        self.assertEqual(result.spoiled_quantity, 0)

    def test_negative_stock_clamping(self):
        item = StockItem(id="item-002", name="Bread", batch="B2", shelf_life_days=3, remaining_days=2, quantity=10)
        demand = DailyDemand(item_id="item-002", date=date.today(), quantity=50)
        result = self.manager.process_daily_demand(item, demand)
        self.assertEqual(result.remaining_quantity, 0)
        self.assertEqual(result.fulfilled_quantity, 10)

    def test_boundary_dates(self):
        today = date.today()
        yesterday = today - timedelta(days=1)
        item = StockItem(id="item-003", name="Yogurt", batch="B3", shelf_life_days=1, remaining_days=0, quantity=20)
        result = self.manager.expire_stock([item], current_date=today)
        self.assertEqual(result[0].status, "EXPIRED")
        self.assertEqual(result[0].remaining_quantity, 0)

    def test_concurrent_updates(self):
        import threading
        item = StockItem(id="item-004", name="Cheese", batch="B4", shelf_life_days=10, remaining_days=8, quantity=1000)
        
        def worker():
            for _ in range(50):
                self.manager.adjust_quantity(item, -1)

        threads = [threading.Thread(target=worker) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(item.quantity, 800)

if __name__ == "__main اصلی__":
    unittest.main()
