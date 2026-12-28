"""Dict encoding tutorial - filter shipment rows with a per-label mask."""

def filter_shipment_rows(rows: list, mask: list) -> list:
    """Filter shipment rows based on a boolean mask."""
    if not rows or not mask:
        return []
    return [row for row, keep in zip(rows, mask) if keep]
