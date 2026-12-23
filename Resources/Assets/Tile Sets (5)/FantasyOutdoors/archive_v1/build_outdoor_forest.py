"""Generate final/outdoor_forest.png (512x352, 16x11 tiles of 32x32)."""
import math
import numpy as np
from PIL import Image
from outdoor_palette import (
    T, OUTLINE, TRANSP, GRASS, DIRT, WOOD, TIMBER, STONE, LEAF, PINE, MOSS, CLIFF, RED_CAP, CREAM_CLOTH,
    h2, h2t, new_tile, px, rect, hline, vline, fill_ellipse, add_outline, enforce_hard_alpha, paste_tile, dither_shadow_ellipse,
)
from build_outdoor_grass_fields import wrap_layer, feature_inside, NEI, KINDS_13, make_grass

TRUNK = {"hi": WOOD["hi"], "base": WOOD["mid"], "dark": WOOD["dark"], "deep": WOOD["deep"]}
TEAL_CAP = {"hi": (150, 240, 228, 255), "base": (78, 196, 190, 255), "dark": (40, 128, 132, 255)}

# ------------------------------------------------------------------ canopy textures (periodic)
CROWNS_C = [(3, 4, 8, 7), (16, 1, 9, 7), (28, 5, 8, 7), (9, 14, 8, 7), (21, 13, 9, 7), (31, 16, 8, 7),
            (2, 24, 8, 7), (14, 23, 9, 7), (25, 25, 8, 7), (8, 32, 8, 6), (20, 31, 9, 6)]

def canopy_texture(variant=0, W=T, H=T):
    im = Image.new("RGBA", (W, H), LEAF["deep"])
    def draw(big, ox, oy):
        for ty in range(-1, H // T + 1):
            for tx in range(-1, W // T + 1):
                for i, (cx0, cy0, rx, ry) in enumerate(CROWNS_C):
                    dx = int(h2(i, variant, 31) * 3) - 1
                    dy = int(h2(i, variant, 32) * 3) - 1
                    X, Y = ox + cx0 + tx * T + dx, oy + cy0 + ty * T + dy
                    fill_ellipse(big, X, Y + 3, rx, ry, LEAF["dark"])
                    fill_ellipse(big, X, Y + 1, rx, ry, LEAF["mid"])
                    fill_ellipse(big, X - 1, Y - 1, rx - 2, ry - 2, LEAF["base"])
                    fill_ellipse(big, X - 2, Y - 3, max(1, rx - 5), max(1, ry - 4), LEAF["hi"])
                    # leaf speckles
                    for k in range(3):
                        sx = X + int(h2(i, k, 33 + variant) * (2 * rx - 4)) - rx + 2
                        sy = Y + int(h2(k, i, 34 + variant) * (2 * ry - 4)) - ry + 2
                        px(big, sx, sy, LEAF["dark"] if k == 2 else LEAF["hi"])
    layer = wrap_layer(draw, W, H)
    im.paste(layer, (0, 0), layer)
    return im

PINE_C = [(4, 6), (16, 2), (27, 7), (10, 17), (22, 16), (31, 19), (3, 28), (15, 27), (26, 29)]

def pine_texture(variant=0, W=T, H=T):
    im = Image.new("RGBA", (W, H), PINE["deep"])
    def draw(big, ox, oy):
        for ty in range(-1, H // T + 1):
            for tx in range(-1, W // T + 1):
                for i, (cx0, cy0) in enumerate(PINE_C):
                    dx = int(h2(i, variant, 61) * 3) - 1
                    dy = int(h2(i, variant, 62) * 3) - 1
                    X, Y = ox + cx0 + tx * T + dx, oy + cy0 + ty * T + dy
                    for r in range(7):
                        w = r - 1 if r > 0 else 0
                        y = Y - 6 + r
                        for x in range(X - w, X + w + 1):
                            c = PINE["dark"]
                            if r < 5: c = PINE["mid"]
                            if r < 3 and x <= X: c = PINE["base"]
                            if r == 0 or (r < 3 and x == X - 1): c = PINE["hi"]
                            if x == X + w and r > 1: c = PINE["dark"]
                            px(big, x, y, c)
                        if r in (3, 5):
                            for x in range(X - w - 1, X + w + 2, 2):
                                px(big, x, y + 1, PINE["dark"])
    layer = wrap_layer(draw, W, H)
    im.paste(layer, (0, 0), layer)
    return im

# ------------------------------------------------------------------ modular canopy mask engine
CANOPY_BOTTOM_EXTRA = 11.0

def kind_geom(kind):
    n = NEI[kind]
    faces_bottom = (not kind.startswith("i")) and n[6] == 0  # bottom-centre neighbour outside
    return faces_bottom

def inside_kind(kind, x, y, ox, oy):
    be = CANOPY_BOTTOM_EXTRA if kind_geom(kind) else 0.0
    return feature_inside(kind, x, y, ox + x, oy + y, margin=5.0, rad=8.0, amp=2.2, bottom_extra=be)

def canopy_shape_tile(kind, cell_col, cell_row, tex, pine=False):
    """Transparent outside the forest mass; trunk band on bottom-facing edges."""
    arr = np.array(tex)
    H, W = arr.shape[:2]
    ox, oy = cell_col * T, cell_row * T
    mask = np.zeros((T, T), dtype=bool)
    for ly in range(T):
        for lx in range(T):
            mask[ly, lx] = inside_kind(kind, lx, ly, ox, oy)
    faces_bottom = kind_geom(kind)
    out = np.zeros((T, T, 4), dtype=np.uint8)
    deep = PINE["deep"] if pine else LEAF["deep"]
    for ly in range(T):
        for lx in range(T):
            if mask[ly, lx]:
                out[ly, lx] = arr[(oy + ly) % H, (ox + lx) % W]
    if faces_bottom:
        shadow = (34, 44, 36, 255)
        ground = MOSS["dark"]
        for lx in range(T):
            ys = [ly for ly in range(T) if mask[ly, lx]]
            if not ys:
                continue
            yb = max(ys)
            gx = ox + lx
            # shaded forest floor under the overhang
            for ly in range(yb + 1, T):
                out[ly, lx] = shadow if ly <= yb + 3 else ground
            # trunk every 11 px: 5 wide, with flared roots
            tid = (gx - 3) // 11
            col = (gx - 3) % 11
            shift = int(h2(tid, 3, 71) * 2)
            c0 = shift
            if c0 <= col <= c0 + 4:
                k = col - c0
                for ly in range(yb + 3, T - 1):
                    c = [TRUNK["dark"], TRUNK["hi"], TRUNK["base"], TRUNK["base"], TRUNK["dark"]][k]
                    if ly > T - 6 and h2(gx, ly, 72) > 0.7:
                        c = TRUNK["dark"]
                    out[ly, lx] = c
                out[T - 2, lx] = TRUNK["deep"]
            # root flares at trunk sides on lowest rows
            if col in (c0 - 1, c0 + 5):
                for ly in (T - 4, T - 3, T - 2):
                    if ly > yb + 4:
                        out[ly, lx] = TRUNK["dark"] if ly < T - 2 else TRUNK["deep"]
            # mossy root tufts on the floor
            if col in (c0 - 2, c0 + 6) and h2(tid, 5, 73) > 0.4:
                out[T - 3, lx] = MOSS["base"]
        # dark line where canopy overhang meets the trunk band
        for lx in range(T):
            ys = [ly for ly in range(T) if mask[ly, lx]]
            if ys and max(ys) + 1 < T:
                out[max(ys) + 1, lx] = deep
    # outline the outer silhouette (canopy + trunks)
    res = out.copy()
    for ly in range(T):
        for lx in range(T):
            if out[ly, lx, 3] == 0:
                continue
            edge = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                x, y = lx + dx, ly + dy
                if 0 <= x < T and 0 <= y < T:
                    if out[y, x, 3] == 0:
                        edge = True
                elif y >= T:
                    if faces_bottom:
                        edge = True
                elif x < 0 or x >= T:
                    # side boundary: outline only if the neighbouring tile continues outside
                    if mask[ly, lx] and not inside_kind(kind, x, y, ox, oy) and kind in ("L", "TL", "BL", "R", "TR", "BR"):
                        edge = True
                else:
                    if mask[ly, lx] and not inside_kind(kind, x, y, ox, oy):
                        edge = True
            if edge:
                res[ly, lx] = OUTLINE
            elif mask[ly, lx]:
                near = False
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        x, y = lx + dx, ly + dy
                        if 0 <= x < T and 0 <= y < T:
                            if out[y, x, 3] == 0:
                                near = True
                        elif not inside_kind(kind, x, y, ox, oy) and not (y >= T and faces_bottom):
                            near = True
                if near:
                    res[ly, lx] = deep
    return Image.fromarray(res, "RGBA")

def paste_canopy_set(sheet, c0, r0, tex, pine=False):
    for kind, dc, dr in KINDS_13:
        t = canopy_shape_tile(kind, c0 + dc, r0 + dr, tex, pine)
        paste_tile(sheet, t, c0 + dc, r0 + dr)

# ------------------------------------------------------------------ trees
def crown(o, cx, cy, rx, ry, pal, seed=0):
    fill_ellipse(o, cx, cy + 2, rx, ry, pal["dark"])
    fill_ellipse(o, cx, cy, rx, ry, pal["mid"])
    fill_ellipse(o, cx - rx * 0.15, cy - ry * 0.2, rx * 0.8, ry * 0.75, pal["base"])
    fill_ellipse(o, cx - rx * 0.3, cy - ry * 0.4, rx * 0.45, ry * 0.4, pal["hi"])
    for k in range(int(rx)):
        sx = cx + int(h2(k, seed, 81) * rx * 1.2) - rx * 0.6
        sy = cy + int(h2(seed, k, 82) * ry * 1.2) - ry * 0.4
        px(o, sx, sy, pal["hi"] if k % 2 else pal["dark"])

def trunk(o, x0, x1, y0, y1, pal=None, bark_lines=True):
    pal = pal or TRUNK
    rect(o, x0, y0, x1, y1, pal["base"])
    vline(o, x0, y0, y1, pal.get("hi", pal["base"]))
    vline(o, x1 - 1, y0, y1, pal["dark"])
    if bark_lines:
        for y in range(y0 + 3, y1 - 2, 5):
            vline(o, (x0 + x1) // 2, y, y + 2, pal["dark"])
    # roots
    rect(o, x0 - 2, y1 - 3, x1 + 2, y1, pal["base"])
    hline(o, x0 - 2, x1 + 2, y1 - 1, pal["dark"])

def finish_obj(o, shadow=None):
    o = add_outline(o, OUTLINE)
    if shadow:
        im = Image.new("RGBA", o.size, TRANSP)
        dither_shadow_ellipse(im, *shadow)
        im.paste(o, (0, 0), o)
        return im
    return o

def make_elder_oak():
    o = Image.new("RGBA", (96, 96), TRANSP)
    trunk(o, 41, 56, 52, 90)
    rect(o, 36, 86, 61, 91, TRUNK["base"]); hline(o, 36, 61, 90, TRUNK["dark"])
    # knot / hollow
    fill_ellipse(o, 48, 70, 3, 4, TRUNK["deep"]); px(o, 47, 69, TRUNK["dark"])
    for (cx, cy, rx, ry) in [(48, 30, 30, 24), (24, 40, 22, 18), (72, 40, 22, 18), (34, 50, 20, 15), (62, 50, 20, 15), (48, 48, 24, 16)]:
        crown(o, cx, cy, rx, ry, LEAF, int(cx))
    return finish_obj(o, (48, 91, 26, 4))

def make_broadleaf():
    o = Image.new("RGBA", (64, 96), TRANSP)
    trunk(o, 28, 37, 56, 90)
    for (cx, cy, rx, ry) in [(32, 26, 24, 21), (17, 38, 15, 13), (47, 38, 15, 13), (32, 44, 20, 13)]:
        crown(o, cx, cy, rx, ry, LEAF, int(cx + cy))
    return finish_obj(o, (32, 91, 16, 3))

def make_pine_tree():
    o = Image.new("RGBA", (64, 96), TRANSP)
    trunk(o, 29, 36, 70, 90)
    for (apex, half, hgt) in [(4, 12, 20), (18, 18, 22), (34, 24, 24), (52, 29, 24)]:
        for r in range(hgt):
            w = int(half * r / hgt)
            y = apex + r
            for x in range(32 - w, 32 + w + 1):
                c = PINE["mid"]
                if x < 32: c = PINE["base"]
                if x < 32 - w * 0.4: c = PINE["hi"] if r < hgt * 0.6 else PINE["base"]
                if x > 32 + w * 0.5: c = PINE["dark"]
                if r == hgt - 1: c = PINE["dark"]
                px(o, x, y, c)
    return finish_obj(o, (32, 91, 18, 3))

def make_birch():
    o = Image.new("RGBA", (64, 96), TRANSP)
    trunk(o, 29, 36, 54, 90, {"hi": (244, 240, 226, 255), "base": (214, 208, 192, 255), "dark": (150, 142, 132, 255), "deep": (90, 82, 80, 255)}, bark_lines=False)
    for y in range(58, 88, 6):
        hline(o, 31, 34, y, (60, 52, 56, 255)); px(o, 34, y + 1, (60, 52, 56, 255))
    for (cx, cy, rx, ry) in [(32, 24, 22, 20), (18, 36, 15, 12), (46, 36, 15, 12), (32, 42, 18, 12)]:
        crown(o, cx, cy, rx, ry, BIRCH_PAL := {"hi": (240, 214, 104, 255), "base": (222, 176, 70, 255), "mid": (188, 134, 52, 255), "dark": (140, 92, 42, 255)}, int(cx * 3))
    return finish_obj(o, (32, 91, 15, 3))

# ------------------------------------------------------------------ woodland props
def make_log_h():
    im = Image.new("RGBA", (64, 32), TRANSP)
    dither_shadow_ellipse(im, 32, 27, 28, 3)
    o = Image.new("RGBA", (64, 32), TRANSP)
    rect(o, 8, 9, 58, 25, TRUNK["base"]); rect(o, 8, 9, 58, 12, TRUNK["hi"])
    rect(o, 8, 21, 58, 25, TRUNK["dark"])
    for x in range(14, 56, 9): hline(o, x, x + 4, 16, TRUNK["dark"])
    # moss on top
    for x in range(12, 54):
        if h2(x, 1, 91) > 0.35:
            px(o, x, 9, MOSS["base"]); 
            if h2(x, 2, 92) > 0.5: px(o, x, 10, MOSS["hi"])
    # cut end
    fill_ellipse(o, 8, 17, 4, 8, TRUNK["hi"])
    fill_ellipse(o, 8, 17, 2, 5, TRUNK["base"]); px(o, 8, 17, TRUNK["dark"])
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def make_log_v():
    im = Image.new("RGBA", (32, 64), TRANSP)
    dither_shadow_ellipse(im, 16, 60, 10, 3)
    o = Image.new("RGBA", (32, 64), TRANSP)
    rect(o, 7, 8, 25, 58, TRUNK["base"]); vline(o, 7, 8, 58, TRUNK["hi"]); rect(o, 21, 8, 25, 58, TRUNK["dark"])
    for y in range(16, 54, 9): vline(o, 14, y, y + 4, TRUNK["dark"])
    for y in range(12, 56):
        if h2(y, 5, 93) > 0.4:
            px(o, 9, y, MOSS["base"])
            if h2(y, 6, 94) > 0.5: px(o, 10, y, MOSS["hi"])
    fill_ellipse(o, 16, 8, 9, 4, TRUNK["hi"]); fill_ellipse(o, 16, 8, 5, 2, TRUNK["base"]); px(o, 16, 8, TRUNK["dark"])
    # a small branch stub
    rect(o, 24, 34, 28, 38, TRUNK["base"])
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def make_stump(hollow=False):
    im = new_tile(); dither_shadow_ellipse(im, 16, 28, 12, 3)
    o = new_tile()
    rect(o, 6, 12, 26, 26, TRUNK["base"]); vline(o, 6, 12, 26, TRUNK["hi"]); rect(o, 22, 12, 26, 26, TRUNK["dark"])
    rect(o, 4, 23, 28, 27, TRUNK["base"]); hline(o, 4, 28, 26, TRUNK["dark"])
    fill_ellipse(o, 16, 12, 10, 5, TRUNK["hi"])
    fill_ellipse(o, 16, 12, 7, 3, TRUNK["base"])
    if hollow:
        fill_ellipse(o, 16, 12, 4, 2, TRUNK["deep"])
    else:
        fill_ellipse(o, 16, 12, 4, 2, TRUNK["hi"]); px(o, 16, 12, TRUNK["dark"])
    px(o, 9, 11, MOSS["base"]); px(o, 22, 13, MOSS["base"])
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def make_ferns():
    im = new_tile(); o = new_tile()
    for (bx, by, dx) in [(16, 28, -1), (16, 28, 1), (16, 28, 0), (10, 27, -1), (22, 27, 1)]:
        for k in range(12):
            x = bx + dx * k * 0.9
            y = by - k * (1.0 if dx == 0 else 0.7)
            px(o, x, y, LEAF["mid"])
            if k > 2:
                px(o, x - 1, y, LEAF["base"]); px(o, x + 1, y - 1, LEAF["hi"] if k > 7 else LEAF["base"])
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def make_mushrooms(glow=False):
    im = new_tile(); o = new_tile()
    cap = TEAL_CAP if glow else RED_CAP
    spots = (200, 250, 244, 255) if glow else (250, 240, 226, 255)
    for (cx, cy, r) in [(10, 18, 6), (22, 21, 5), (16, 12, 4)]:
        rect(o, cx - 1, cy, cx + 2, cy + 8, (232, 222, 200, 255)); vline(o, cx + 1, cy, cy + 8, (186, 172, 150, 255))
        fill_ellipse(o, cx, cy, r, r * 0.7, cap["dark"])
        fill_ellipse(o, cx, cy - 1, r, r * 0.6, cap["base"])
        fill_ellipse(o, cx - 1, cy - 2, r * 0.5, r * 0.3, cap["hi"])
        px(o, cx - 2, cy - 1, spots); px(o, cx + 2, cy, spots)
    if glow:
        for (gx, gy) in [(4, 10), (27, 12), (14, 4)]:
            px(o, gx, gy, TEAL_CAP["hi"])
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def make_berry_bush():
    im = new_tile(); dither_shadow_ellipse(im, 16, 28, 12, 3)
    o = new_tile()
    for (cx, cy, rx, ry) in [(16, 17, 13, 10), (9, 20, 7, 6), (23, 20, 7, 6)]:
        crown(o, cx, cy, rx, ry, LEAF, cx)
    for (bx, by) in [(10, 16), (18, 13), (22, 19), (14, 21), (7, 22)]:
        px(o, bx, by, (92, 70, 170, 255)); px(o, bx + 1, by, (140, 116, 214, 255)); px(o, bx, by + 1, (60, 44, 110, 255))
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def rock(o, cx, cy, rx, ry):
    fill_ellipse(o, cx, cy + 1, rx, ry, STONE["dark"])
    fill_ellipse(o, cx, cy, rx, ry, STONE["mid"])
    fill_ellipse(o, cx - 1, cy - 2, rx - 2, ry - 3, STONE["base"])
    fill_ellipse(o, cx - rx * 0.3, cy - ry * 0.4, rx * 0.4, ry * 0.3, STONE["hi"])
    # moss cap
    for x in range(int(cx - rx + 2), int(cx + rx - 1)):
        top = None
        for y in range(int(cy - ry - 1), int(cy + ry + 1)):
            if 0 <= x < o.width and 0 <= y < o.height and o.getpixel((x, y))[3] > 0:
                top = y; break
        if top is not None and h2(x, int(cx), 95) > 0.25 and x < cx + rx * 0.4:
            px(o, x, top + 1, MOSS["base"])
            if h2(x, 3, 96) > 0.5: px(o, x, top + 2, MOSS["hi"])

def make_boulder():
    im = new_tile(); dither_shadow_ellipse(im, 16, 28, 12, 3)
    o = new_tile(); rock(o, 16, 17, 12, 10)
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def make_boulder_big():
    im = Image.new("RGBA", (64, 32), TRANSP); dither_shadow_ellipse(im, 32, 28, 27, 3)
    o = Image.new("RGBA", (64, 32), TRANSP)
    rock(o, 26, 17, 20, 11); rock(o, 48, 20, 12, 8)
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def make_brambles():
    im = new_tile(); o = new_tile()
    for (cx, cy) in [(8, 20), (16, 16), (24, 20), (12, 24), (20, 24)]:
        fill_ellipse(o, cx, cy, 6, 5, LEAF["dark"]); fill_ellipse(o, cx - 1, cy - 1, 4, 3, LEAF["mid"])
    for k in range(18):
        x = 3 + k * 1.5; y = 20 + 5 * math.sin(k * 0.8)
        px(o, x, y, TIMBER["base"])
        if k % 3 == 0: px(o, x, y - 2, (200, 196, 180, 255))
    o = add_outline(o); im.paste(o, (0, 0), o); return im

def make_signpost():
    im = new_tile(); dither_shadow_ellipse(im, 16, 29, 6, 2)
    o = new_tile()
    rect(o, 14, 12, 18, 29, WOOD["mid"]); vline(o, 14, 12, 29, WOOD["hi"])
    rect(o, 4, 6, 26, 13, WOOD["base"]); hline(o, 4, 26, 6, WOOD["hi"])
    for x in range(26, 30): rect(o, x, 7 + (x - 26), x + 1, 12 - (x - 26), WOOD["base"])
    hline(o, 7, 20, 9, WOOD["deep"]); hline(o, 7, 16, 11, WOOD["deep"])
    rect(o, 6, 16, 28, 22, WOOD["base"]); hline(o, 6, 28, 16, WOOD["hi"])
    hline(o, 10, 24, 19, WOOD["deep"])
    o = add_outline(o); im.paste(o, (0, 0), o); return im

# forest cliff / ledge pieces: top (grass lip), face, base; kinds L/M/R
def make_cliff(part, side):
    im = new_tile()
    if part == "top":
        rect(im, 0, 0, 32, 12, GRASS["base"])
        for y in range(0, 12):
            for x in range(32):
                r = h2t(x, y, 10)
                if r > 0.92: px(im, x, y, GRASS["hi"])
                elif r < 0.08: px(im, x, y, GRASS["mid"])
        for x in range(32):
            lip = 12 + int(2 * math.sin(x * 0.6) + h2t(x, 0, 97) * 2)
            for y in range(12, lip):
                px(im, x, y, MOSS["base"] if h2t(x, y, 98) > 0.4 else GRASS["dark"])
            for y in range(lip, 32):
                px(im, x, y, CLIFF["base"])
            px(im, x, lip, CLIFF["hi"])
        rect_start = 14
    elif part == "face":
        for y in range(32):
            for x in range(32):
                c = CLIFF["base"]
                r = h2t(x // 2, y // 2, 99)
                if r > 0.8: c = CLIFF["mid"]
                px(im, x, y, c)
        for (sx, sy, w) in [(3, 6, 9), (18, 12, 10), (8, 22, 8), (22, 27, 7)]:
            hline(im, sx, sx + w, sy, CLIFF["dark"]); hline(im, sx, sx + w, sy + 1, CLIFF["hi"])
    else:  # base
        for y in range(32):
            for x in range(32):
                c = CLIFF["base"]
                if h2t(x // 2, y // 2, 99) > 0.8: c = CLIFF["mid"]
                px(im, x, y, c)
        for x in range(32):
            foot = 20 + int(h2t(x, 1, 100) * 2)
            for y in range(foot, 32):
                px(im, x, y, GRASS["base"])
                r = h2t(x, y, 10)
                if r > 0.92: px(im, x, y, GRASS["hi"])
            px(im, x, foot - 1, CLIFF["deep"])
            for k in range(3):
                if h2t(x, k, 101) > 0.6: px(im, x, foot + k, MOSS["dark"])
        for (sx, sy, w) in [(5, 5, 8), (19, 10, 9)]:
            hline(im, sx, sx + w, sy, CLIFF["dark"]); hline(im, sx, sx + w, sy + 1, CLIFF["hi"])
    # side shading
    if side == "L":
        for y in range(32):
            for x in range(0, 4):
                c = im.getpixel((x, y))
                if y >= 10 or part != "top":
                    px(im, x, y, CLIFF["mid"] if x > 0 else CLIFF["dark"])
        vline(im, 0, 0 if part != "top" else 10, 32, OUTLINE)
    if side == "R":
        for y in range(32):
            for x in range(28, 32):
                if y >= 10 or part != "top":
                    px(im, x, y, CLIFF["dark"] if x < 31 else CLIFF["deep"])
        vline(im, 31, 0 if part != "top" else 10, 32, OUTLINE)
    return im

def build():
    cols, rows = 16, 11
    sheet = Image.new("RGBA", (cols * T, rows * T), TRANSP)
    # broadleaf canopy set at (0,0)
    big_c = canopy_texture(0, 5 * T, 3 * T)
    paste_canopy_set(sheet, 0, 0, big_c)
    for i, v in enumerate([1, 2]):
        paste_tile(sheet, canopy_texture(v), 5 + i, 0)
    # pine set at (7,0)
    big_p = pine_texture(0, 5 * T, 3 * T)
    paste_canopy_set(sheet, 7, 0, big_p, pine=True)
    paste_tile(sheet, pine_texture(1), 12, 0)
    paste_tile(sheet, pine_texture(2), 13, 0)

    # trees row 3-5
    oak = make_elder_oak(); sheet.paste(oak, (0, 3 * T), oak)
    bl = make_broadleaf(); sheet.paste(bl, (3 * T, 3 * T), bl)
    pt = make_pine_tree(); sheet.paste(pt, (5 * T, 3 * T), pt)
    bi = make_birch(); sheet.paste(bi, (7 * T, 3 * T), bi)

    # logs & props
    lh = make_log_h(); sheet.paste(lh, (9 * T, 3 * T), lh)
    lv = make_log_v(); sheet.paste(lv, (11 * T, 3 * T), lv)
    paste_tile(sheet, make_stump(False), 12, 3)
    paste_tile(sheet, make_stump(True), 13, 3)
    paste_tile(sheet, make_ferns(), 14, 3)
    paste_tile(sheet, make_mushrooms(False), 15, 3)
    paste_tile(sheet, make_mushrooms(True), 9, 4)
    paste_tile(sheet, make_berry_bush(), 10, 4)
    paste_tile(sheet, make_boulder(), 12, 4)
    bb = make_boulder_big(); sheet.paste(bb, (13 * T, 4 * T), bb)
    paste_tile(sheet, make_brambles(), 15, 4)
    paste_tile(sheet, make_signpost(), 9, 5)
    paste_tile(sheet, make_boulder(), 10, 5)

    # cliff pieces rows 6-8, cols 0-2 (L M R)
    for ri, part in enumerate(["top", "face", "base"]):
        for ci, side in enumerate(["L", "M", "R"]):
            paste_tile(sheet, make_cliff(part, side), ci, 6 + ri)

    sheet = enforce_hard_alpha(sheet)
    sheet.save("/workspace/qualia_out/tilesets/fantasy_outdoors/final/outdoor_forest.png")
    print("ok", sheet.size)

if __name__ == "__main__":
    build()
