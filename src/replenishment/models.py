from dataclasses import dataclass, field
from decimal import Decimal
from typing import List

@dataclass(frozen=True)
class Item:
    id: str
    name: str
    price: Decimal
    surplus: int

@dataclass
class Box:
    capacity: int
    items: List[Item] = field(default_factory=list)

    @property
    def current_count(self) -> int:
        return len(self.items)

    @property
    def is_full(self) -> bool:
        return self.current_count >= self.capacity

@dataclass
class ReplenishmentState:
    boxes: List[Box]
    available_items: List[Item]