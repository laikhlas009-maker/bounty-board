"""Raster coastline length calculation by terrain class for lateralus-lang #3037."""

def compute_raster_coastline_length(raster_grid, terrain_classes, resolution_meters=1.0):
    """Compute coastline length for specified terrain classes in a raster grid.
    
    A coastline segment is defined as an edge between a cell of a target terrain class
    and a cell of a different class (or out-of-bounds/water, represented by 0 or None).
    """
    if not raster_grid or not raster_grid[0]:
        return {tc: 0.0 for tc in terrain_classes}

    rows = len(raster_grid)
    cols = len(raster_grid[0])
    
    # Normalize terrain_classes to a set for O(1) lookup
    target_classes = set(terrain_classes)
    lengths = {tc: 0.0 for tc in target_classes}
    
    def get_cell(r, c):
        if 0 <= r < rows and 0 <= c < cols:
            return raster_grid[r][c]
        return None

    for r in range(rows):
        for c in range(cols):
            current = raster_grid[r][c]
            if current in target_classes:
                # Check 4 cardinal neighbors (right, down, left, up)
                # To avoid double counting, we check right and down edges
                neighbors = [
                    get_cell(r, c + 1),  # right
                    get_cell(r + 1, c)   # down
                ]
                for n in neighbors:
                    if n != current:
                        lengths[current] += resolution_meters
                        
    return lengths
