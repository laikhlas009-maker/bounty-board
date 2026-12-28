"""Tests for shelf life and stock rotation under daily demand."""

from datetime import date
import pytest

from shelf_rotation import Batch, Inventory, StockRotator


def test_batch_expiry():
    b = Batch("B1", 10, date(2023, 1, 1), 5)
    assert b.expiry_date == date(2023, 1, 6)
    assert b.is_expired(date(2023, 1, 6))
    assert not b.is_expired(date(2023, 1, 5))


def test_inventory_add_and_remove_expired():
    inv = Inventory()
    inv.add_batch(Batch("B1", 10, date(2023, 1, 1), 3))  # expires Jan 4
    inv.add_batch(Batch(
        "B2", 20,
        date(2023, 1, 2),
        10,
    ))  # expires Jan 12

    expired = inv.remove_expired(date(2023, 1, 4))
    assert len(expired) == 1
    assert expired[0].batch_id == "B1"
    assert inv.total_stock() == 20


def test_fifo_stock_rotation_and_demand():
    inv = Inventory()
    # B1 produced earlier, expires later
    inv.add_batch(Batch("B1", 10, date(2023, 1, 1), 10))
    # B2 produced later
    inv.add_batch(Batch("B2", 15, date(2023, 1, 2), 10))

    rotator = StockRotator(inv)
    res = rotator.process_daily_demand(date(2023, 1, 3), 12)

    assert res["fulfilled"] == 12
    assert res["unmet"] == 0
    assert res["consumed"] == [("B1", 10), ("B2", 2)]
    assert inv.total_stock() == 13  # 15 - 2 remaining in B2


def test_negative_demand_raises():
    inv = Inventory()
    rotator = StockRotator(inv)
    with pytest.raises(ValueError):
        rotator.process_daily_demand(date(2023, 1, 1), -5)


def test_invalid_batch_raises():
    inv = Inventory()
    with pytest.raises(ValueError):
        inv.add_batch(Batch("B_bad", -1, date(2023, 1, 1), 5))
    with pytest.raises(ValueError):
        inv.add_batch(Batch("B_bad", 10, date(2023, 1, 1), -5))
