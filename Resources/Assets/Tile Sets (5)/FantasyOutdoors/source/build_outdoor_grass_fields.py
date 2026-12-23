"""Generate final/outdoor_grass_fields.png (512x352, 16x11 tiles of 32x32)."""
import math
import numpy as np
from PIL import Image
from outdoor_palette import (
    T, OUTLINE, TRANSP, GRASS, DIRT, WOOD, TIMBER, STONE, LEAF, MOSS, MED, TALL, WHEAT, SOIL, HAY, PUMPKIN, RED_CLOTH, CREAM_CLOTH,
    h2, h2t, new_tile, px, rect, hline, vline, box_outline, fill_ellipse, add_outline, enforce_hard_alpha,
    paste_tile, paste_tile_opaque, dither_shadow_ellipse,
)

# ------------------------------------------------------------------ helpers
def shade_pick(pal, t):
    if t > 0.80: return pal["hi"]
    if t > 0.42: return pal["base"]
    if t > 0.18: return pal["mid"]
    return pal["dark"]

def wrap_layer(fn, W, H):
    """Draw fn on a canvas padded by one tile period on every side; return the center crop.
    Guarantees seamless tiling of anything fn draws (fn must use global coords)."""
    big = Image.new("RGBA", (W + 2 * T, H + 2 * T), TRANSP)
    fn(big, T, T)
    return big.crop((T, T, T + W, T + H))

# ------------------------------------------------------------------ base grounds (identical generators to town_terrain.py)
def make_grass(variant=0):
    im = new_tile(bg=GRASS["base"])
    for y in range(T):
        for x in range(T):
            r = h2(x, y, 10 + variant * 7)
            if r > 0.92: px(im, x, y, GRASS["hi"])
            elif r < 0.08: px(im, x, y, GRASS["mid"])
    tuft_sets = [
        [(5, 6), (20, 14), (10, 24), (26, 27)],
        [(3, 10), (15, 5), (25, 16), (8, 22), (21, 28)],
        [(6, 8), (22, 20)],
        [(4, 15), (18, 8), (26, 24), (12, 28)],
    ]
    for (tx, ty) in tuft_sets[variant % 4]:
        px(im, tx % T, ty % T, GRASS["mid"])
        px(im, (tx - 1) % T, (ty - 1) % T, GRASS["hi"])
        px(im, (tx + 1) % T, (ty - 1) % T, GRASS["hi"])
        px(im, tx % T, (ty + 1) % T, GRASS["dark"])
    if variant == 2:
        flowers = [
            (9, 13, (252, 250, 232, 255), (242, 202, 74, 255)),
            (24, 7, (252, 232, 110, 255), (216, 138, 48, 255)),
            (16, 25, (252, 250, 232, 255), (242, 202, 74, 255)),
        ]
        for fx, fy, pet, ctr in flowers:
            px(im, fx, fy + 1, GRASS["dark"])
            px(im, fx - 1, fy, pet); px(im, fx + 1, fy, pet)
            px(im, fx, fy - 1, pet); px(im, fx, fy + 1, pet)
            px(im, fx, fy, ctr)
    elif variant == 3:
        for cx, cy in [(10, 9), (23, 18), (7, 25)]:
            px(im, cx, cy, GRASS["deep"])
            px(im, cx - 1, cy - 1, GRASS["hi"])
            px(im, cx + 1, cy - 1, GRASS["hi"])
            px(im, cx, cy + 1, GRASS["mid"])
    return im

# ------------------------------------------------------------------ forest floor / moss
def make_moss(variant=0, W0=T, H0=T):
    def draw(big, ox, oy):
        # moss cushions on darker loam, repeated per 32px period
        for ty in range(-1, H0 // T + 1):
            for tx in range(-1, W0 // T + 1):
                for gy in range(0, 3):
                    for gx in range(-1, 4):
                        cx = tx * T + gx * 11 + (gy % 2) * 5 + int(h2(gx, gy, 5) * 4)
                        cy = ty * T + gy * 11 + int(h2(gx, gy, 9) * 4)
                        rx = 5 + int(h2(gx, gy, 13) * 2)
                        ry = 4 + int(h2(gx, gy, 17) * 2)
                        fill_ellipse(big, ox + cx, oy + cy + 1, rx, ry, MOSS["dark"])
                        fill_ellipse(big, ox + cx, oy + cy, rx - 1, ry - 1, MOSS["base"])
                        fill_ellipse(big, ox + cx - 1, oy + cy - 1, rx - 3, ry - 2, MOSS["hi"])
    im = Image.new("RGBA", (W0, H0), MOSS["mid"])
    layer = wrap_layer(draw, W0, H0)
    im.paste(layer, (0, 0), layer)
    if W0 == T:
        leaves = {0: [(6, 20), (22, 8)], 1: [(14, 14), (26, 26), (4, 4)], 2: [(10, 27), (20, 3), (28, 16)]}[variant]
        cols = [(196, 132, 60, 255), (172, 92, 52, 255), (214, 168, 78, 255)]
        for i, (lx, ly) in enumerate(leaves):
            c = cols[(i + variant) % 3]
            px(im, lx, ly, c); px(im, lx + 1, ly, c); px(im, lx, ly + 1, (120, 70, 40, 255))
        if variant == 2:
            px(im, 17, 21, RED_CLOTH["base"]); px(im, 18, 21, RED_CLOTH["hi"]); px(im, 17, 22, CREAM_CLOTH["base"])
    return im

def make_stubble(variant=0):
    """Harvested wheat stubble: short pale cut stems in rows on dry earth."""
    im = new_tile(bg=(168, 138, 84, 255))
    for y in range(T):
        for x in range(T):
            r = h2t(x, y, 60 + variant)
            if r > 0.9: px(im, x, y, (186, 156, 98, 255))
            elif r < 0.1: px(im, x, y, (146, 116, 70, 255))
    for ry in range(3, T, 8):
        y0 = ry + (variant * 2) % 3
        for sx in range((ry // 8) % 2 * 2, T, 4):
            px(im, sx, y0, WHEAT["hi"])
            px(im, sx, (y0 + 1) % T, WHEAT["stem"])
            px(im, sx, (y0 + 2) % T, (120, 92, 54, 255))
    return im

def make_soil(variant=0):
    """Tilled farmland: horizontal furrows (period 8)."""
    im = new_tile(bg=SOIL["base"])
    for y in range(T):
        sy = y % 8
        for x in range(T):
            if sy == 0: col = SOIL["deep"]
            elif sy == 1: col = SOIL["dark"]
            elif sy in (2, 3): col = SOIL["mid"]
            elif sy == 4: col = SOIL["hi"]
            elif sy == 5: col = SOIL["base"]
            else: col = SOIL["mid"]
            r = h2t(x, y, 70 + variant)
            if sy in (3, 4, 5) and r > 0.88: col = SOIL["hi"]
            if sy in (2, 6) and r < 0.08: col = SOIL["dark"]
            px(im, x, y, col)
    clods = {0: [(5, 4), (19, 12), (11, 20), (27, 28)], 1: [(9, 4), (24, 20), (3, 28), (15, 12)], 2: [(13, 4), (28, 12), (7, 20), (21, 28)]}[variant]
    for cx, cy in clods:
        px(im, cx, cy, SOIL["dark"]); px(im, cx + 1, cy, SOIL["mid"]); px(im, cx, cy - 1, SOIL["hi"])
    return im

# ------------------------------------------------------------------ layered foliage textures (periodic in global coords)
CROWNS = {
    "med": [(2, 3, 6, 5), (13, 1, 6, 5), (24, 4, 6, 5), (7, 11, 6, 5), (18, 10, 6, 5), (29, 12, 6, 5),
            (2, 19, 6, 5), (12, 18, 6, 5), (23, 20, 6, 5), (7, 27, 6, 5), (18, 26, 6, 5), (28, 28, 6, 5)],
    "tall": [(3, 4, 7, 6), (15, 2, 7, 6), (26, 5, 7, 6), (8, 13, 7, 6), (20, 12, 7, 6), (30, 14, 7, 6),
             (2, 22, 7, 6), (14, 21, 7, 6), (25, 23, 7, 6), (8, 30, 7, 6), (20, 29, 7, 6)],
    "wheat": [(2, 3, 6, 5), (12, 1, 6, 5), (23, 3, 6, 5), (7, 11, 6, 5), (18, 10, 6, 5), (28, 12, 6, 5),
              (2, 19, 6, 5), (12, 18, 6, 5), (23, 20, 6, 5), (7, 27, 6, 5), (18, 26, 6, 5), (29, 28, 6, 5)],
}

def foliage_texture(kind, variant=0, W=T, H=T):
    """Seamless layered crown/tuft texture over W x H (W,H multiples of 32)."""
    pal = {"med": MED, "tall": TALL, "wheat": WHEAT}[kind]
    im = Image.new("RGBA", (W, H), pal["deep"])
    def draw(big, ox, oy):
        for ty in range(-1, H // T + 1):
            for tx in range(-1, W // T + 1):
                for i, (cx0, cy0, rx, ry) in enumerate(CROWNS[kind]):
                    cx = cx0 + tx * T
                    cy = cy0 + ty * T
                    dx = int(h2(i, variant, 3) * 3) - 1
                    dy = int(h2(i, variant, 4) * 3) - 1
                    X, Y = ox + cx + dx, oy + cy + dy
                    fill_ellipse(big, X, Y + 2, rx, ry, pal["dark"])
                    fill_ellipse(big, X, Y, rx, ry, pal["mid"])
                    fill_ellipse(big, X - 1, Y - 1, rx - 1, ry - 1, pal["base"])
                    fill_ellipse(big, X - 2, Y - 2, max(1, rx - 3), max(1, ry - 3), pal["hi"])
                    if kind == "wheat":
                        for k in (-2, 0, 2):
                            px(big, X + k, Y - 1, WHEAT["hi"])
                            px(big, X + k, Y, WHEAT["base"])
                    else:
                        px(big, X - 1, Y - 2, pal["hi"]); px(big, X + 1, Y - 3, pal["hi"])
                        px(big, X, Y, pal["mid"])
    layer = wrap_layer(draw, W, H)
    im.paste(layer, (0, 0), layer)
    if kind == "tall":
        # upright blade strokes give tall grass its taller, denser look
        def blades(big, ox, oy):
            for ty in range(-1, H // T + 1):
                for tx in range(-1, W // T + 1):
                    for k in range(10):
                        bx = tx * T + int(h2(k, tx % 1, 51) * 32)
                        by = ty * T + int(h2(k, 7, 52) * 32)
                        ln = 6 + int(h2(k, 3, 53) * 4)
                        for j in range(ln):
                            px(big, ox + bx, oy + by - j, TALL["hi"] if j > ln - 3 else TALL["base"])
                            px(big, ox + bx + 1, oy + by - j, TALL["dark"])
        layer2 = wrap_layer(blades, W, H)
        im.paste(layer2, (0, 0), layer2)
    elif kind == "med":
        for y in range(H):
            for x in range(W):
                if h2t(x, y, 41 + variant) > 0.965:
                    px(im, x, y, pal["hi"])
    return im

# ------------------------------------------------------------------ 13-tile mask engine (tile-local coords; cells are 32 aligned)
NEI = {
    "C":   (1, 1, 1, 1, 1, 1, 1, 1),
    "T":   (0, 0, 0, 1, 1, 1, 1, 1),
    "B":   (1, 1, 1, 1, 1, 0, 0, 0),
    "L":   (0, 1, 1, 0, 1, 0, 1, 1),
    "R":   (1, 1, 0, 1, 0, 1, 1, 0),
    "TL":  (0, 0, 0, 0, 1, 0, 1, 1),
    "TR":  (0, 0, 0, 1, 0, 1, 1, 0),
    "BL":  (0, 1, 1, 0, 1, 0, 0, 0),
    "BR":  (1, 1, 0, 1, 0, 0, 0, 0),
    "iTL": (0, 1, 1, 1, 1, 1, 1, 1),
    "iTR": (1, 1, 0, 1, 1, 1, 1, 1),
    "iBL": (1, 1, 1, 1, 1, 0, 1, 1),
    "iBR": (1, 1, 1, 1, 1, 1, 1, 0),
}
KINDS_13 = [("TL", 0, 0), ("T", 1, 0), ("TR", 2, 0), ("iTL", 3, 0), ("iTR", 4, 0),
            ("L", 0, 1), ("C", 1, 1), ("R", 2, 1), ("iBL", 3, 1), ("iBR", 4, 1),
            ("BL", 0, 2), ("B", 1, 2), ("BR", 2, 2)]

def sd_round_rect(u, v, l, t, r, b, rad):
    cx0, cy0, cx1, cy1 = l + rad, t + rad, r - rad, b - rad
    qx = max(cx0 - u, u - cx1, 0.0)
    qy = max(cy0 - v, v - cy1, 0.0)
    inside = (l <= u <= r) and (t <= v <= b)
    if qx > 0 or qy > 0:
        d = math.hypot(qx, qy) - rad
    else:
        d = -min(u - l, r - u, v - t, b - v) - rad if not inside else -min(u - l, r - u, v - t, b - v)
    return d  # negative inside

def wobble(gx, gy, amp=1.6):
    return amp * (0.6 * math.sin(2 * math.pi * gx / 16.0 + 1.3 * math.sin(2 * math.pi * gy / 32.0))
                  + 0.4 * math.sin(2 * math.pi * gy / 10.7 + 2.0 * math.sin(2 * math.pi * gx / 32.0)))

INNER_CORNER = {"iTL": (0, 0), "iTR": (32, 0), "iBL": (0, 32), "iBR": (32, 32)}

def feature_inside(kind, lx, ly, gx, gy, margin=6.0, rad=9.0, amp=1.6, bottom_extra=0.0):
    """True if pixel (lx,ly) of this tile belongs to the patch feature ('inside')."""
    u, v = lx + 0.5, ly + 0.5
    w = wobble(gx, gy, amp)
    if kind in INNER_CORNER:
        cx, cy = INNER_CORNER[kind]
        rad_in = margin + 4.0
        return math.hypot(u - cx, v - cy) + w > rad_in
    n = NEI[kind]
    TL, TC, TR, ML, MR, BL, BC, BR = n
    l = margin if not any((TL, ML, BL)) else -40.0
    r = 32 - margin if not any((TR, MR, BR)) else 72.0
    t = margin if not any((TL, TC, TR)) else -40.0
    b = 32 - margin - bottom_extra if not any((BL, BC, BR)) else 72.0
    d = sd_round_rect(u, v, l, t, r, b, rad)
    return d + w < 0

def build_patch_tile(kind, cell_col, cell_row, feature, base, style, seed=0):
    """feature/base are full textures in global coordinates (same size), style controls edge rendering."""
    F = np.array(feature); B = np.array(base)
    H, W = F.shape[:2]
    out = np.zeros((T, T, 4), dtype=np.uint8)
    mask = np.zeros((T, T), dtype=bool)
    ox, oy = cell_col * T, cell_row * T
    for ly in range(T):
        for lx in range(T):
            mask[ly, lx] = feature_inside(kind, lx, ly, ox + lx, oy + ly, **style.get("shape", {}))
    def near_outside(lx, ly, dist):
        for dy in range(-dist, dist + 1):
            for dx in range(-dist, dist + 1):
                x, y = lx + dx, ly + dy
                if 0 <= x < T and 0 <= y < T and not mask[y, x]:
                    return True
        return False
    def near_inside(lx, ly, dist):
        for dy in range(-dist, dist + 1):
            for dx in range(-dist, dist + 1):
                x, y = lx + dx, ly + dy
                if 0 <= x < T and 0 <= y < T and mask[y, x]:
                    return True
        return False
    for ly in range(T):
        for lx in range(T):
            gx, gy = ox + lx, oy + ly
            if mask[ly, lx]:
                out[ly, lx] = F[gy % H, gx % W]
                if style["edge"] == "grass_overhang" and near_outside(lx, ly, 1):
                    out[ly, lx] = style["rim"]
            else:
                out[ly, lx] = B[gy % H, gx % W]
                if near_inside(lx, ly, 1):
                    if style["edge"] == "grass_overhang":
                        out[ly, lx] = style["rim_out"]
                    elif style["edge"] == "dark_rim":
                        out[ly, lx] = style["rim_out"]
                elif style.get("shadow") and near_inside(lx, ly, 2) and (lx + ly) % 2 == 0:
                    out[ly, lx] = style["shadow"]
    return Image.fromarray(out, "RGBA")

# ------------------------------------------------------------------ farm props
def outlined(o):
    return add_outline(o, OUTLINE)

def make_scarecrow():
    im = Image.new("RGBA", (32, 64), TRANSP)
    dither_shadow_ellipse(im, 16, 60, 9, 3)
    o = Image.new("RGBA", (32, 64), TRANSP)
    rect(o, 14, 20, 18, 60, WOOD["base"]); vline(o, 14, 20, 60, WOOD["hi"])
    rect(o, 3, 24, 29, 28, WOOD["base"]); hline(o, 3, 29, 24, WOOD["hi"])
    # straw sticking from sleeves & collar
    for sx, sy in [(2, 25), (2, 27), (29, 25), (29, 27), (12, 20), (19, 20)]:
        px(o, sx, sy, HAY["hi"])
    # shirt (patched blue-teal) with arms along crossbar
    rect(o, 4, 22, 28, 27, (86, 118, 160, 255))
    rect(o, 10, 22, 22, 40, (86, 118, 160, 255))
    rect(o, 10, 22, 14, 40, (112, 144, 184, 255))
    rect(o, 15, 30, 19, 34, RED_CLOTH["base"])  # patch
    hline(o, 10, 22, 36, (60, 44, 40, 255))  # rope belt
    # trousers
    rect(o, 10, 40, 22, 50, (120, 92, 60, 255)); vline(o, 16, 42, 50, (84, 62, 44, 255))
    for sx in (11, 19):
        px(o, sx, 50, HAY["hi"]); px(o, sx + 1, 51, HAY["base"])
    # sack head
    fill_ellipse(o, 16, 15, 7, 7, (214, 190, 140, 255))
    fill_ellipse(o, 14, 13, 4, 4, (232, 212, 166, 255))
    px(o, 13, 15, OUTLINE); px(o, 19, 15, OUTLINE)
    hline(o, 14, 19, 18, (120, 90, 60, 255))
    # straw hat
    rect(o, 6, 10, 26, 12, HAY["dark"]); rect(o, 7, 10, 25, 11, HAY["base"])
    rect(o, 11, 4, 21, 10, HAY["base"]); hline(o, 11, 21, 4, HAY["hi"]); hline(o, 11, 21, 8, RED_CLOTH["base"])
    o = outlined(o)
    im.paste(o, (0, 0), o)
    return im

def make_hay_round():
    im = new_tile(); dither_shadow_ellipse(im, 16, 28, 11, 3)
    o = new_tile()
    fill_ellipse(o, 16, 18, 11, 10, HAY["mid"])
    fill_ellipse(o, 15, 17, 10, 9, HAY["base"])
    fill_ellipse(o, 16, 17, 6, 5, HAY["hi"])
    fill_ellipse(o, 16, 17, 3, 3, HAY["mid"])
    px(o, 16, 17, HAY["dark"])
    for a in range(0, 360, 45):
        x = 16 + int(8 * math.cos(math.radians(a))); y = 17 + int(7 * math.sin(math.radians(a)))
        px(o, x, y, HAY["dark"])
    o = outlined(o); im.paste(o, (0, 0), o); return im

def make_hay_square():
    im = new_tile(); dither_shadow_rect_local(im)
    o = new_tile()
    rect(o, 4, 9, 28, 28, HAY["base"]); rect(o, 4, 9, 28, 13, HAY["hi"])
    for y in range(14, 27, 3): hline(o, 5, 27, y, HAY["mid"])
    vline(o, 11, 9, 28, TIMBER["dark"]); vline(o, 21, 9, 28, TIMBER["dark"])
    rect(o, 4, 24, 28, 28, HAY["dark"])
    o = outlined(o); im.paste(o, (0, 0), o); return im

def dither_shadow_rect_local(im):
    dither_shadow_ellipse(im, 16, 28, 13, 3)

def make_hay_stack():
    im = Image.new("RGBA", (64, 32), TRANSP)
    dither_shadow_ellipse(im, 32, 29, 28, 3)
    o = Image.new("RGBA", (64, 32), TRANSP)
    # two bales side by side + one on top
    for (x0, y0) in [(3, 15), (32, 15), (18, 3)]:
        rect(o, x0, y0, x0 + 29, y0 + 14, HAY["base"])
        rect(o, x0, y0, x0 + 29, y0 + 3, HAY["hi"])
        for y in range(y0 + 4, y0 + 12, 3): hline(o, x0 + 1, x0 + 28, y, HAY["mid"])
        vline(o, x0 + 8, y0, y0 + 14, TIMBER["dark"]); vline(o, x0 + 20, y0, y0 + 14, TIMBER["dark"])
        rect(o, x0, y0 + 11, x0 + 29, y0 + 14, HAY["dark"])
    o = outlined(o); im.paste(o, (0, 0), o); return im

def make_rail_fence(kind):
    im = new_tile(); f = new_tile()
    def post(x, y0=7, y1=28):
        rect(f, x, y0, x + 4, y1, WOOD["base"]); vline(f, x, y0, y1, WOOD["hi"]); vline(f, x + 3, y0, y1, WOOD["dark"])
        hline(f, x, x + 4, y0, WOOD["hi"])
    def hrails(x0, x1):
        for (ya, yb) in [(11, 14), (19, 22)]:
            rect(f, x0, ya, x1, yb, WOOD["base"]); hline(f, x0, x1, ya, WOOD["hi"]); hline(f, x0, x1, yb - 1, WOOD["dark"])
    def vrails(y0, y1):
        for (xa, xb) in [(12, 15), (18, 21)]:
            rect(f, xa, y0, xb, y1, WOOD["mid"]); vline(f, xa, y0, y1, WOOD["hi"])
    if kind == "post": post(14)
    elif kind == "HL": hrails(16, 32); post(13)
    elif kind == "HM": hrails(0, 32); post(14, 8, 28)
    elif kind == "HR": hrails(0, 16); post(15)
    elif kind == "VT": vrails(9, 32); post(14, 7, 16)
    elif kind == "VM": vrails(0, 32); post(14, 10, 20)
    elif kind == "VB": vrails(0, 24); post(14, 14, 28)
    elif kind == "TL": hrails(15, 32); vrails(10, 32); post(13, 7, 28)
    elif kind == "TR": hrails(0, 17); vrails(10, 32); post(15, 7, 28)
    elif kind == "BL": hrails(15, 32); vrails(0, 22); post(13, 7, 28)
    elif kind == "BR": hrails(0, 17); vrails(0, 22); post(15, 7, 28)
    elif kind == "gate_closed":
        hrails(4, 28); post(1); post(27)
        for k in range(24):
            y = 22 - k * 10 // 24
            px(f, 4 + k, y, WOOD["mid"]); px(f, 4 + k, y + 1, WOOD["hi"])
    elif kind == "gate_open":
        post(1); post(27)
    f = outlined(f); im.paste(f, (0, 0), f); return im

def make_crop_row(kind):
    im = new_tile(); o = new_tile()
    # soil mound strip
    rect(o, 1, 17, 31, 27, SOIL["base"]); hline(o, 1, 31, 17, SOIL["hi"]); rect(o, 1, 24, 31, 27, SOIL["dark"])
    if kind == "pumpkin":
        for (cx, cy) in [(8, 16), (22, 18)]:
            fill_ellipse(o, cx, cy, 6, 5, PUMPKIN["dark"])
            fill_ellipse(o, cx, cy, 5, 4, PUMPKIN["base"])
            vline(o, cx, cy - 4, cy + 4, PUMPKIN["dark"]); vline(o, cx - 3, cy - 3, cy + 3, PUMPKIN["hi"])
            rect(o, cx, cy - 6, cx + 2, cy - 4, LEAF["dark"])
        for (lx, ly) in [(14, 13), (28, 14), (3, 13)]:
            fill_ellipse(o, lx, ly, 3, 2, LEAF["base"]); px(o, lx, ly, LEAF["hi"])
    else:
        for cx in (6, 15, 24):
            fill_ellipse(o, cx, 10, 4, 5, LEAF["base"]); fill_ellipse(o, cx - 1, 8, 2, 3, LEAF["hi"])
            fill_ellipse(o, cx, 19, 3, 3, (226, 214, 206, 255)); fill_ellipse(o, cx - 1, 18, 2, 2, (246, 240, 232, 255))
            px(o, cx + 1, 20, (170, 120, 150, 255))
    o = outlined(o); im.paste(o, (0, 0), o); return im

def make_grain_cart():
    im = Image.new("RGBA", (64, 32), TRANSP)
    dither_shadow_ellipse(im, 32, 29, 26, 3)
    o = Image.new("RGBA", (64, 32), TRANSP)
    rect(o, 2, 18, 14, 21, WOOD["hi"])  # handle shafts
    rect(o, 12, 8, 58, 24, WOOD["base"])
    for x in range(13, 58, 5): vline(o, x, 9, 23, WOOD["dark"])
    hline(o, 12, 58, 8, WOOD["hi"])
    # grain heaped in the cart
    fill_ellipse(o, 35, 9, 20, 5, WHEAT["mid"]); fill_ellipse(o, 34, 8, 18, 4, WHEAT["base"]); fill_ellipse(o, 30, 7, 10, 2, WHEAT["hi"])
    # wheels
    for wx in (20, 50):
        fill_ellipse(o, wx, 23, 6, 6, WOOD["dark"]); fill_ellipse(o, wx, 23, 4, 4, WOOD["base"])
        px(o, wx, 23, IRON_DARK := (56, 60, 74, 255))
    o = outlined(o); im.paste(o, (0, 0), o); return im

def make_trough():
    im = Image.new("RGBA", (64, 32), TRANSP)
    dither_shadow_ellipse(im, 32, 28, 26, 3)
    o = Image.new("RGBA", (64, 32), TRANSP)
    rect(o, 4, 9, 60, 26, WOOD["base"]); hline(o, 4, 60, 9, WOOD["hi"])
    rect(o, 7, 11, 57, 19, (54, 134, 192, 255)); hline(o, 9, 30, 13, (124, 206, 242, 255)); hline(o, 36, 52, 16, (74, 162, 214, 255))
    for x in range(6, 60, 9): vline(o, x, 19, 26, WOOD["dark"])
    rect(o, 6, 26, 11, 29, WOOD["dark"]); rect(o, 53, 26, 58, 29, WOOD["dark"])
    o = outlined(o); im.paste(o, (0, 0), o); return im

def make_tall_overlay():
    """Transparent foreground blade tufts for waist-deep wading in tall grass."""
    im = new_tile()
    for (bx, base_y, h, lean) in [(3, 31, 12, -1), (8, 30, 16, 0), (13, 31, 13, 1), (18, 30, 17, -1), (23, 31, 14, 0), (28, 30, 15, 1)]:
        for k in range(h):
            y = base_y - k
            x = bx + (lean * k) // 6
            col = TALL["hi"] if k > h - 4 else (TALL["base"] if k > 3 else TALL["mid"])
            px(im, x, y, col)
            if k < h - 3: px(im, x + 1, y, TALL["dark"])
    return im


def wheat_bottom_stem_tile(kind, cell_col, cell_row, wheat_tex, base_grass):
    """Bottom-facing wheat edge: golden heads above, vertical straw stems, strip of soil at the foot."""
    style_shape = {"margin": 4.0, "rad": 7.0, "amp": 1.4}
    t = build_patch_tile(kind, cell_col, cell_row, wheat_tex, base_grass, {"edge": "grass_overhang", "rim": WHEAT["hi"], "rim_out": WHEAT["deep"], "shadow": GRASS["dark"], "shape": style_shape})
    ox, oy = cell_col * T, cell_row * T
    mask = [[feature_inside(kind, x, y, ox + x, oy + y, **style_shape) for x in range(T)] for y in range(T)]
    for x in range(T):
        ys = [y for y in range(T) if mask[y][x]]
        if not ys:
            continue
        yb = max(ys)
        if yb >= T - 1:
            continue
        top = max(0, yb - 9)
        for y in range(top, yb + 1):
            gx = ox + x
            if y >= yb - 2:
                c = SOIL["base"] if (y < yb or gx % 3) else SOIL["dark"]
            else:
                col = gx % 4
                if col == 0:
                    c = WHEAT["stem"] if (y + gx) % 7 else WHEAT["hi"]
                elif col == 1:
                    c = WHEAT["dark"]
                else:
                    c = WHEAT["mid"] if y % 5 else WHEAT["dark"]
            px(t, x, y, c)
        # dark outline along the foot where it meets grass
        px(t, x, yb, WHEAT["deep"])
    return t

# ------------------------------------------------------------------ sheet assembly
GRASS_OVER = {"edge": "grass_overhang"}

def paste_patch_set(sheet, c0, r0, feature, base, style):
    for kind, dc, dr in KINDS_13:
        t = build_patch_tile(kind, c0 + dc, r0 + dr, feature, base, style)
        paste_tile_opaque(sheet, t, c0 + dc, r0 + dr)

def build():
    cols, rows = 16, 11
    sheet = Image.new("RGBA", (cols * T, rows * T), TRANSP)
    grass = [make_grass(i) for i in range(4)]
    for i, g in enumerate(grass): paste_tile_opaque(sheet, g, i, 0)
    for i in range(3): paste_tile_opaque(sheet, make_moss(i), 4 + i, 0)
    for i in range(2): paste_tile_opaque(sheet, make_stubble(i), 7 + i, 0)
    for i in range(3): paste_tile_opaque(sheet, make_soil(i), 9 + i, 0)

    # big periodic textures (160x96 = 5x3 cells) for patch sets
    big_grass = Image.new("RGBA", (5 * T, 3 * T))
    for r in range(3):
        for c in range(5): big_grass.paste(grass[0], (c * T, r * T))
    def tiled(img):
        b = Image.new("RGBA", (5 * T, 3 * T))
        for r in range(3):
            for c in range(5): b.paste(img, (c * T, r * T))
        return b

    moss_over_grass = {"edge": "dark_rim", "rim_out": MOSS["deep"], "shape": {"margin": 6.0, "rad": 9.0, "amp": 1.8}}
    soil_over_grass = {"edge": "dark_rim", "rim_out": SOIL["deep"], "shape": {"margin": 5.0, "rad": 7.0, "amp": 1.2}}
    med_style = {"edge": "grass_overhang", "rim": MED["hi"], "rim_out": MED["dark"], "shape": {"margin": 5.0, "rad": 9.0, "amp": 2.0}}
    tall_style = {"edge": "grass_overhang", "rim": TALL["hi"], "rim_out": TALL["deep"], "shadow": GRASS["dark"], "shape": {"margin": 5.0, "rad": 9.0, "amp": 2.2}}
    wheat_style = {"edge": "grass_overhang", "rim": WHEAT["hi"], "rim_out": WHEAT["deep"], "shadow": GRASS["dark"], "shape": {"margin": 4.0, "rad": 7.0, "amp": 1.4}}

    paste_patch_set(sheet, 0, 1, tiled(make_moss(0)), big_grass, moss_over_grass)
    paste_patch_set(sheet, 5, 1, tiled(make_soil(0)), big_grass, soil_over_grass)
    paste_patch_set(sheet, 10, 1, foliage_texture("med", 0, 5 * T, 3 * T), big_grass, med_style)
    paste_patch_set(sheet, 0, 4, foliage_texture("tall", 0, 5 * T, 3 * T), big_grass, tall_style)
    paste_patch_set(sheet, 5, 4, foliage_texture("wheat", 0, 5 * T, 3 * T), big_grass, wheat_style)
    # extra center variants
    for i, v in enumerate([1, 2]):
        paste_tile_opaque(sheet, foliage_texture("med", v), 10 + i, 4)
    for i, v in enumerate([1, 2]):
        paste_tile_opaque(sheet, foliage_texture("tall", v), 12 + i, 4)
    for i, v in enumerate([1, 2]):
        paste_tile_opaque(sheet, foliage_texture("wheat", v), 14 + i, 4)
    paste_tile(sheet, make_tall_overlay(), 10, 5)
    # wheat bottom stem-and-soil edge variant: wheat over soil-ish base + stems band
    # farm props
    sc = make_scarecrow(); sheet.paste(sc, (15 * T, 0), sc)
    paste_tile(sheet, make_hay_round(), 10, 6)
    paste_tile(sheet, make_hay_square(), 11, 6)
    hs = make_hay_stack(); sheet.paste(hs, (12 * T, 6 * T), hs)
    paste_tile(sheet, make_crop_row("pumpkin"), 14, 6)
    paste_tile(sheet, make_crop_row("turnip"), 15, 6)
    fence = ["post", "HL", "HM", "HR", "VT", "VM", "VB", "TL", "TR", "BL", "BR", "gate_closed", "gate_open"]
    for i, k in enumerate(fence): paste_tile(sheet, make_rail_fence(k), i, 7)
    gc = make_grain_cart(); sheet.paste(gc, (13 * T, 7 * T), gc)
    tr = make_trough(); sheet.paste(tr, (0, 8 * T), tr)

    # wheat bottom stem-and-soil edge variants (BL, B, BR) at row 9, cols 2-4
    wt = foliage_texture("wheat", 0, 5 * T, 3 * T)
    for i, (kind, dc) in enumerate([("BL", 0), ("B", 1), ("BR", 2)]):
        paste_tile_opaque(sheet, wheat_bottom_stem_tile(kind, 5 + dc, 6, wt, big_grass), 2 + i, 9)
    # wheat over tilled soil bottoms (B) at (5, 9)
    ws = foliage_texture("wheat", 0, 5 * T, 3 * T)
    paste_tile_opaque(sheet, wheat_bottom_stem_tile("B", 6, 6, ws, tiled(make_soil(0))), 5, 9)

    sheet = enforce_hard_alpha(sheet)
    sheet.save("/workspace/qualia_out/tilesets/fantasy_outdoors/final/outdoor_grass_fields.png")
    bg = Image.new("RGBA", sheet.size, (40, 36, 52, 255)); bg.paste(sheet, (0, 0), sheet)
    bg.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("/tmp/gf2x.png")
    print("ok", sheet.size)

if __name__ == "__main__":
    build()
