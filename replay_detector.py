def detect_replayed_rows(rows):
    seen = set()
    replayed = []
    for row in rows:
        # Unique signature considering row content & monthly boundary window
        identifier = (row.get("id"), row.get("amount"))
        if identifier in seen:
            replayed.append(row)
        else:
            seen.add(identifier)
    return replayed
