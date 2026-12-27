# Architectural Design: Whole-Box Replenishment

## Overview
This document outlines the structure for the Python port of the 'whole-box replenishment with price and surplus tie-breaks' feature. The design adheres to the existing `bounty-broker` repository conventions, utilizing standard Python 3.11+ idioms and integrating seamlessly with the current CI/CD pipeline.

## Module Diagram

```
src/
├── replenishment/
│   ├── __init__.py
│   ├── models.py          # Dataclasses for Box, Item, and ReplenishmentState
│   ├── core.py            # Core replenishment logic and tie-breaking algorithms
│   └── utils.py           # Helper functions for price normalization and surplus calculation
└── tests/
    ├── __init__.py
    └── test_replenishment.py # Unit and integration tests
```

## Key Components

### 1. `models.py`
Defines the core data structures using `dataclasses` for immutability and clarity.
- `Item`: Represents a single product with `id`, `name`, `price`, and `surplus`.
- `Box`: Represents a container with a `capacity` and a list of `Item`s.
- `ReplenishmentState`: Holds the current state of the system, including available items and target boxes.

### 2. `core.py`
Implements the business logic.
- `calculate_replenishment(state: ReplenishmentState) -> List[Item]`: 
  - Primary function that determines which items to add to boxes.
  - Implements the 'whole-box' constraint (items must fill the box completely or be rejected based on specific rules).
- `resolve_tie_breaks(candidates: List[Item]) -> List[Item]`: 
  - Handles the tie-breaking logic.
  - Priority 1: Lowest Price.
  - Priority 2: Highest Surplus.
  - Priority 3: Lexicographical order by ID (for deterministic behavior).

### 3. `utils.py`
- `normalize_price(price: float) -> Decimal`: Ensures consistent price handling to avoid floating-point errors.
- `calculate_surplus(item: Item, current_stock: int) -> int`: Computes the surplus value for tie-breaking.

## Integration Points
- **CI/CD**: The new modules will be tested via `pytest` in the existing `tests.yml` workflow.
- **Dependencies**: No new external dependencies are required; only standard library (`dataclasses`, `decimal`, `typing`) is used.

## Testing Strategy
- **Unit Tests**: Verify individual functions in `core.py` and `utils.py`.
- **Edge Cases**: 
  - Empty boxes.
  - Items with identical price and surplus.
  - Floating-point precision issues in price comparison.
- **Integration Tests**: Simulate a full replenishment cycle with a mock `ReplenishmentState`.

## Next Steps for Builder
1. Implement `models.py` with full type hints.
2. Implement `core.py` focusing on the tie-breaking logic.
3. Write comprehensive tests in `tests/test_replenishment.py`.
4. Ensure all tests pass with `python3 -m pytest`.