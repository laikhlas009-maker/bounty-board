#!/usr/bin/env python3
"""
Solution for lateralus-lang #3151: wait times at two checkout lanes.
"""

class CheckoutLane:
    def __init__(self, lane_id: int):
        self.lane_id = lane_id
        self.queue = []
        self.total_wait_time = 0.0

    def add_customer(self, items: int):
        # 1 second per item + 2 seconds base processing
        processing_time = items * 1.0 + 2.0
        self.queue.append(processing_time)

    def get_current_wait(self) -> float:
        return sum(self.queue)


def simulate_checkout_lanes(customers: list[int]) -> dict:
    """
    Simulates two checkout lanes balancing incoming customers by shortest queue.
    
    Args:
        customers: List of integer item counts for each incoming customer.
        
    Returns:
        Dictionary containing total wait times and lane stats.
    """
    lane1 = CheckoutLane(1)
    lane2 = CheckoutLane(2)
    
    for items in customers:
        wait1 = lane1.get_current_wait()
        wait2 = lane2.get_current_wait()
        
        if wait1 <= wait2:
            lane1.add_customer(items)
        else:
            lane2.add_customer(items)
            
    return {
        "lane1_total_wait": lane1.get_current_wait(),
        "lane2_total_wait": lane2.get_current_wait(),
        "total_wait": lane1.get_current_wait() + lane2.get_current_wait(),
    }
