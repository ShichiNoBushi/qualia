"""Generate final/outdoor_waterways.png (512x384, 16x12 tiles of 32x32)."""
import math
import numpy as np
from PIL import Image
from outdoor_palette import (
    T, OUTLINE, TRANSP, GRASS, DIRT, WOOD, TIMBER, STONE, LEAF, MOSS, CLIFF, SAND, WATER, DEEP_LAKE, SHALLOW,
    h2, h2t, new_tile, px, rect, hline, vline, fill_ellipse, add_outline, enforce_hard_alpha, paste_tile, paste_tile_opaque,
    dither_shadow_ellipse,
)
from build_outdoor_grass_fields import wrap_layer, feature_inside, NEI, KINDS_13, make_grass

def tiled(img, cols=5, rows=3):
    b = Image.new("RGBA", (cols * T, rows * T))
    for r in range(rows):
        for c in range(cols):
            b.paste(img, (c * T, r * T))
    return b

# ------------------------------------------------------------------ water textures (periodic, animated)
def make_lake(pal, frame=0, W=T, H=T, ripples=7):
    im = Image.new("RGBA", (W, H), pal["base"])
    def draw(big, ox, oy):
        for ty in range(-1, H // T + 1):
            for tx in range(-1, W // T + 1):
                for k in range(ripples):
                    rx = tx * T + int(h2(k, 1, 201) * 32)
                    ry = ty * T + int(h2(k, 2, 202) * 32)
                    ln = 4 + int(h2(k, 3, 203) * 4)
                    drift = frame * 2 + (k % 3) * (frame)
                    X, Y = ox + rx + drift, oy + ry + (1 if (frame == 2 and k % 2) else 0)
                    for j in range(ln):
                        px(big, X + j, Y, pal["hi"] if j in (1, ln - 2) or ln < 5 else pal["mid"])
                    for j in range(1, ln - 1):
                        px(big, X + j, Y + 1, pal["dark"])
                # small sparkle
                for k in range(3):
                    sx = tx * T + int(h2(k, frame, 204) * 32)
                    sy = ty * T + int(h2(frame, k, 205) * 32)
                    px(big, sx, sy, pal["mid"])
    layer = wrap_layer(draw, W, H)
    im.paste(layer, (0, 0), layer)
    return im

def make_sand(variant=0):
    im = new_tile(bg=SAND["base"])
    for y in range(T):
        for x in range(T):
            r = h2t(x, y, 210 + variant)
            if r > 0.94: px(im, x, y, SAND["hi"])
            elif r < 0.06: px(im, x, y, SAND["mid"])
    pebbles = {0: [(7, 9), (22, 21)], 1: [(14, 5), (26, 17), (5, 25)], 2: [(10, 18), (20, 27)]}[variant]
    for (x, y) in pebbles:
        px(im, x, y, SAND["dark"]); px(im, x + 1, y, SAND["mid"]); px(im, x, y - 1, SAND["hi"])
    return im

# ------------------------------------------------------------------ generic 13-tile transition compositor
def transition_tile(kind, cell_col, cell_row, feature, base, rim_in=None, rim_out=None, shadow=None,
                    shape=None, transparent_outside=False, foam=None):
    """feature = inside texture (global coords), base = outside texture. Optional foam band on the outside."""
    F = np.array(feature); B = np.array(base) if base is not None else None
    H, W = F.shape[:2]
    out = np.zeros((T, T, 4), dtype=np.uint8)
    ox, oy = cell_col * T, cell_row * T
    shape = shape or {}
    mask = np.zeros((T, T), dtype=bool)
    for ly in range(T):
        for lx in range(T):
            mask[ly, lx] = feature_inside(kind, lx, ly, ox + lx, oy + ly, **shape)
    def near(lx, ly, dist, want_inside):
        for dy in range(-dist, dist + 1):
            for dx in range(-dist, dist + 1):
                if dx * dx + dy * dy > dist * dist + 1:
                    continue
                x, y = lx + dx, ly + dy
                if 0 <= x < T and 0 <= y < T:
                    v = mask[y, x]
                else:
                    v = feature_inside(kind, x, y, ox + x, oy + y, **shape)
                if v == want_inside:
                    return True
        return False
    for ly in range(T):
        for lx in range(T):
            gx, gy = ox + lx, oy + ly
            if mask[ly, lx]:
                out[ly, lx] = F[gy % H, gx % W]
                if rim_in is not None and near(lx, ly, 1, False):
                    out[ly, lx] = rim_in
            else:
                if transparent_outside:
                    out[ly, lx] = (0, 0, 0, 0)
                    if rim_out is not None and near(lx, ly, 1, True):
                        out[ly, lx] = rim_out
                    continue
                out[ly, lx] = B[gy % H, gx % W]
                if foam is not None and near(lx, ly, 2, True):
                    if not near(lx, ly, 1, True) or True:
                        out[ly, lx] = foam if (near(lx, ly, 1, True) or (lx + ly + gx // 3) % 3 != 0) else out[ly, lx]
                elif rim_out is not None and near(lx, ly, 1, True):
                    out[ly, lx] = rim_out
                elif shadow is not None and near(lx, ly, 3, True) and (lx + ly) % 2 == 0:
                    out[ly, lx] = shadow
    return Image.fromarray(out, "RGBA")

def paste_set(sheet, c0, r0, feature, base, **kw):
    for kind, dc, dr in KINDS_13:
        t = transition_tile(kind, c0 + dc, r0 + dr, feature, base, **kw)
        if kw.get("transparent_outside"):
            paste_tile(sheet, t, c0 + dc, r0 + dr)
        else:
            paste_tile_opaque(sheet, t, c0 + dc, r0 + dr)

# ------------------------------------------------------------------ rivers
def river_mask(kind, lx, ly, gx, gy, half):
    """Channel mask for river pieces. kind: H, V, bends, T junctions, mouths, cross."""
    u, v = lx + 0.5, ly + 0.5
    w = 0.7 * math.sin(2 * math.pi * gx / 16.0) + 0.6 * math.sin(2 * math.pi * gy / 16.0)
    cx = cy = 16.0
    if kind == "H":
        return abs(v - cy + w) < half
    if kind == "V":
        return abs(u - cx + w) < half
    if kind == "cross":
        return abs(v - cy + w) < half or abs(u - cx + w) < half
    if kind.startswith("T"):
        d = kind[1]
        inband_h = abs(v - cy + w) < half
        inband_v = abs(u - cx + w) < half
        if d == "N":  # opens to N, E, W
            return inband_h or (inband_v and v < cy)
        if d == "S":
            return inband_h or (inband_v and v > cy)
        if d == "E":
            return inband_v or (inband_h and u > cx)
        if d == "W":
            return inband_v or (inband_h and u < cx)
    if kind.startswith("bend"):
        # bendXY: channel enters from sides X and Y. Quarter circle centred on the corner where the two sides meet.
        sides = kind[4:]
        ccx = 0.0 if "L" in sides else 32.0
        ccy = 0.0 if "T" in sides else 32.0
        d = math.hypot(u - ccx, v - ccy)
        return abs(d - 16.0 + w) < half
    return False

MOUTH_FLARE = 7.0

def mouth_mask(direction, lx, ly, gx, gy, half):
    """River flowing into a lake: channel enters from the opposite side and flares open at the lake side."""
    u, v = lx + 0.5, ly + 0.5
    w = 0.8 * math.sin(2 * math.pi * gx / 16.0)
    # parameter t: 0 at river entry side, 1 at lake side
    if direction == "N":   # lake to the north, river enters from south
        t = 1 - v / 32.0; lat = u - 16
    elif direction == "S":
        t = v / 32.0; lat = u - 16
    elif direction == "E":
        t = u / 32.0; lat = v - 16
    else:
        t = 1 - u / 32.0; lat = v - 16
    hw = half + MOUTH_FLARE * (max(0.0, t) ** 2.2)
    if t > 0.97:
        return True
    return abs(lat + w) < hw

def render_channel(mask_fn, water, bank_rim, bank_dark, foam_bits=False, flow="H", frame=0):
    im = new_tile()
    m = np.zeros((T, T), dtype=bool)
    for y in range(T):
        for x in range(T):
            m[y, x] = mask_fn(x, y)
    W = np.array(water)
    def near_out(x, y, d):
        for dy in range(-d, d + 1):
            for dx in range(-d, d + 1):
                xx, yy = x + dx, y + dy
                if 0 <= xx < T and 0 <= yy < T:
                    if not m[yy, xx]:
                        return True
                else:
                    # outside tile: banks continue if channel doesn't reach border; check via mask_fn on extended coords
                    if not mask_fn(xx, yy):
                        return True
        return False
    for y in range(T):
        for x in range(T):
            if m[y, x]:
                c = tuple(int(q) for q in W[y % W.shape[0], x % W.shape[1]])
                if near_out(x, y, 1):
                    c = bank_dark
                elif near_out(x, y, 2):
                    c = bank_rim
                if foam_bits and not near_out(x, y, 2) and h2(x, y, 220 + frame) > 0.86:
                    c = WATER["foam"]
                px(im, x, y, c)
    return im

# ------------------------------------------------------------------ props
def finish(o, shadow=None):
    o = add_outline(o, OUTLINE)
    if shadow:
        im = Image.new("RGBA", o.size, TRANSP)
        dither_shadow_ellipse(im, *shadow)
        im.paste(o, (0, 0), o)
        return im
    return o

def planks_h(o, x0, x1, y0, y1):
    rect(o, x0, y0, x1, y1, WOOD["base"])
    for x in range(x0, x1, 5):
        vline(o, x, y0, y1, WOOD["dark"])
        if x + 1 < x1: vline(o, x + 1, y0 + 1, y1 - 1, WOOD["hi"])
    hline(o, x0, x1, y0, WOOD["hi"]); hline(o, x0, x1, y1 - 1, WOOD["dark"])

def planks_v(o, y0, y1, x0, x1):
    rect(o, x0, y0, x1, y1, WOOD["base"])
    for y in range(y0, y1, 5):
        hline(o, x0, x1, y, WOOD["dark"])
        if y + 1 < y1: hline(o, x0 + 1, x1 - 1, y + 1, WOOD["hi"])
    vline(o, x0, y0, y1, WOOD["hi"]); vline(o, x1 - 1, y0, y1, WOOD["dark"])

def post(o, x, y, h=8):
    rect(o, x, y, x + 4, y + h, TIMBER["base"]); vline(o, x, y, y + h, WOOD["hi"]); hline(o, x, x + 4, y, WOOD["hi"])

def make_pier(kind):
    """Horizontal pier pieces: anchor (shore, left), mid, end (right, mooring posts)."""
    o = new_tile()
    if kind == "H_anchor":
        planks_h(o, 4, 32, 9, 24); post(o, 3, 5, 22)
    elif kind == "H_mid":
        planks_h(o, 0, 32, 9, 24)
    elif kind == "H_end":
        planks_h(o, 0, 28, 9, 24); post(o, 26, 4, 12); post(o, 26, 20, 10)
    elif kind == "V_anchor":
        planks_v(o, 4, 32, 9, 24); post(o, 4, 3, 6); post(o, 24, 3, 6)
    elif kind == "V_mid":
        planks_v(o, 0, 32, 9, 24)
    elif kind == "V_end":
        planks_v(o, 0, 28, 9, 24); post(o, 4, 25, 7); post(o, 24, 25, 7)
    return finish(o)

def make_bridge(kind):
    o = new_tile()
    if kind in ("H_L", "H_M", "H_R"):
        x0 = 0 if kind != "H_L" else 2
        x1 = 32 if kind != "H_R" else 30
        # log deck
        rect(o, x0, 6, x1, 26, WOOD["mid"])
        for y in range(7, 26, 4):
            hline(o, x0, x1, y, WOOD["base"]); hline(o, x0, x1, y + 2, WOOD["dark"])
        # rails top and bottom
        rect(o, x0, 3, x1, 7, TIMBER["base"]); hline(o, x0, x1, 3, WOOD["hi"])
        rect(o, x0, 25, x1, 29, TIMBER["base"]); hline(o, x0, x1, 25, WOOD["hi"]); hline(o, x0, x1, 28, TIMBER["dark"])
        if kind == "H_L": post(o, 2, 1, 30)
        if kind == "H_R": post(o, 26, 1, 30)
    else:
        y0 = 0 if kind != "V_T" else 2
        y1 = 32 if kind != "V_B" else 30
        rect(o, 6, y0, 26, y1, WOOD["mid"])
        for x in range(7, 26, 4):
            vline(o, x, y0, y1, WOOD["base"]); vline(o, x + 2, y0, y1, WOOD["dark"])
        rect(o, 3, y0, 7, y1, TIMBER["base"]); vline(o, 3, y0, y1, WOOD["hi"])
        rect(o, 25, y0, 29, y1, TIMBER["base"]); vline(o, 25, y0, y1, WOOD["hi"]); vline(o, 28, y0, y1, TIMBER["dark"])
        if kind == "V_T": post(o, 1, 2, 6); post(o, 27, 2, 6)
        if kind == "V_B": post(o, 1, 25, 6); post(o, 27, 25, 6)
    return finish(o)

def make_ford(orient, variant=0):
    im = new_tile(); o = new_tile()
    if orient == "H":
        spots = [(6, 12), (16, 20), (26, 12)] if variant == 0 else [(6, 20), (16, 12), (26, 20)]
    else:
        spots = [(12, 6), (20, 16), (12, 26)] if variant == 0 else [(20, 6), (12, 16), (20, 26)]
    for (cx, cy) in spots:
        fill_ellipse(o, cx, cy + 1, 5, 4, STONE["dark"])
        fill_ellipse(o, cx, cy, 5, 4, STONE["mid"])
        fill_ellipse(o, cx - 1, cy - 1, 3, 2, STONE["hi"])
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def make_reeds(flower=True):
    im = new_tile()
    for (bx, h, lean) in [(6, 18, -1), (11, 24, 0), (16, 20, 1), (21, 26, 0), (26, 17, 1)]:
        for k in range(h):
            x = bx + (lean * k) // 8
            y = 29 - k
            px(im, x, y, LEAF["base"] if k < h - 3 else LEAF["hi"])
            px(im, x + 1, y, LEAF["dark"])
        if flower and h > 20:
            x = bx + (lean * h) // 8
            rect(im, x - 1, 29 - h - 5, x + 2, 29 - h + 1, TIMBER["base"])
            px(im, x, 29 - h - 5, WOOD["hi"])
    # water ripple base
    for x in range(3, 30, 6):
        hline(im, x, x + 3, 30, SHALLOW["hi"])
    return add_outline(im)

def make_lily(lotus=False):
    im = new_tile()
    pads = [(11, 12, 7), (22, 21, 6)] if not lotus else [(16, 17, 9)]
    for (cx, cy, r) in pads:
        fill_ellipse(im, cx, cy + 1, r, r * 0.7, LEAF["dark"])
        fill_ellipse(im, cx, cy, r, r * 0.7, LEAF["mid"])
        fill_ellipse(im, cx - 1, cy - 1, r - 2, r * 0.5, LEAF["base"])
        # notch
        for k in range(r):
            px(im, cx + k, cy - k // 3, SHALLOW["base"] if lotus else (0, 0, 0, 0))
    if lotus:
        cx, cy = 15, 14
        for (dx, dy) in [(-3, 0), (3, 0), (0, -2), (-2, 2), (2, 2)]:
            fill_ellipse(im, cx + dx, cy + dy, 2, 2, (240, 170, 200, 255))
        fill_ellipse(im, cx, cy, 2, 2, (252, 220, 232, 255)); px(im, cx, cy, (250, 220, 110, 255))
    return add_outline(im)

def make_driftwood():
    im = new_tile(); o = new_tile()
    for k in range(20):
        x = 6 + k; y = 18 - k // 4
        px(o, x, y, WOOD["base"]); px(o, x, y + 1, WOOD["dark"]); px(o, x, y - 1, WOOD["hi"])
    rect(o, 14, 10, 17, 15, WOOD["mid"])
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def make_river_boulder():
    im = new_tile(); o = new_tile()
    fill_ellipse(o, 16, 18, 10, 8, STONE["dark"])
    fill_ellipse(o, 16, 16, 10, 8, STONE["mid"])
    fill_ellipse(o, 14, 14, 6, 4, STONE["base"])
    fill_ellipse(o, 13, 13, 3, 2, STONE["hi"])
    for x in range(5, 28):
        if h2(x, 1, 230) > 0.4: px(o, x, 25, WATER["foam"])
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def make_rowboat():
    im = Image.new("RGBA", (64, 32), TRANSP); o = Image.new("RGBA", (64, 32), TRANSP)
    # hull
    for y in range(8, 26):
        t = (y - 8) / 18.0
        inset = int(10 * (t ** 2)) if y > 14 else int(4 * ((14 - y) / 6.0) ** 2)
        rect(o, 4 + inset, y, 60 - inset, y + 1, WOOD["base"] if y < 20 else WOOD["mid"])
    for y in range(8, 23):
        t = (y - 8) / 18.0
        inset = int(10 * (t ** 2)) if y > 14 else int(4 * ((14 - y) / 6.0) ** 2)
        px(o, 4 + inset, y, WOOD["hi"])
    # interior
    for y in range(10, 21):
        t = (y - 8) / 18.0
        inset = int(10 * (t ** 2)) if y > 14 else int(4 * ((14 - y) / 6.0) ** 2)
        rect(o, 8 + inset, y, 56 - inset, y + 1, TIMBER["dark"])
    rect(o, 18, 12, 22, 20, WOOD["base"]); rect(o, 40, 12, 44, 20, WOOD["base"])  # seats
    # oar
    for k in range(22):
        px(o, 22 + k, 22 - k // 3, WOOD["hi"])
    o = add_outline(o); im.paste(o, (0, 0), o)
    for x in range(6, 58, 7):
        hline(im, x, x + 3, 27, SHALLOW["hi"])
    return im

# ------------------------------------------------------------------ waterfalls
def waterfall_column(width_tiles, part, frame=0):
    W = width_tiles * T
    im = Image.new("RGBA", (W, T), TRANSP)
    if part == "crest":
        # rocky lip across top, water pouring over
        for y in range(T):
            for x in range(W):
                if y < 8:
                    c = CLIFF["base"]
                    if h2(x // 3, y // 2, 240) > 0.75: c = CLIFF["mid"]
                    if y == 0: c = MOSS["base"] if h2(x, 0, 241) > 0.5 else GRASS["dark"]
                elif y < 11:
                    c = CLIFF["dark"]
                else:
                    c = WATER["mid"]
                px(im, x, y, c)
        for x in range(W):
            if (x + frame * 2) % 6 < 3 and x > 1 and x < W - 2:
                vline(im, x, 11, 32, WATER["hi"])
            if (x + frame) % 9 == 0:
                vline(im, x, 14, 32, WATER["foam"])
        # side rocks
        rect(im, 0, 6, 3, 32, CLIFF["mid"]); rect(im, W - 3, 6, W, 32, CLIFF["dark"])
        vline(im, 0, 0, 32, OUTLINE); vline(im, W - 1, 0, 32, OUTLINE)
        hline(im, 0, W, 0, OUTLINE)
    elif part == "fall":
        for y in range(T):
            for x in range(W):
                px(im, x, y, WATER["mid"])
        for x in range(W):
            ph = (x * 7) % 11
            if (x + frame) % 5 < 2 and 2 < x < W - 3:
                vline(im, x, 0, 32, WATER["hi"])
            if (x + frame * 3) % 8 == 0 and 2 < x < W - 3:
                for y in range(T):
                    if (y + ph + frame * 4) % 12 < 6:
                        px(im, x, y, WATER["foam"])
        rect(im, 0, 0, 3, 32, CLIFF["mid"]); rect(im, W - 3, 0, W, 32, CLIFF["dark"])
        vline(im, 0, 0, 32, OUTLINE); vline(im, W - 1, 0, 32, OUTLINE)
    else:  # splash basin
        for y in range(T):
            for x in range(W):
                px(im, x, y, SHALLOW["base"])
        for y in range(T):
            for x in range(W):
                if h2t(x % T, y, 250) > 0.93: px(im, x, y, SHALLOW["hi"])
        # foam burst
        for y in range(0, 16):
            for x in range(W):
                d = abs(x - W / 2) / (W / 2)
                if y < 12 - d * 6 and h2(x, y, 251 + frame) > 0.25 + d * 0.3:
                    px(im, x, y, WATER["foam"] if h2(x, y, 253) > 0.3 else SHALLOW["hi"])
        for k in range(W // 4):
            sx = int(h2(k, frame, 254) * W); sy = 16 + int(h2(frame, k, 255) * 12)
            px(im, sx, sy, WATER["foam"])
        rect(im, 0, 0, 3, 10, CLIFF["mid"]); rect(im, W - 3, 0, W, 10, CLIFF["dark"])
        vline(im, 0, 0, 10, OUTLINE); vline(im, W - 1, 0, 10, OUTLINE)
    return im

# ------------------------------------------------------------------ build
def g_inside(kind, gx, gy, shape):
    return feature_inside(kind, gx % T, gy % T, gx, gy, **shape)

def swap_set_tile(kind, cell_col, cell_row, inside_tex, outside_tex, inside_rim, out_band, out_foam, shape):
    """Feature (inside the 13-tile shape) = inside_tex. Used with water as the feature."""
    A = np.array(inside_tex); B = np.array(outside_tex)
    H, W = A.shape[:2]
    ox, oy = cell_col * T, cell_row * T
    out = np.zeros((T, T, 4), dtype=np.uint8)
    def dist_to_outside(gx, gy, maxd=4):
        for d in range(1, maxd + 1):
            for dy in range(-d, d + 1):
                for dx in range(-d, d + 1):
                    if max(abs(dx), abs(dy)) != d:
                        continue
                    if not g_inside(kind, gx + dx, gy + dy, shape):
                        return d
        return maxd + 1
    def dist_to_inside(gx, gy, maxd=4):
        for d in range(1, maxd + 1):
            for dy in range(-d, d + 1):
                for dx in range(-d, d + 1):
                    if max(abs(dx), abs(dy)) != d:
                        continue
                    if g_inside(kind, gx + dx, gy + dy, shape):
                        return d
        return maxd + 1
    for ly in range(T):
        for lx in range(T):
            gx, gy = ox + lx, oy + ly
            if g_inside(kind, gx, gy, shape):
                c = tuple(int(v) for v in A[gy % H, gx % W])
                if inside_rim is not None and dist_to_outside(gx, gy, 1) == 1:
                    c = inside_rim
                out[ly, lx] = c
            else:
                c = tuple(int(v) for v in B[gy % H, gx % W])
                d = dist_to_inside(gx, gy, 3)
                if out_foam is not None:
                    if d == 1:
                        c = out_foam
                    elif d == 2 and h2(gx // 2, gy // 2, 270) > 0.45:
                        c = out_foam
                    elif out_band is not None and d <= 3:
                        c = out_band
                elif out_band is not None and d == 1:
                    c = out_band
                out[ly, lx] = c
    return Image.fromarray(out, "RGBA")

def paste_shore_set(sheet, c0, r0, water, land, inside_rim, band, foam, shape):
    for kind, dc, dr in KINDS_13:
        t = swap_set_tile(kind, c0 + dc, r0 + dr, water, land, inside_rim, band, foam, shape)
        paste_tile_opaque(sheet, t, c0 + dc, r0 + dr)

# ------------------------------------------------------------------ 2-tile-wide river (pieces are 2x2 blocks)
WIDE = 23.0

def wide_mask(kind, X, Y, half=WIDE):
    """X,Y in block coords 0..64. Channel half-width WIDE so the river spans 2 tiles incl. banks."""
    w = 1.0 * math.sin(2 * math.pi * X / 16.0) + 0.8 * math.sin(2 * math.pi * Y / 21.0)
    c = 32.0
    if kind == "H":
        return abs(Y - c + w) < half
    if kind == "V":
        return abs(X - c + w) < half
    if kind == "cross":
        return abs(Y - c + w) < half or abs(X - c + w) < half
    if kind.startswith("T"):
        d = kind[1]
        ih = abs(Y - c + w) < half
        iv = abs(X - c + w) < half
        if d == "N": return ih or (iv and Y < c)
        if d == "S": return ih or (iv and Y > c)
        if d == "E": return iv or (ih and X > c)
        if d == "W": return iv or (ih and X < c)
    if kind.startswith("bend"):
        sides = kind[4:]
        ccx = 0.0 if "L" in sides else 64.0
        ccy = 0.0 if "T" in sides else 64.0
        return abs(math.hypot(X - ccx, Y - ccy) - 32.0 + w) < half
    return False

def wide_mouth_mask(direction, X, Y, half=WIDE):
    w = 1.0 * math.sin(2 * math.pi * X / 16.0)
    if direction == "N":
        t = 1 - Y / 64.0; lat = X - 32
    elif direction == "S":
        t = Y / 64.0; lat = X - 32
    elif direction == "E":
        t = X / 64.0; lat = Y - 32
    else:
        t = 1 - X / 64.0; lat = Y - 32
    if t > 0.985:
        return True
    return abs(lat + w) < half + 9.0 * max(0.0, t) ** 2.2

def render_block(mask_fn, size, water, rapids=False, frame=0):
    out = Image.new("RGBA", (size, size), TRANSP)
    W = np.array(water)
    def m(x, y):
        return mask_fn(x + 0.0, y + 0.0)
    cache = {}
    def mm(x, y):
        k = (x, y)
        if k not in cache:
            cache[k] = mask_fn(x, y)
        return cache[k]
    def near_out(x, y, d):
        for dy in range(-d, d + 1):
            for dx in range(-d, d + 1):
                if not mm(x + dx, y + dy):
                    return True
        return False
    for y in range(size):
        for x in range(size):
            if mm(x, y):
                c = tuple(int(q) for q in W[y % W.shape[0], x % W.shape[1]])
                if near_out(x, y, 1):
                    c = OUTLINE
                elif near_out(x, y, 2):
                    c = SHALLOW["hi"]
                elif rapids and h2(x, y, 220 + frame) > 0.84:
                    c = WATER["foam"]
                elif rapids and h2(x // 2, y, 225) > 0.93:
                    c = WATER["foam"]
                px(out, x, y, c)
    return out

def build():
    cols, rows = 16, 16
    sheet = Image.new("RGBA", (cols * T, rows * T), TRANSP)
    deep = [make_lake(DEEP_LAKE, f) for f in range(3)]
    shal = [make_lake(SHALLOW, f, ripples=6) for f in range(3)]
    grass = make_grass(0)
    sand = [make_sand(i) for i in range(3)]
    rocky = make_rocky()
    for i in range(3): paste_tile_opaque(sheet, deep[i], i, 0)
    for i in range(3): paste_tile_opaque(sheet, shal[i], 3 + i, 0)
    for i in range(3): paste_tile_opaque(sheet, sand[i], 6 + i, 0)
    paste_tile_opaque(sheet, grass, 9, 0)
    paste_tile_opaque(sheet, rocky, 10, 0)

    big_deep = tiled(deep[0]); big_shal = tiled(shal[0]); big_grass = tiled(grass); big_sand = tiled(sand[0]); big_rocky = tiled(rocky)
    wshape = {"margin": 6.0, "rad": 9.0, "amp": 1.8}
    sshape = {"margin": 5.0, "rad": 8.0, "amp": 1.8}
    # Deep <-> Shallow: feature = deep water inside shallow
    paste_shore_set(sheet, 0, 1, big_deep, big_shal, DEEP_LAKE["dark"], DEEP_LAKE["mid"], None, wshape)
    # Grass <-> Lake shoreline: feature = shallow lake water in grass (dirt bank rim like town)
    paste_shore_set(sheet, 5, 1, big_shal, big_grass, SHALLOW["dark"], DIRT["mid"], WATER["foam"], sshape)
    # Sandy beach <-> Lake
    paste_shore_set(sheet, 11, 1, big_shal, big_sand, SHALLOW["dark"], SAND["mid"], WATER["foam"], sshape)
    # Grass <-> Sand: feature = sand in grass
    paste_shore_set(sheet, 0, 4, big_sand, big_grass, None, SAND["dark"], None, wshape)
    # Rocky shore <-> Lake
    paste_shore_set(sheet, 5, 4, big_shal, big_rocky, SHALLOW["dark"], STONE["deep"], WATER["foam"], {"margin": 5.0, "rad": 8.0, "amp": 2.0})

    # ---- 1-tile stream, row 7
    stream_water = make_lake(WATER, 0)
    pieces = ["H", "V", "bendLT", "bendTR", "bendLB", "bendRB", "TN", "TS", "TE", "TW", "cross"]
    for i, k in enumerate(pieces):
        fn = (lambda x, y, k=k: river_mask(k, x, y, x, y, 7.0))
        paste_tile(sheet, render_channel(fn, stream_water, SHALLOW["hi"], OUTLINE), i, 7)
    for i, k in enumerate(["H", "V"]):
        fn = (lambda x, y, k=k: river_mask(k, x, y, x, y, 7.0))
        paste_tile(sheet, render_channel(fn, stream_water, SHALLOW["hi"], OUTLINE, foam_bits=True), 11 + i, 7)
    for i, d in enumerate(["N", "E", "S", "W"]):
        fn = (lambda x, y, d=d: mouth_mask(d, x, y, x, y, 7.0))
        paste_tile(sheet, render_channel(fn, stream_water, SHALLOW["hi"], OUTLINE), 13 + i, 7) if i < 3 else paste_tile(sheet, render_channel(fn, stream_water, SHALLOW["hi"], OUTLINE), 10, 13)

    # ---- 2-wide river blocks rows 8-9: H, V, bends (LT, TR, LB, RB) => 6 blocks x 2 cols = 12
    wide_water = make_lake(WATER, 0)
    for i, k in enumerate(["H", "V", "bendLT", "bendTR", "bendLB", "bendRB"]):
        blk = render_block(lambda X, Y, k=k: wide_mask(k, X, Y), 64, wide_water)
        sheet.paste(blk, (i * 64, 8 * T), blk)
    # row 10-11: wide T junctions + mouths + rapids
    for i, k in enumerate(["TN", "TS", "TE", "TW"]):
        blk = render_block(lambda X, Y, k=k: wide_mask(k, X, Y), 64, wide_water)
        sheet.paste(blk, (i * 64, 10 * T), blk)
    for i, d in enumerate(["N", "S"]):
        blk = render_block(lambda X, Y, d=d: wide_mouth_mask(d, X, Y), 64, wide_water)
        sheet.paste(blk, ((4 + i) * 64, 10 * T), blk)
    blk = render_block(lambda X, Y: wide_mask("H", X, Y), 64, wide_water, rapids=True)
    sheet.paste(blk, (6 * 64, 10 * T), blk)
    blk = render_block(lambda X, Y: wide_mask("V", X, Y), 64, wide_water, rapids=True)
    sheet.paste(blk, (7 * 64, 10 * T), blk)

    # ---- row 12: waterfalls (1-wide crest/fall/basin, 2-wide crest/fall/basin), pier H, bridge H
    for i, part in enumerate(["crest", "fall", "basin"]):
        paste_tile(sheet, waterfall_column(1, part), 11 + i, 0)
    for i, part in enumerate(["crest", "fall", "basin"]):
        wf = waterfall_column(2, part); sheet.paste(wf, ((10 + 2 * i) * T, 4 * T), wf)
    for i, k in enumerate(["H_anchor", "H_mid", "H_end", "V_anchor", "V_mid", "V_end"]):
        paste_tile(sheet, make_pier(k), 10 + i, 6)
    # ---- row 12-13: bridge H (3 tiles) + bridge V (3 tiles), ford, props
    for i, k in enumerate(["H_L", "H_M", "H_R"]):
        paste_tile(sheet, make_bridge(k), i, 12)
    for i, k in enumerate(["V_T", "V_M", "V_B"]):
        paste_tile(sheet, make_bridge(k), 3, 12 + i)
    paste_tile(sheet, make_ford("H", 0), 4, 12)
    paste_tile(sheet, make_ford("H", 1), 5, 12)
    paste_tile(sheet, make_ford("V", 0), 6, 12)
    paste_tile(sheet, make_ford("V", 1), 7, 12)
    paste_tile(sheet, make_reeds(True), 8, 12)
    paste_tile(sheet, make_reeds(False), 9, 12)
    paste_tile(sheet, make_lily(False), 10, 12)
    paste_tile(sheet, make_lily(True), 11, 12)
    paste_tile(sheet, make_driftwood(), 12, 12)
    paste_tile(sheet, make_river_boulder(), 13, 12)
    rb = make_rowboat(); sheet.paste(rb, (14 * T, 12 * T), rb)
    # wide river mouths E/W (2x2) at rows 13-14, cols 4-7
    wide_water2 = make_lake(WATER, 0)
    for i, d in enumerate(["E", "W"]):
        blk = render_block(lambda X, Y, d=d: wide_mouth_mask(d, X, Y), 64, wide_water2)
        sheet.paste(blk, ((4 + 2 * i) * T, 13 * T), blk)
    paste_tile(sheet, make_river_boulder(), 8, 13)
    paste_tile(sheet, make_lily(False), 9, 13)

    sheet = enforce_hard_alpha(sheet)
    sheet.save("/workspace/qualia_out/tilesets/fantasy_outdoors/final/outdoor_waterways.png")
    print("ok", sheet.size)

def make_rocky():
    im = new_tile(bg=STONE["dark"])
    def draw(big, ox, oy):
        for ty in range(-1, 2):
            for tx in range(-1, 2):
                for gy in range(3):
                    for gx in range(-1, 4):
                        cx = tx * T + gx * 11 + (gy % 2) * 5 + int(h2(gx, gy, 260) * 3)
                        cy = ty * T + gy * 11 + int(h2(gx, gy, 261) * 3)
                        fill_ellipse(big, ox + cx, oy + cy + 1, 5, 4, STONE["deep"])
                        fill_ellipse(big, ox + cx, oy + cy, 5, 4, STONE["mid"])
                        fill_ellipse(big, ox + cx - 1, oy + cy - 1, 3, 2, STONE["base"])
                        if h2(gx, gy, 262) > 0.55:
                            px(big, ox + cx - 2, oy + cy - 2, MOSS["base"]); px(big, ox + cx - 1, oy + cy - 2, MOSS["hi"])
    layer = wrap_layer(draw, T, T)
    im.paste(layer, (0, 0), layer)
    return im

if __name__ == "__main__":
    build()
