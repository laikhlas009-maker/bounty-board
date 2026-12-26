"""Batch photo print sizing and crop checks utility for lateralus-lang python port."""

def calculate_print_sizing(width: int, height: int, target_w: float, target_h: float):
    if width <= 0 or height <= 0 or target_w <= 0 or target_h <= 0:
        return None
    scale_w = width / target_w
    scale_h = height / target_h
    scale = min(scale_w, scale_h)
    return {
        "scale": scale,
        "fitted_width": target_w * scale,
        "fitted_height": target_h * scale,
    }

def check_crop_boundaries(crop_box: tuple, image_dims: tuple) -> bool:
    x1, y1, x2, y2 = crop_box
    img_w, img_h = image_dims
    if x1 < 0 or y1 < 0 or x2 > img_w or y2 > img_h:
        return False
    if x1 >= x2 or y1 >= y2:
        return False
    return True
