"""Generate final/cavern_mine.png - Caverns, subterranean pools, chasms & mines (32x32 units)."""
import math
import numpy as np
from PIL import Image
from cdc_palette import *

OUT = "/workspace/qualia_out/tilesets/caverns_dungeons_castles/final/cavern_mine.png"

# ---------------------------------------------------------------- floors
def _wrap_blob(im, cx, cy, rx, ry, col, hi=None, sh=None):
    W, H = im.size
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            if (dx / (rx + 0.4)) ** 2 + (dy / (ry + 0.4)) ** 2 <= 1.0:
                px(im, (cx + dx) % W, (cy + dy) % H, col)
    if hi:
        px(im, (cx - 1) % W, (cy - 1) % H, hi)
    if sh:
        for dx in range(-rx + 1, rx + 1):
            px(im, (cx + dx) % W, (cy + ry) % H, sh)

def make_rock_floor(variant=0):
    im = new_tile(bg=ROCK["base"])
    for y in range(T):
        for x in range(T):
            r = h2(x, y, 301 + variant)
            if r > 0.90: px(im, x, y, ROCK["mid"])
            elif r < 0.07: px(im, x, y, ROCK["hi"])
    # broad soft mottling patches (periodic)
    patches = [[(7, 9, 4, 3), (23, 22, 5, 3)], [(4, 20, 4, 3), (19, 6, 5, 3), (27, 27, 3, 2)], [(12, 14, 5, 3), (26, 4, 3, 2)]]
    for (cx, cy, rx, ry) in patches[variant % 3]:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0 and h2(cx + dx, cy + dy, 5) > 0.25:
                    px(im, (cx + dx) % T, (cy + dy) % T, ROCK["mid"])
    if variant == 1:
        for (cx, cy) in [(6, 7), (20, 12), (12, 25), (27, 20)]:
            _wrap_blob(im, cx, cy, 2, 1, ROCK["mid"], ROCK["hi"], ROCK["dark"])
    if variant == 2:
        cracks = [[(3, 4), (5, 6), (6, 9), (8, 10), (9, 13)], [(18, 18), (20, 20), (21, 23), (23, 25), (24, 28)]]
        for cr in cracks:
            for i, (x, y) in enumerate(cr):
                px(im, x % T, y % T, ROCK["deep"])
                px(im, (x + 1) % T, y % T, ROCK["dark"])
    return im

def make_slate_floor(variant=0):
    im = new_tile(bg=SLATE["base"])
    for y in range(T):
        for x in range(T):
            r = h2(x, y, 411 + variant)
            if r > 0.92: px(im, x, y, SLATE["mid"])
            elif r < 0.05: px(im, x, y, SLATE["hi"])
    # damp sheen streaks (horizontal, periodic)
    streaks = [[(4, 6, 7), (18, 20, 6), (10, 27, 5)], [(2, 14, 8), (20, 4, 6), (14, 24, 7)], [(8, 10, 6), (22, 18, 8)]]
    for (sx, sy, ln) in streaks[variant % 3]:
        for k in range(ln):
            px(im, (sx + k) % T, sy, SLATE["hi"] if k % 3 else SLATE["mid"])
        px(im, (sx + 1) % T, (sy + 1) % T, SLATE["dark"])
    if variant == 2:
        # small puddle
        for dy in range(-2, 3):
            for dx in range(-4, 5):
                if (dx / 4.2) ** 2 + (dy / 2.2) ** 2 <= 1.0:
                    px(im, (22 + dx) % T, (10 + dy) % T, SLATE["dark"])
        hline_wrap = [(20, 9), (21, 9), (22, 9)]
        for (x, y) in hline_wrap: px(im, x, y, POOL["dark"])
    return im

def make_pool(frame=0):
    im = new_tile(bg=POOL["base"])
    for y in range(T):
        for x in range(T):
            r = h2(x, y, 511)
            if r > 0.93: px(im, x, y, POOL["mid"])
    # periodic wave dashes, shifted per frame
    waves = [(3, 5, 6), (19, 9, 5), (9, 17, 7), (24, 22, 5), (2, 27, 5), (15, 29, 4)]
    sh = frame * 3
    for (wx, wy, ln) in waves:
        for k in range(ln):
            px(im, (wx + k + sh) % T, wy, POOL["hi"])
        px(im, (wx + 1 + sh) % T, (wy + 1) % T, POOL["mid"])
    # crystal glow sparkles
    sparks = [(12, 3), (27, 14), (6, 21)]
    for i, (sx, sy) in enumerate(sparks):
        if (i + frame) % 3 != 2:
            px(im, (sx + sh) % T, sy, POOL["glow"])
    return im

def make_chasm():
    im = new_tile(bg=CHASM["base"])
    for y in range(T):
        for x in range(T):
            r = h2(x, y, 611)
            if r > 0.95: px(im, x, y, CHASM["rim"])
            elif r < 0.10: px(im, x, y, CHASM["deep"])
    return im

# ---------------------------------------------------------------- transitions (13-tile convention)
EDGE_E = 8.0
def signed_dist_B(kind, x, y, wave_amp=1.4):
    wx = wave_amp * math.sin(2.0 * math.pi * x / 31.0)
    wy = wave_amp * math.sin(2.0 * math.pi * y / 31.0)
    E = EDGE_E
    R_out = 31.0 - E
    R_in = E
    if kind == "C": return 100.0
    if kind == "T": return y - (E + wx)
    if kind == "B": return (31.0 - E + wx) - y
    if kind == "L": return x - (E + wy)
    if kind == "R": return (31.0 - E + wy) - x
    if kind == "TL": return R_out - math.hypot(31.0 - x, 31.0 - y)
    if kind == "TR": return R_out - math.hypot(x, 31.0 - y)
    if kind == "BL": return R_out - math.hypot(31.0 - x, y)
    if kind == "BR": return R_out - math.hypot(x, y)
    if kind == "iTL": return math.hypot(x, y) - R_in
    if kind == "iTR": return math.hypot(31.0 - x, y) - R_in
    if kind == "iBL": return math.hypot(x, 31.0 - y) - R_in
    if kind == "iBR": return math.hypot(31.0 - x, 31.0 - y) - R_in
    return 0.0

KINDS13 = [("TL",0,0),("T",1,0),("TR",2,0),("L",0,1),("C",1,1),("R",2,1),("BL",0,2),("B",1,2),("BR",2,2),
           ("iTL",3,0),("iTR",4,0),("iBL",3,1),("iBR",4,1)]

def transition(kind, A, B, style):
    aA = np.array(A); aB = np.array(B)
    out = np.zeros((T, T, 4), dtype=np.uint8)
    for y in range(T):
        for x in range(T):
            sd = signed_dist_B(kind, x, y, 1.4)
            edge = (x in (0, 31) or y in (0, 31))
            n = 0.0 if edge else (h2(x, y, 77) - 0.5) * 1.2
            if style == "rock_slate":
                s = sd + n
                if s < -1.0: out[y, x] = aA[y, x]
                elif s < 0.3: out[y, x] = ROCK["hi"] if (x + y) % 3 == 0 else ROCK["mid"]
                elif s < 1.6: out[y, x] = ROCK["deep"]
                elif s < 3.0: out[y, x] = SLATE["dark"]
                else: out[y, x] = aB[y, x]
            elif style == "rock_pool":
                if sd < -0.6: out[y, x] = aA[y, x]
                elif sd < 0.7: out[y, x] = ROCK["mid"] if (x + y) % 2 == 0 else ROCK["dark"]
                elif sd < 3.4:  # wet rocky bank
                    if sd < 1.7: out[y, x] = ROCK["hi"]
                    elif sd < 2.7: out[y, x] = SLATE["base"] if (x // 4 + y // 3) % 2 == 0 else SLATE["mid"]
                    else: out[y, x] = SLATE["dark"]
                elif sd < 4.8: out[y, x] = POOL["deep"]
                elif sd < 6.2: out[y, x] = POOL["foam"] if ((x + y) % 3 != 0) else POOL["hi"]
                elif sd < 7.8: out[y, x] = POOL["dark"]
                else: out[y, x] = aB[y, x]
            elif style == "rock_chasm":
                s = sd + n * 1.3
                if s < -2.2: out[y, x] = aA[y, x]
                elif s < -0.8: out[y, x] = ROCK["hi"] if (x * 3 + y) % 4 else ROCK["base"]
                elif s < 0.6: out[y, x] = ROCK["mid"]
                elif s < 1.8: out[y, x] = OUTLINE
                elif s < 4.5:  # cliff lip inner wall falling away
                    jag = h2(x // 3, y // 3, 9)
                    out[y, x] = ROCK["deep"] if s < 3.0 else CHASM["rim"]
                    if jag > 0.8: out[y, x] = ROCK["dark"]
                elif s < 6.5: out[y, x] = CHASM["rim"] if h2(x, y, 3) > 0.5 else CHASM["base"]
                else: out[y, x] = aB[y, x]
    return Image.fromarray(out, "RGBA")

def paste_13(sheet, c0, r0, A, B, style):
    for kind, dc, dr in KINDS13:
        paste_tile_opaque(sheet, transition(kind, A, B, style), c0 + dc, r0 + dr)

# ---------------------------------------------------------------- cavern walls
def rock_wall_fill(im, x0, y0, x1, y1, pal=ROCK, seed=1, strata=8):
    for y in range(y0, y1):
        ri = y // strata
        for x in range(x0, x1):
            if y % strata == 0:
                col = pal["deep"]
            elif y % strata == 1:
                col = pal["hi"]
            else:
                b = (x + ri * 5 + int(h2(ri, 0, seed) * 7)) % 11
                if b == 0: col = pal["dark"]
                elif b < 4: col = pal["base"]
                elif b < 8: col = pal["mid"]
                else: col = pal["base"]
            # block joints within strata (periodic 16)
            if (x + ri * 8) % 16 == 0 and y % strata not in (0,):
                col = pal["dark"]
            px(im, x, y, col)

def wall_plain():
    im = new_tile(); rock_wall_fill(im, 0, 0, T, T); return im

def wall_cracked():
    im = wall_plain()
    for (x, y) in [(9, 2), (10, 5), (10, 8), (12, 11), (12, 14), (11, 17), (13, 20), (14, 23), (14, 27), (15, 30)]:
        px(im, x, y, OUTLINE); px(im, x + 1, y, ROCK["dark"])
    for (x, y) in [(22, 9), (21, 12), (21, 15), (20, 18)]:
        px(im, x, y, OUTLINE)
    return im

def wall_mossy():
    im = wall_plain()
    for (mx, my, w, h) in [(3, 6, 7, 4), (17, 12, 9, 5), (8, 22, 6, 4), (24, 26, 6, 4)]:
        for y in range(my, my + h):
            for x in range(mx, mx + w):
                if (x in (mx, mx + w - 1) and y in (my, my + h - 1)): continue
                px(im, x, y, MOSS["base"])
        hline(im, mx + 1, mx + w - 1, my, MOSS["hi"])
        for x in range(mx + 1, mx + w - 1, 2):
            px(im, x, my + h, MOSS["dark"])
    # drips
    vline(im, 14, 16, 22, SLATE["hi"]); vline(im, 28, 2, 7, SLATE["hi"])
    return im

def wall_crystal(pal):
    im = wall_plain()
    # diagonal vein crack
    vein = [(4, 28), (6, 25), (7, 22), (9, 19), (11, 17), (13, 14), (16, 12), (18, 9), (21, 7), (24, 4), (26, 2)]
    for (x, y) in vein:
        px(im, x, y, pal["dark"]); px(im, x + 1, y, pal["mid"]); px(im, x, y + 1, pal["dark"])
    # embedded crystal shards poking out
    def shard(cx, by, h, w):
        for k in range(h):
            ww = max(1, int(w * (1 - k / h)))
            for dx in range(-ww, ww + 1):
                col = pal["base"] if dx <= 0 else pal["mid"]
                if dx == 0: col = pal["hi"]
                px(im, cx + dx, by - k, col)
        px(im, cx, by - h, pal["hi"])
    shard(9, 24, 7, 2); shard(19, 13, 6, 2); shard(25, 27, 5, 2)
    # glow specks
    for (x, y) in [(6, 20), (15, 15), (23, 9)]:
        px(im, x, y, pal["hi"])
    return im

def wall_overhang():
    im = wall_plain()
    # shadowed recess under an overhang: top band dark, hanging rock teeth
    for y in range(0, 12):
        for x in range(T):
            c = im.getpixel((x, y))
            f = 0.45 + 0.4 * (y / 12)
            px(im, x, y, tuple(int(v * f) for v in c[:3]) + (255,))
    for x in range(T):
        tooth = 12 + int(3 * (0.5 + 0.5 * math.sin(x * math.pi / 4)))
        for y in range(10, tooth):
            px(im, x, y, ROCK["dark"] if y < tooth - 1 else OUTLINE)
    hline(im, 0, T, 0, OUTLINE)
    return im

def wall_left_edge():
    im = wall_plain()
    vline(im, 0, 0, T, OUTLINE); vline(im, 1, 0, T, ROCK["hi"])
    return im

def wall_right_edge():
    im = wall_plain()
    vline(im, 31, 0, T, OUTLINE); vline(im, 30, 0, T, ROCK["dark"])
    return im

def wall_base():
    """Bottom row of wall face: rock meets floor with a dark contact shadow line at the very bottom (no floor strip)."""
    im = wall_plain()
    for y in range(27, 31):
        for x in range(T):
            c = im.getpixel((x, y)); f = 0.8
            px(im, x, y, tuple(int(v * f) for v in c[:3]) + (255,))
    hline(im, 0, T, 31, OUTLINE)
    return im

# cavern wall-cap border set: organic rocky rim around dark cave void
def cap_set():
    tiles = {}
    rim = 9  # rim thickness
    def rim_tex(im, x, y):
        r = h2(x % T, y % T, 21)
        return ROCK["hi"] if r > 0.85 else (ROCK["mid"] if r < 0.2 else ROCK["base"])
    for dr in range(3):
        for dc in range(3):
            im = new_tile(bg=CAVE_VOID)
            if dc == 1 and dr == 1:
                tiles[(dc, dr)] = im; continue
            mask = np.zeros((T, T), bool)
            # top row: rim along bottom edge of tile
            if dr == 0: mask[T - rim:, :] = True
            if dr == 2: mask[:rim, :] = True
            if dc == 0: mask[:, T - rim:] = True
            if dc == 2: mask[:, :rim] = True
            # corners: round off outer corner
            if (dc, dr) in ((0, 0), (2, 0), (0, 2), (2, 2)):
                cx = T - rim if dc == 0 else rim
                cy = T - rim if dr == 0 else rim
                for y in range(T):
                    for x in range(T):
                        inx = (x >= T - rim) if dc == 0 else (x < rim)
                        iny = (y >= T - rim) if dr == 0 else (y < rim)
                        if inx and iny:
                            if math.hypot(x + 0.5 - cx, y + 0.5 - cy) > rim - 0.5:
                                mask[y, x] = False
            for y in range(T):
                for x in range(T):
                    if mask[y, x]:
                        px(im, x, y, rim_tex(im, x, y))
            # outline where rim meets void, highlight on the lit side
            for y in range(T):
                for x in range(T):
                    if mask[y, x]:
                        nb = [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
                        for nx, ny in nb:
                            if 0 <= nx < T and 0 <= ny < T and not mask[ny, nx]:
                                px(im, x, y, OUTLINE); break
            tiles[(dc, dr)] = im
    inner = {}
    for name, (cx, cy) in {"iTL": (0, 0), "iTR": (31, 0), "iBL": (0, 31), "iBR": (31, 31)}.items():
        im = new_tile(bg=CAVE_VOID)
        R = rim
        for y in range(T):
            for x in range(T):
                d = math.hypot(x - cx, y - cy)
                if d <= R:
                    px(im, x, y, rim_tex(im, x, y))
                    if d > R - 1.2: px(im, x, y, OUTLINE)
        inner[name] = im
    return tiles, inner

# ---------------------------------------------------------------- openings, steps, ladder
def cave_arch_top():
    """Cave tunnel opening set into a rock wall face (top wall)."""
    im = wall_plain()
    for y in range(6, T):
        for x in range(T):
            # arch shape
            if y < 16:
                d = math.hypot(x + 0.5 - 16, (y + 0.5 - 16) * 1.0)
                inside = d < 11
                rim = 11 <= d < 13.5
            else:
                inside = 5 <= x <= 26
                rim = x in (3, 4, 27, 28)
            if inside:
                depth = (y - 6) / 26
                px(im, x, y, CAVE_VOID if depth > 0.25 else (30, 24, 40, 255))
            elif rim:
                px(im, x, y, ROCK["hi"] if x < 16 else ROCK["mid"])
    # outline around opening
    for y in range(5, T):
        for x in range(T):
            if im.getpixel((x, y))[:3] in (CAVE_VOID[:3], (30, 24, 40)):
                for nx, ny in ((x+1,y),(x-1,y),(x,y-1)):
                    if 0 <= nx < T and 0 <= ny < T and im.getpixel((nx, ny))[:3] not in (CAVE_VOID[:3], (30, 24, 40), OUTLINE[:3]):
                        px(im, nx, ny, OUTLINE)
    return im

def cave_arch_side_variant():
    im = cave_arch_top()
    # faint crystal glints in the darkness
    px(im, 12, 24, CRYSTAL_T["mid"]); px(im, 20, 27, CRYSTAL_V["mid"])
    return im

def cave_exit_bottom(floor):
    """Bottom-wall exit marker: dark passage mouth opening downward onto cave floor."""
    im = floor.copy()
    for y in range(0, T):
        for x in range(4, 28):
            if y < 22:
                px(im, x, y, CAVE_VOID)
            elif y < 26:
                px(im, x, y, (34, 28, 44, 255))
    for y in range(0, 27):
        px(im, 3, y, OUTLINE); px(im, 28, y, OUTLINE)
        px(im, 2, y, ROCK["hi"]); px(im, 29, y, ROCK["mid"])
    for x in range(4, 28):
        px(im, x, 26, OUTLINE)
    return im

def cave_steps(floor):
    im = floor.copy()
    for s in range(4):
        y0 = s * 8
        rect(im, 3, y0, 29, y0 + 8, ROCK["base"] if s % 2 == 0 else ROCK["mid"])
        hline(im, 3, 29, y0, OUTLINE)
        hline(im, 3, 29, y0 + 1, ROCK["hi"])
        hline(im, 3, 29, y0 + 6, ROCK["dark"])
        hline(im, 3, 29, y0 + 7, ROCK["deep"])
    vline(im, 2, 0, T, OUTLINE); vline(im, 29, 0, T, OUTLINE)
    return im

def wood_ladder(floor):
    im = floor.copy()
    rect(im, 8, 0, 12, T, OUTLINE); rect(im, 9, 0, 11, T, WOOD["base"]); vline(im, 9, 0, T, WOOD["hi"])
    rect(im, 20, 0, 24, T, OUTLINE); rect(im, 21, 0, 23, T, WOOD["base"]); vline(im, 21, 0, T, WOOD["hi"])
    for y in range(3, T, 7):
        rect(im, 10, y, 22, y + 3, OUTLINE)
        hline(im, 11, 21, y + 1, WOOD["hi"])
    return im

# ---------------------------------------------------------------- mine props
def timber_post():
    im = new_tile(T, 2 * T)
    rect(im, 11, 2, 21, 62, OUTLINE)
    rect(im, 12, 3, 20, 61, WOOD["base"])
    vline(im, 13, 3, 61, WOOD["hi"]); vline(im, 18, 3, 61, WOOD["mid"]); vline(im, 19, 3, 61, WOOD["dark"])
    for y in (14, 30, 47):
        hline(im, 12, 20, y, WOOD["dark"])
    # iron band
    rect(im, 11, 8, 21, 12, OUTLINE); rect(im, 12, 9, 20, 11, IRON["base"]); hline(im, 12, 20, 9, IRON["hi"])
    return im

def timber_beam_h():
    im = new_tile()
    rect(im, 0, 10, T, 22, OUTLINE)
    rect(im, 0, 11, T, 21, WOOD["base"])
    hline(im, 0, T, 12, WOOD["hi"]); hline(im, 0, T, 19, WOOD["dark"])
    for x in (6, 17, 27):
        vline(im, x, 13, 19, WOOD["dark"])
    return im

def timber_arch():
    """Braced timber mine archway 64x64: two posts + lintel + diagonal braces, dark opening."""
    im = new_tile(64, 64)
    rect(im, 8, 12, 56, 62, CAVE_VOID)
    # posts
    for x0 in (4, 52):
        rect(im, x0, 6, x0 + 8, 63, OUTLINE)
        rect(im, x0 + 1, 7, x0 + 7, 62, WOOD["base"])
        vline(im, x0 + 2, 7, 62, WOOD["hi"]); vline(im, x0 + 6, 7, 62, WOOD["dark"])
    # lintel
    rect(im, 1, 2, 63, 13, OUTLINE)
    rect(im, 2, 3, 62, 12, WOOD["base"])
    hline(im, 2, 62, 4, WOOD["hi"]); hline(im, 2, 62, 10, WOOD["dark"])
    # braces
    for k in range(10):
        for t in range(3):
            px(im, 12 + k, 13 + k + t, WOOD["mid"]); px(im, 51 - k, 13 + k + t, WOOD["mid"])
        px(im, 12 + k, 12 + k, OUTLINE); px(im, 51 - k, 12 + k, OUTLINE)
    # bolts
    for (x, y) in [(8, 7), (56, 7)]:
        px(im, x, y, IRON["hi"])
    return im

RAIL = IRON
def _track_h(im, x0, x1, y_top=11):
    # sleepers
    for x in range(x0, x1):
        pass
    for sx in range(2, 32, 8):
        if sx + 4 > x0 and sx < x1:
            a = max(sx, x0); b = min(sx + 4, x1)
            rect(im, a, y_top - 2, b, y_top + 13, OUTLINE)
            rect(im, a, y_top - 1, b, y_top + 12, WOOD["mid"])
            hline(im, a, b, y_top - 1, WOOD["base"])
    for ry in (y_top, y_top + 8):
        rect(im, x0, ry, x1, ry + 3, OUTLINE)
        hline(im, x0, x1, ry + 1, RAIL["hi"])
        hline(im, x0, x1, ry + 2, RAIL["base"])

def _track_v(im, y0, y1):
    for sy in range(2, 32, 8):
        if sy + 4 > y0 and sy < y1:
            a = max(sy, y0); b = min(sy + 4, y1)
            rect(im, 7, a, 25, b, OUTLINE)
            rect(im, 8, a, 24, b, WOOD["mid"])
            hline(im, 8, 24, a, WOOD["base"])
    for rx in (9, 20):
        rect(im, rx, y0, rx + 3, y1, OUTLINE)
        vline(im, rx + 1, y0, y1, RAIL["hi"])
        vline(im, rx + 2, y0, y1, RAIL["base"])

def track(kind):
    im = new_tile()
    if kind == "H": _track_h(im, 0, 32)
    elif kind == "V": _track_v(im, 0, 32)
    elif kind == "end":
        _track_h(im, 0, 26)
        rect(im, 25, 6, 31, 26, OUTLINE); rect(im, 26, 7, 30, 25, WOOD["base"]); vline(im, 26, 7, 25, WOOD["hi"])
        px(im, 28, 12, IRON["hi"]); px(im, 28, 20, IRON["hi"])
    elif kind.startswith("bend_"):
        # bend connecting two sides; draw quarter curves
        sides = {"bend_NE": "TR", "bend_NW": "TL", "bend_SE": "BR", "bend_SW": "BL"}[kind]
        # sleepers radial-ish: simple blocks
        cx = 32 if "E" in sides else 0
        cy = 0 if sides[0] == "T" else 32
        for y in range(T):
            for x in range(T):
                pass
        # sleepers: short ties perpendicular to curve
        for ang in (15, 40, 65):
            a = math.radians(ang)
            for rr in range(6, 27):
                xx = cx + (rr if cx == 0 else -rr) * math.cos(a)
                yy = cy + (rr if cy == 0 else -rr) * math.sin(a)
                for t in (-1, 0, 1):
                    px(im, int(xx + t * math.sin(a)), int(yy - t * math.cos(a)), WOOD["mid"])
        for (r_in, r_out) in ((9, 12), (20, 23)):
            for y in range(T):
                for x in range(T):
                    d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                    if r_in <= d < r_out:
                        px(im, x, y, RAIL["base"])
                    elif r_in - 1 <= d < r_in or r_out <= d < r_out + 1:
                        px(im, x, y, OUTLINE)
            # highlight
            for y in range(T):
                for x in range(T):
                    d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                    if r_in <= d < r_in + 1:
                        px(im, x, y, RAIL["hi"])
    elif kind == "T":
        _track_h(im, 0, 32)
        # branch downward
        _track_v_branch(im)
    return im

def _track_v_branch(im):
    for sy in (24,):
        rect(im, 7, sy, 25, sy + 4, OUTLINE); rect(im, 8, sy, 24, sy + 4, WOOD["mid"])
    for rx in (9, 20):
        rect(im, rx, 21, rx + 3, 32, OUTLINE)
        vline(im, rx + 1, 22, 32, RAIL["hi"]); vline(im, rx + 2, 22, 32, RAIL["base"])

def minecart(wide=False):
    """Side-view wooden minecart with iron straps, wheels and an ore heap (32x32 / 64x32)."""
    W = 64 if wide else 32
    im = new_tile(W, 32)
    x0, x1 = 2, W - 2
    # wheels
    for wx in (x0 + 6, x1 - 7):
        fill_ellipse(im, wx, 26, 4, 4, OUTLINE)
        fill_ellipse(im, wx, 26, 2.6, 2.6, IRON["base"])
        px(im, wx - 1, 25, IRON["hi"]); px(im, wx, 26, IRON["dark"])
    # ore heap rising above the rim
    for y in range(3, 11):
        for x in range(x0 + 3, x1 - 3):
            top = 4 + int(2.5 * abs(math.sin(x * 0.55))) + (2 if abs(x - W / 2) > W * 0.3 else 0)
            if y >= top:
                px(im, x, y, ROCK["mid"] if (x + y) % 3 else ROCK["dark"])
    lumps = [(7, 6, "g"), (13, 4, "i"), (19, 6, "g")] + ([(29, 5, "i"), (36, 4, "g"), (43, 6, "i"), (50, 5, "g")] if wide else [])
    for (ox, oy, c) in lumps:
        col = GOLD if c == "g" else {"hi": (222, 176, 136, 255), "base": (176, 124, 90, 255), "dark": (112, 74, 56, 255)}
        rect(im, ox, oy, ox + 4, oy + 3, col["base"]); px(im, ox, oy, col["hi"]); px(im, ox + 3, oy + 2, col["dark"])
        px(im, ox + 1, oy + 1, col["hi"])
    # body: trapezoid, wider at top
    for y in range(10, 24):
        inset = (y - 10) // 5
        rect(im, x0 + inset, y, x1 - inset, y + 1, WOOD["base"])
        px(im, x0 + inset, y, OUTLINE); px(im, x1 - inset - 1, y, OUTLINE)
        if x1 - inset - 3 > x0 + inset:
            px(im, x1 - inset - 2, y, WOOD["mid"])
    # planks
    for x in range(x0 + 5, x1 - 4, 5):
        for y in range(12, 23):
            if im.getpixel((x, y))[:3] == WOOD["base"][:3]:
                px(im, x, y, WOOD["dark"])
    # rim
    rect(im, x0 - 1, 9, x1 + 1, 12, OUTLINE)
    rect(im, x0, 10, x1, 11, IRON["base"]); hline(im, x0, x1, 10, IRON["hi"])
    # iron straps
    for sx in (x0 + 4, x1 - 6):
        for y in range(12, 23):
            inset = (y - 10) // 5
            if sx > x0 + inset and sx < x1 - inset - 1:
                px(im, sx, y, IRON["dark"]); px(im, sx + 1, y, IRON["base"])
    # bottom edge & axle bar
    for x in range(x0 + 2, x1 - 2):
        if im.getpixel((x, 23))[3]:
            px(im, x, 23, OUTLINE)
    rect(im, x0 + 5, 24, x1 - 5, 26, IRON["dark"])
    return add_outline(im)

def bridge_h_part(part):
    """Horizontal rope/plank bridge across chasm, 3x1 pieces L/M/R (drawn over chasm)."""
    im = new_tile()
    # planks
    rect(im, 0, 7, T, 26, WOOD["base"])
    for x in range(0, T, 5):
        vline(im, x, 8, 25, WOOD["dark"])
        vline(im, x + 1, 8, 25, WOOD["hi"])
    hline(im, 0, T, 7, OUTLINE); hline(im, 0, T, 25, OUTLINE)
    # rope rails
    for y in (4, 28):
        hline(im, 0, T, y, (214, 190, 140, 255))
        hline(im, 0, T, y + 1, (150, 120, 80, 255))
    if part == "L":
        rect(im, 0, 2, 4, 31, OUTLINE); rect(im, 1, 3, 3, 30, WOOD["base"]); vline(im, 1, 3, 30, WOOD["hi"])
    if part == "R":
        rect(im, 28, 2, 32, 31, OUTLINE); rect(im, 29, 3, 31, 30, WOOD["base"]); vline(im, 29, 3, 30, WOOD["hi"])
    return im

def bridge_v_part(part):
    im = new_tile()
    rect(im, 7, 0, 26, T, WOOD["base"])
    for y in range(0, T, 5):
        hline(im, 8, 25, y, WOOD["dark"])
        hline(im, 8, 25, y + 1, WOOD["hi"])
    vline(im, 7, 0, T, OUTLINE); vline(im, 25, 0, T, OUTLINE)
    for x in (4, 28):
        vline(im, x, 0, T, (214, 190, 140, 255))
        vline(im, x - 1 if x == 28 else x + 1, 0, T, (150, 120, 80, 255))
    if part == "T":
        rect(im, 2, 0, 31, 4, OUTLINE); rect(im, 3, 1, 30, 3, WOOD["base"]); hline(im, 3, 30, 1, WOOD["hi"])
    if part == "B":
        rect(im, 2, 28, 31, 32, OUTLINE); rect(im, 3, 29, 30, 31, WOOD["base"]); hline(im, 3, 30, 29, WOOD["hi"])
    return im

def stalagmite(tall=False):
    H = 64 if tall else 32
    im = new_tile(32, H)
    base_y = H - 3
    top = 6 if tall else 5
    for y in range(top, base_y):
        t = (y - top) / (base_y - top)
        hw = 1.5 + t * (7 if tall else 8)
        cx = 16 + (1.5 * math.sin(t * 3) if tall else 0)
        for x in range(int(cx - hw), int(cx + hw) + 1):
            col = ROCK["base"]
            if x < cx - hw * 0.4: col = ROCK["hi"]
            elif x > cx + hw * 0.35: col = ROCK["dark"]
            px(im, x, y, col)
    # base mound
    fill_ellipse(im, 16, base_y, 11, 3, ROCK["mid"])
    px(im, 16, top, ROCK["hi"])
    im = add_outline(im)
    return im

def crystal_formation(pal, tall=False):
    H = 64 if tall else 32
    im = new_tile(32, H)
    base = H - 3
    def shard(cx, by, h, w, lean=0):
        for k in range(h):
            t = k / h
            ww = w * (1 - t * 0.8)
            cc = cx + lean * t
            for x in range(int(cc - ww), int(cc + ww) + 1):
                col = pal["base"]
                if x < cc - ww * 0.3: col = pal["hi"]
                elif x > cc + ww * 0.3: col = pal["mid"]
                px(im, x, by - k, col)
        px(im, int(cx + lean), by - h, pal["hi"])
    shard(16, base, int(H * 0.75), 5)
    shard(8, base, int(H * 0.45), 4, -2)
    shard(24, base, int(H * 0.5), 4, 2)
    fill_ellipse(im, 16, base, 12, 3, ROCK["dark"])
    im = add_outline(im)
    # sparkle
    return im

def ore_vein_rock(kind="gold"):
    im = new_tile()
    fill_ellipse(im, 16, 20, 12, 9, ROCK["mid"])
    fill_ellipse(im, 14, 17, 9, 6, ROCK["base"])
    col = GOLD if kind == "gold" else {"hi": (214, 170, 130, 255), "base": (170, 120, 86, 255), "dark": (110, 72, 54, 255)}
    for (x, y) in [(10, 16), (17, 14), (20, 20), (13, 22), (23, 17)]:
        rect(im, x, y, x + 3, y + 2, col["base"]); px(im, x, y, col["hi"]); px(im, x + 2, y + 1, col["dark"])
    return add_outline(im)

def rock_pile():
    im = new_tile()
    for (cx, cy, r) in [(10, 22, 6), (21, 23, 6), (16, 16, 6)]:
        fill_ellipse(im, cx, cy, r, r * 0.8, ROCK["mid"])
        fill_ellipse(im, cx - 1, cy - 1, r * 0.6, r * 0.45, ROCK["base"])
        px(im, cx - 2, cy - 2, ROCK["hi"])
    return add_outline(im)

def cave_mushroom(pal=CRYSTAL_T):
    im = new_tile()
    for (cx, by, h, w) in [(11, 28, 12, 6), (21, 29, 9, 5), (16, 24, 7, 4)]:
        rect(im, cx - 1, by - h + 3, cx + 2, by, CREAM_CLOTH["base"])
        vline(im, cx + 1, by - h + 3, by, CREAM_CLOTH["dark"])
        fill_ellipse(im, cx, by - h + 3, w, w * 0.6, pal["mid"])
        fill_ellipse(im, cx, by - h + 2, w - 1, w * 0.45, pal["base"])
        px(im, cx - 1, by - h + 1, pal["hi"])
        for dx in (-2, 2):
            px(im, cx + dx, by - h + 3, pal["hi"])
    return add_outline(im)

def hanging_lantern():
    im = new_tile()
    vline(im, 16, 0, 8, IRON["dark"]); vline(im, 15, 0, 8, IRON["base"])
    rect(im, 10, 8, 23, 11, OUTLINE); rect(im, 11, 9, 22, 10, IRON["base"])
    rect(im, 10, 11, 23, 26, OUTLINE)
    rect(im, 12, 12, 21, 25, FLAME["mid"])
    rect(im, 13, 14, 20, 23, FLAME["hi"])
    rect(im, 15, 16, 18, 21, FLAME["core"])
    vline(im, 16, 12, 25, IRON["dark"])
    rect(im, 10, 26, 23, 29, OUTLINE); rect(im, 11, 27, 22, 28, IRON["base"])
    return im

def pickaxe_crate():
    im = new_tile()
    # crate
    rect(im, 3, 14, 22, 30, OUTLINE); rect(im, 4, 15, 21, 29, WOOD["base"])
    hline(im, 4, 21, 15, WOOD["hi"]); hline(im, 4, 21, 22, WOOD["dark"])
    vline(im, 12, 15, 29, WOOD["dark"])
    # pickaxe leaning
    for k in range(20):
        px(im, 14 + k // 3, 28 - k, WOOD["base"]); px(im, 15 + k // 3, 28 - k, WOOD["dark"])
    for k in range(-6, 7):
        px(im, 21 + k, 7 + abs(k) // 2, IRON["base"])
        px(im, 21 + k, 6 + abs(k) // 2, IRON["hi"])
    return add_outline(im)

def rubble():
    im = new_tile()
    for (cx, cy, r) in [(8, 24, 4), (16, 26, 5), (24, 23, 4), (13, 20, 3), (20, 19, 3)]:
        fill_ellipse(im, cx, cy, r, r * 0.75, ROCK["mid"])
        px(im, cx - 1, cy - 1, ROCK["hi"])
    return add_outline(im)

# ---------------------------------------------------------------- assemble
def build():
    sheet = Image.new("RGBA", (512, 384), TRANSP)
    rock = [make_rock_floor(i) for i in range(3)]
    slate = [make_slate_floor(i) for i in range(3)]
    pool = [make_pool(i) for i in range(3)]
    chasm = make_chasm()
    names = {}
    for i in range(3): paste_tile_opaque(sheet, rock[i], i, 0)
    for i in range(3): paste_tile_opaque(sheet, slate[i], 3 + i, 0)
    for i in range(3): paste_tile_opaque(sheet, pool[i], 6 + i, 0)
    paste_tile_opaque(sheet, chasm, 9, 0)
    paste_13(sheet, 0, 1, rock[0], slate[0], "rock_slate")
    paste_13(sheet, 5, 1, rock[0], pool[0], "rock_pool")
    paste_13(sheet, 10, 1, rock[0], chasm, "rock_chasm")
    # caps rows 4-6 cols 0-4
    caps, inner = cap_set()
    for (dc, dr), t in caps.items(): paste_tile_opaque(sheet, t, dc, 4 + dr)
    for i, n in enumerate(["iTL", "iTR", "iBL", "iBR"]):
        paste_tile_opaque(sheet, inner[n], 3 + i % 2, 4 + i // 2)
    # wall faces rows 4-5 cols 5-12
    faces = [wall_plain(), wall_cracked(), wall_mossy(), wall_crystal(CRYSTAL_V), wall_crystal(CRYSTAL_T), wall_overhang(), wall_left_edge(), wall_right_edge()]
    for i, f in enumerate(faces): paste_tile_opaque(sheet, f, 5 + i, 4)
    bases = [wall_base(), wall_mossy(), wall_crystal(CRYSTAL_V)]
    for i, f in enumerate(bases): paste_tile_opaque(sheet, f, 5 + i, 5)
    paste_tile_opaque(sheet, cave_arch_top(), 8, 5)
    paste_tile_opaque(sheet, cave_arch_side_variant(), 9, 5)
    paste_tile_opaque(sheet, cave_exit_bottom(rock[0]), 10, 5)
    paste_tile_opaque(sheet, cave_steps(rock[0]), 11, 5)
    paste_tile(sheet, wood_ladder(rock[0]), 12, 5)
    # openings cont.
    # mine props
    paste_tile(sheet, timber_post(), 0, 7)
    paste_tile(sheet, timber_post(), 1, 7)
    paste_tile(sheet, timber_beam_h(), 2, 7)
    paste_tile(sheet, timber_arch(), 3, 7)
    for i, k in enumerate(["H", "V", "bend_NE", "bend_NW", "bend_SE", "bend_SW", "T", "end"]):
        paste_tile(sheet, track(k), 5 + i, 7)
    paste_tile(sheet, minecart(False), 13, 7)
    paste_tile(sheet, minecart(True), 14, 7)
    # row 8-10
    for i, p in enumerate(["L", "M", "R"]):
        paste_tile(sheet, bridge_h_part(p), 5 + i, 8)
    for i, p in enumerate(["T", "M", "B"]):
        paste_tile(sheet, bridge_v_part(p), 8, 8 + i)
    paste_tile(sheet, stalagmite(False), 9, 8)
    paste_tile(sheet, stalagmite(True), 10, 8)
    paste_tile(sheet, crystal_formation(CRYSTAL_V, True), 11, 8)
    paste_tile(sheet, crystal_formation(CRYSTAL_T, True), 12, 8)
    paste_tile(sheet, crystal_formation(CRYSTAL_V, False), 13, 8)
    paste_tile(sheet, crystal_formation(CRYSTAL_T, False), 14, 8)
    paste_tile(sheet, ore_vein_rock("gold"), 15, 8)
    paste_tile(sheet, ore_vein_rock("iron"), 15, 9)
    paste_tile(sheet, rock_pile(), 9, 9)
    paste_tile(sheet, cave_mushroom(CRYSTAL_T), 13, 9)
    paste_tile(sheet, cave_mushroom(CRYSTAL_V), 14, 9)
    paste_tile(sheet, hanging_lantern(), 15, 10)
    paste_tile(sheet, pickaxe_crate(), 9, 10)
    paste_tile(sheet, rubble(), 10, 10)
    sheet = enforce_hard_alpha(sheet)
    sheet.save(OUT)
    print("saved", OUT, sheet.size)
    return sheet

if __name__ == "__main__":
    s = build()
    bg = Image.new("RGBA", s.size, (60, 56, 70, 255)); bg.alpha_composite(s)
    bg.resize((s.width * 2, s.height * 2), Image.NEAREST).save("/tmp/cav2x.png")
