"""Staggered singular-tree dense forest kits (broadleaf + pine), 2x2 repeating interior + edge pieces."""
import numpy as np
from PIL import Image
from outdoor_palette import (
    T, OUTLINE, TRANSP, LEAF, PINE, WOOD, MOSS, rect, vline, hline, px, fill_ellipse, add_outline,
)

TRUNK = {"hi": WOOD["hi"], "base": WOOD["mid"], "dark": WOOD["dark"], "deep": WOOD["deep"]}
M = 160  # canvas margin so global coords -160.. can be drawn
CW = CH = 320 + 2 * M

def broadleaf_crown():
    o = Image.new("RGBA", (64, 60), TRANSP)
    lumps = [(32, 25, 25, 22), (16, 33, 15, 14), (48, 33, 15, 14), (32, 40, 23, 14)]
    for (x, y, rx, ry) in lumps:
        fill_ellipse(o, x, y + 2, rx, ry, LEAF["dark"])
    for (x, y, rx, ry) in lumps:
        fill_ellipse(o, x, y, rx, ry, LEAF["mid"])
    for (x, y, rx, ry) in lumps:
        fill_ellipse(o, x - rx * 0.15, y - ry * 0.2, rx * 0.78, ry * 0.72, LEAF["base"])
    fill_ellipse(o, 24, 16, 11, 8, LEAF["hi"])
    for (x, y) in [(20, 30), (40, 26), (30, 40), (45, 38), (14, 36)]:
        px(o, x, y, LEAF["hi"]); px(o, x + 1, y + 1, LEAF["dark"])
    return add_outline(o, OUTLINE)

def pine_crown():
    o = Image.new("RGBA", (64, 64), TRANSP)
    tiers = [(2, 11, 18), (14, 19, 20), (28, 28, 22)]
    for (apex, half, hgt) in tiers:
        for r in range(hgt):
            w = int(half * r / hgt)
            y = apex + r
            for x in range(32 - w, 32 + w + 1):
                c = PINE["mid"]
                if x < 32: c = PINE["base"]
                if x < 32 - w * 0.45: c = PINE["hi"] if r < hgt * 0.6 else PINE["base"]
                if x > 32 + w * 0.55: c = PINE["dark"]
                if r >= hgt - 2: c = PINE["dark"]
                px(o, x, y, c)
    return add_outline(o, OUTLINE)

def lattice():
    pts = []
    for j in range(-8, 20):
        y = 32 * j
        xs = [32 + 64 * i for i in range(-4, 10)] if j % 2 == 0 else [64 * i for i in range(-4, 10)]
        for x in xs:
            pts.append((y, x))
    pts.sort()
    return pts

def stamp(canvas, spr, cx, cy):
    canvas.alpha_composite(spr, (int(cx - spr.width // 2) + M, int(cy - spr.height // 2) + M))

def outline_exposed(img):
    a = np.array(img); op = a[:, :, 3] > 0
    Hh, Ww = op.shape
    pad = np.pad(op, 1, constant_values=False)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    a[edge] = OUTLINE
    return Image.fromarray(a)

def render(kind, keep, bottom_centers_y=None, fill_bg=None, auto_trunks=False):
    """keep(x, y) decides whether the tree centred at (x, y) exists.
    bottom_centers_y: y of the bottom-most tree row that gets trunks (None = no trunks)."""
    spr = broadleaf_crown() if kind == "broadleaf" else pine_crown()
    trunks = Image.new("RGBA", (CW, CH), TRANSP)
    crowns = Image.new("RGBA", (CW, CH), TRANSP)
    present = [(y, x) for (y, x) in lattice() if keep(x, y)]
    def exposed_below(x, y):
        # a trunk shows if no kept tree sits in front of / below this one within its column
        for (yy, xx) in present:
            if yy > y and yy - y <= 64 and abs(xx - x) < 40:
                return False
        return True
    for (y, x) in present:
        if (bottom_centers_y is not None and y == bottom_centers_y) or (auto_trunks and exposed_below(x, y)):
            tx = x + M
            top = y + M + (16 if kind == "broadleaf" else 18)
            bot = y + M + 46
            rect(trunks, tx - 4, top, tx + 5, bot, TRUNK["base"])
            vline(trunks, tx - 4, top, bot, TRUNK["hi"])
            rect(trunks, tx + 3, top, tx + 5, bot, TRUNK["dark"])
            vline(trunks, tx, top + 6, bot - 6, TRUNK["dark"])
            rect(trunks, tx - 7, bot - 3, tx + 8, bot, TRUNK["base"])
            hline(trunks, tx - 7, tx + 8, bot - 1, TRUNK["deep"])
        stamp(crowns, spr, x, y)
    out = Image.new("RGBA", (CW, CH), TRANSP)
    out.alpha_composite(outline_exposed(trunks))
    out.alpha_composite(crowns)
    out = outline_exposed(out)
    return out

def crop(img, x0, y0, w, h):
    return img.crop((M + x0, M + y0, M + x0 + w * T, M + y0 + h * T))

def fill_under(tile, color):
    bg = Image.new("RGBA", tile.size, color)
    bg.alpha_composite(tile)
    return bg

def build_kit(kind):
    """Returns dict name -> image (sizes in tiles). Forest body: x in [0, 64], rows y in [0, 64] per block;
    bottom boundary at y=64 for bottom pieces."""
    deep = LEAF["deep"] if kind == "broadleaf" else PINE["deep"]
    kit = {}
    inf = render(kind, lambda x, y: True)
    kit["interior"] = fill_under(crop(inf, 0, 0, 2, 2), deep)
    # top edge: trees with centre y >= 0
    top = render(kind, lambda x, y: y >= 0)
    kit["top"] = crop(top, 0, -32, 2, 1)
    # bottom edge: trees with centre y <= 64, trunks on y == 64
    bot = render(kind, lambda x, y: y <= 64, bottom_centers_y=64)
    kit["bottom"] = crop(bot, 0, 64, 2, 2)
    # sides: forest x in [0, 64]
    left = render(kind, lambda x, y: x >= 0)
    kit["left"] = crop(left, -32, 0, 1, 2)
    right = render(kind, lambda x, y: x <= 64)
    kit["right"] = crop(right, 64, 0, 1, 2)
    # outer corners
    tl = render(kind, lambda x, y: 0 <= x <= 64 and y >= 0)
    kit["TL"] = crop(tl, -32, -32, 1, 1)
    kit["TR"] = crop(tl, 64, -32, 1, 1)
    bl = render(kind, lambda x, y: 0 <= x <= 64 and y <= 64, bottom_centers_y=64)
    kit["BL"] = crop(bl, -32, 64, 1, 2)
    br = render(kind, lambda x, y: x <= 64 and y <= 64, bottom_centers_y=64)
    kit["BR"] = crop(br, 64, 64, 1, 2)
    # inner (concave) corners: forest everywhere except one quadrant.
    # named by the corner of the forest body that is cut away? We name by where the notch is.
    # iTL: notch in the top-left quadrant (x<0, y<0) -> trees excluded if x<0 and y<0
    for nm, cond in {
        "iTL": lambda x, y: not (x < 0 and y < 0),
        "iTR": lambda x, y: not (x > 64 and y < 0),
        "iBL": lambda x, y: not (x < 0 and y > 64),
        "iBR": lambda x, y: not (x > 64 and y > 64),
    }.items():
        img = render(kind, cond)
        if nm == "iTL":
            kit[nm] = crop(img, -32, -32, 2, 2)
        elif nm == "iTR":
            kit[nm] = crop(img, 32, -32, 2, 2)
        elif nm == "iBL":
            kit[nm] = crop(img, -32, 32, 2, 2)
        else:
            kit[nm] = crop(img, 32, 32, 2, 2)
    return kit

# Inner-corner pieces, cropped from a stepped-forest truth render.
# name -> (notch cell, crop tile origin relative to global origin, w, h) for a 3x3-cell forest at cells (0..2, 0..2)
INNER_SPECS = {
    "inner_notchTR": ((2, 0), (4, 1), 1, 1),  # clearing cuts into the top-right: concave corner where lower top edge meets upper right edge
    "inner_notchTL": ((0, 0), (1, 1), 1, 1),
    "inner_notchBR": ((2, 2), (4, 4), 2, 2),  # bottom step (exposed bottom edge turns)
    "inner_notchBL": ((0, 2), (0, 4), 2, 2),
}
OX, OY = 128, 128

def truth_keep(cells):
    def f(x, y):
        for (cx, cy) in cells:
            if 64 * cx <= x <= 64 * cx + 64 and 64 * cy <= y <= 64 * cy + 64:
                return True
        return False
    return f

def truth_render(kind, cells):
    deep = LEAF["deep"] if kind == "broadleaf" else PINE["deep"]
    size = 16 * T
    img = render(kind, truth_keep(cells), auto_trunks=True)
    img = img.crop((M - OX, M - OY, M - OX + size, M - OY + size))
    a = np.array(img)
    for (cx, cy) in cells:
        y0, y1 = OY + 64 * cy, OY + 64 * cy + 64
        x0, x1 = OX + 64 * cx, OX + 64 * cx + 64
        m = a[y0:y1, x0:x1, 3] == 0
        a[y0:y1, x0:x1][m] = deep
    return Image.fromarray(a)

def full_kit(kind):
    kit = build_kit(kind)
    for nm, (notch, (tx, ty), w, h) in INNER_SPECS.items():
        cells = {(cx, cy) for cx in range(3) for cy in range(3)} - {notch}
        t = truth_render(kind, cells)
        kit[nm] = t.crop((OX + tx * T, OY + ty * T, OX + (tx + w) * T, OY + (ty + h) * T))
    kit.update(step_variants(kind))
    return kit

# Layout of one kit within an 8x4 tile block (col,row offsets, w, h)
KIT_LAYOUT = {
    "interior": (0, 0, 2, 2),
    "top": (2, 0, 2, 1),
    "bottom": (2, 1, 2, 2),
    "left": (4, 0, 1, 2),
    "right": (5, 0, 1, 2),
    "TL": (6, 0, 1, 1),
    "TR": (7, 0, 1, 1),
    "inner_notchTR": (6, 1, 1, 1),
    "inner_notchTL": (7, 1, 1, 1),
    "BL": (4, 2, 1, 2),
    "BR": (5, 2, 1, 2),
    "inner_notchBR": (0, 2, 2, 2),
    "inner_notchBL": (6, 2, 2, 2),
}

# Bottom-edge variants for stepped bottoms: when the cell below is missing but the forest
# continues downward beside it (lower-left and/or lower-right diagonal cell present), the
# trunk of the boundary tree is hidden behind the front trees of the continuing forest.
STEP_SPECS = {
    "bottom_stepL": ((3, 3), 3),
    "bottom_stepR": ((0, 3), 0),
    "bottom_stepLR": ((2, 3), 2),
}
STEP_LAYOUT = {"bottom_stepL": 0, "bottom_stepR": 2, "bottom_stepLR": 4}  # col offsets, rows 0-1
BIG_OX, BIG_OY = 160, 160

def truth_render_big(kind, cells):
    deep = LEAF["deep"] if kind == "broadleaf" else PINE["deep"]
    size = 20 * T
    img = render(kind, truth_keep(cells), auto_trunks=True)
    img = img.crop((M - BIG_OX, M - BIG_OY, M - BIG_OX + size, M - BIG_OY + size))
    a = np.array(img)
    for (cx, cy) in cells:
        y0, y1 = BIG_OY + 64 * cy, BIG_OY + 64 * cy + 64
        x0, x1 = BIG_OX + 64 * cx, BIG_OX + 64 * cx + 64
        m = a[y0:y1, x0:x1, 3] == 0
        a[y0:y1, x0:x1][m] = deep
    return Image.fromarray(a)

def step_variants(kind):
    out = {}
    for nm, (notch, cx) in STEP_SPECS.items():
        cells = {(a, b) for a in range(4) for b in range(4)} - {notch}
        t = truth_render_big(kind, cells)
        out[nm] = t.crop((BIG_OX + 64 * cx, BIG_OY + 64 * 3, BIG_OX + 64 * cx + 64, BIG_OY + 64 * 3 + 64))
    return out

def paste_kit(sheet, kind, c0, r0):
    kit = full_kit(kind)
    for nm, (dc, dr, w, h) in KIT_LAYOUT.items():
        sheet.alpha_composite(kit[nm], ((c0 + dc) * T, (r0 + dr) * T))
    for nm, dc in STEP_LAYOUT.items():
        sheet.alpha_composite(kit[nm], ((c0 + dc) * T, 0))
    return kit
