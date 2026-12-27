# Sprinkler Coverage API Contract

## Overview
This document defines the data models, endpoints, and validation rules for the Python port of the sprinkler coverage problem. The goal is to calculate the minimum number of sprinklers needed to cover a garden bed of length `L` given a list of sprinklers, each with a position `x` and a radius `r`.

## Data Models

### Sprinkler
- `x` (float): The position of the sprinkler along the garden bed.
- `r` (float): The radius of the sprinkler's coverage.

### CoverageResult
- `count` (int): The minimum number of sprinklers required.
- `positions` (list[float]): The positions of the selected sprinklers.

## Endpoints (Internal API)

### `calculate_coverage(length: float, sprinklers: list[Sprinkler]) -> CoverageResult`
- **Description**: Calculates the minimum number of sprinklers needed to cover the garden bed.
- **Parameters**:
  - `length` (float): The total length of the garden bed.
  - `sprinklers` (list[Sprinkler]): A list of available sprinklers.
- **Returns**: A `CoverageResult` object.
- **Raises**:
  - `ValueError`: If `length` is negative or if a sprinkler has a negative radius.

## Validation Rules
1. `length` must be a non-negative float.
2. Each sprinkler's `x` and `r` must be non-negative floats.
3. The sprinklers must be sorted by their position `x` before processing.
4. A sprinkler is valid if its coverage interval `[x - r, x + r]` intersects with the garden bed `[0, length]`.

## Algorithm
1. Filter out invalid sprinklers (those that do not intersect the garden bed).
2. Sort the valid sprinklers by their left coverage boundary (`x - r`).
3. Use a greedy algorithm to select the minimum number of sprinklers:
   - Start at position `0`.
   - Find the sprinkler that covers the current position and extends the furthest to the right.
   - If no such sprinkler exists, return an error (or -1, depending on the spec).
   - Move the current position to the rightmost coverage of the selected sprinkler.
   - Repeat until the current position is greater than or equal to `length`.
