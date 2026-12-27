from decimal import Decimal
from typing import List

from .models import Item, ReplenishmentState

def resolve_tie_breaks(candidates: List[Item]) -> List[Item]:
    """
    Sorts items by:
    1. Price (ascending)
    2. Surplus (descending)
    3. ID (ascending, lexicographical)
    """
    return sorted(candidates, key=lambda x: (x.price, -x.surplus, x.id))

def calculate_replenishment(state: ReplenishmentState) -> List[Item]:
    """
    Determines which items to replenish in the boxes.
    Logic: 
    - For each box, if not full, find the best candidate from available_items.
    - 'Whole-box' constraint: We only add items if they can fill the box or if we are doing a partial fill based on specific business rules (to be refined).
    - For this port, we assume we fill boxes one item at a time using the tie-breaker.
    """
    replenished = []
    available = list(state.available_items)
    
    for box in state.boxes:
        if box.is_full:
            continue
        
        # Find the best item for this box
        if not available:
            break
            
        # Sort available items using tie-breakers
        sorted_available = resolve_tie_breaks(available)
        best_item = sorted_available[0]
        
        # Add to box and remove from available
        box.items.append(best_item)
        available.remove(best_item)
        replenished.append(best_item)
        
    return replenished