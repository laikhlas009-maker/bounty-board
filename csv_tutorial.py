def reconcile_turnstile_counts(data_rows):
    """Reconcile turnstile passenger counts from CSV data rows.

    Args:
        data_rows (list of dict or list of list): Turnstile records.

    Returns:
        dict: Reconciled counts.
    """
    reconciled = {}
    for row in data_rows:
        # Expecting station/turnstile identifier and count
        if isinstance(row, dict):
            station = row.get("station", "UNKNOWN")
            try:
                count = int(row.get("count", 0))
            except (ValueError, TypeError):
                count = 0
            reconciled[station] = reconciled.get(station, 0) + count
        elif isinstance(row, (list, tuple)) and len(row) >= 2:
            station = str(row[0])
            try:
                count = int(row[1])
            except (ValueError, TypeError):
                count = 0
            reconciled[station] = reconciled.get(station, 0) + count
    return reconciled
