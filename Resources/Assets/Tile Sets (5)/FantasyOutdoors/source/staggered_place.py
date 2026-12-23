"""Place staggered dense-forest kits from outdoor_forest.png onto a tile map made of 2x2-tile forest cells."""
from PIL import Image
from outdoor_palette import T

KIT_LAYOUT = {
    "interior": (0, 0, 2, 2), "top": (2, 0, 2, 1), "bottom": (2, 1, 2, 2),
    "left": (4, 0, 1, 2), "right": (5, 0, 1, 2), "TL": (6, 0, 1, 1), "TR": (7, 0, 1, 1),
    "inner_notchTR": (6, 1, 1, 1), "inner_notchTL": (7, 1, 1, 1),
    "BL": (4, 2, 1, 2), "BR": (5, 2, 1, 2), "inner_notchBR": (0, 2, 2, 2), "inner_notchBL": (6, 2, 2, 2),
}
KIT_ORIGIN = {"broadleaf": (0, 9), "pine": (8, 9)}
STEP_LAYOUT = {"bottom_stepL": 0, "bottom_stepR": 2, "bottom_stepLR": 4}
KIT_LAYOUT.update({nm: (dc, -9, 2, 2) for nm, dc in STEP_LAYOUT.items()})  # rows 0-1

def kit_piece(sheet, kind, name):
    c0, r0 = KIT_ORIGIN[kind]
    dc, dr, w, h = KIT_LAYOUT[name]
    return sheet.crop(((c0+dc)*T, (r0+dr)*T, (c0+dc+w)*T, (r0+dr+h)*T))

def place_forest(canvas, sheet, kind, cells, ox, oy):
    """cells: set of (cx, cy) 2x2-tile forest cells. (ox, oy): tile coords of cell (0,0)'s top-left tile."""
    def put(name, tx, ty):
        canvas.alpha_composite(kit_piece(sheet, kind, name), ((ox + tx) * T, (oy + ty) * T))
    has = lambda cx, cy: (cx, cy) in cells
    for (cx, cy) in sorted(cells, key=lambda c: (c[1], c[0])):
        put("interior", 2*cx, 2*cy)
    for (cx, cy) in sorted(cells, key=lambda c: (c[1], c[0])):
        X, Y = 2*cx, 2*cy
        if not has(cx, cy-1): put("top", X, Y-1)
        if not has(cx-1, cy): put("left", X-1, Y)
        if not has(cx+1, cy): put("right", X+2, Y)
    # bottoms after, drawn in front
    for (cx, cy) in sorted(cells, key=lambda c: (c[1], c[0])):
        X, Y = 2*cx, 2*cy
        if not has(cx, cy+1):
            L, R = has(cx-1, cy+1), has(cx+1, cy+1)
            nm = "bottom_stepLR" if L and R else "bottom_stepL" if L else "bottom_stepR" if R else "bottom"
            put(nm, X, Y+2)
    for (cx, cy) in cells:
        X, Y = 2*cx, 2*cy
        if not has(cx, cy-1) and not has(cx-1, cy): put("TL", X-1, Y-1)
        if not has(cx, cy-1) and not has(cx+1, cy): put("TR", X+2, Y-1)
        if not has(cx, cy+1) and not has(cx-1, cy): put("BL", X-1, Y+2)
        if not has(cx, cy+1) and not has(cx+1, cy): put("BR", X+2, Y+2)
    # inner corners live in missing cells
    if cells:
        xs = [c[0] for c in cells]; ys = [c[1] for c in cells]
        for mx in range(min(xs)-1, max(xs)+2):
            for my in range(min(ys)-1, max(ys)+2):
                if has(mx, my):
                    continue
                X, Y = 2*mx, 2*my
                if has(mx-1, my) and has(mx, my+1) and has(mx-1, my+1):
                    put("inner_notchTR", X, Y+1)
                if has(mx+1, my) and has(mx, my+1) and has(mx+1, my+1):
                    put("inner_notchTL", X+1, Y+1)
                notch_lr = has(mx-1, my) and has(mx+1, my)
                if has(mx-1, my) and has(mx, my-1) and has(mx-1, my-1) and not notch_lr and not has(mx, my+1):
                    put("inner_notchBR", X, Y)
                if has(mx+1, my) and has(mx, my-1) and has(mx+1, my-1) and not notch_lr and not has(mx, my+1):
                    put("inner_notchBL", X, Y)
