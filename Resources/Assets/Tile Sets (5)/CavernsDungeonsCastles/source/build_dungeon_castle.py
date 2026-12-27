"""Generate final/dungeon_castle.png - Dungeons & castle interiors (32x32 units)."""
import math
import numpy as np
from PIL import Image
from cdc_palette import *

OUT = "/workspace/qualia_out/tilesets/caverns_dungeons_castles/final/dungeon_castle.png"

# ------------------------------------------------------------ floors
def dungeon_flagstone(variant=0):
    im = new_tile(bg=DUNGEON["mortar"])
    rows_def = [[(0, 16), (16, 16)], [(0, 8), (8, 16), (24, 8)]]
    tones = [DUNGEON["base"], DUNGEON["mid"], DUNGEON["base"], DUNGEON["hi"]]
    for ri, blocks in enumerate(rows_def):
        y0 = ri * 16
        for bi, (x0, bw) in enumerate(blocks):
            tone = tones[(ri * 2 + bi + variant) % 4]
            ix0, ix1 = x0 + 1, x0 + bw - 1
            # wrapped block: row1 first/last are halves of one block -> no mortar at x=0/32
            if ri == 1 and bi == 0: ix0 = 0
            if ri == 1 and bi == len(blocks) - 1: ix1 = T
            rect(im, ix0, y0 + 1, ix1, y0 + 15, tone)
            hline(im, ix0, ix1, y0 + 1, DUNGEON["hi"] if tone != DUNGEON["hi"] else DUNGEON["base"])
            hline(im, ix0, ix1, y0 + 14, DUNGEON["dark"])
            for y in range(y0 + 3, y0 + 13):
                for x in range(ix0 + 1, ix1 - 1):
                    r = h2(x, y, 70 + variant * 5)
                    if r > 0.95: px(im, x, y, DUNGEON["hi"])
                    elif r < 0.05: px(im, x, y, DUNGEON["dark"])
    # cracks
    cracks = {0: [], 1: [[(5, 4), (7, 6), (8, 9), (10, 11)]], 2: [[(20, 19), (22, 21), (22, 24), (24, 26)], [(4, 20), (6, 22)]]}
    for cr in cracks[variant % 3]:
        for (x, y) in cr:
            px(im, x, y, DUNGEON["deep"])
    # moss patches in mortar / corners
    moss = {0: [(15, 15), (31, 0)], 1: [(0, 16), (16, 31), (24, 15)], 2: [(8, 0), (31, 16), (15, 31)]}
    for (mx, my) in moss[variant % 3]:
        for dx, dy in [(0, 0), (1, 0), (0, 1), (-1, 0), (2, 1), (1, -1)]:
            px(im, (mx + dx) % T, (my + dy) % T, MOSS["dark"] if (dx + dy) % 2 else MOSS["base"])
    return im

def marble(variant=0):
    """variant 0 cream-slate marble, 1 grand checkerboard, 2 inlaid border (subtle inlay grid)."""
    if variant == 1:
        im = new_tile(bg=MARBLE["seam"])
        for gy in range(2):
            for gx in range(2):
                light = (gx + gy) % 2 == 0
                x0, y0 = gx * 16, gy * 16
                base = MARBLE["base"] if light else (96, 100, 124, 255)
                hi = MARBLE["hi"] if light else (124, 128, 152, 255)
                dk = MARBLE["dark"] if light else (70, 72, 96, 255)
                rect(im, x0 + 1, y0 + 1, x0 + 15, y0 + 15, base)
                hline(im, x0 + 1, x0 + 15, y0 + 1, hi); vline(im, x0 + 1, y0 + 1, y0 + 15, hi)
                hline(im, x0 + 1, x0 + 15, y0 + 14, dk); vline(im, x0 + 14, y0 + 2, y0 + 15, dk)
                if light:
                    for k in range(6):
                        px(im, x0 + 4 + k, y0 + 9 - k // 2, MARBLE["mid"])
        return im
    im = new_tile(bg=MARBLE["seam"])
    # 2x2 slabs of 16px
    for gy in range(2):
        for gx in range(2):
            x0, y0 = gx * 16, gy * 16
            rect(im, x0 + 1, y0 + 1, x0 + 16, y0 + 16, MARBLE["base"])
            hline(im, x0 + 1, x0 + 16, y0 + 1, MARBLE["hi"])
            vline(im, x0 + 1, y0 + 1, y0 + 16, MARBLE["hi"])
    # marble veins (periodic-ish, kept away from nothing; veins may cross seams -> fine)
    for gy in range(2):
        for gx in range(2):
            ox, oy = gx * 16, gy * 16
            for k in range(9):
                x = ox + 3 + k
                y = oy + 4 + int(2.2 * math.sin(k * 0.8 + gx + gy * 2))
                px(im, x, y, MARBLE["mid"])
    if variant == 2:
        # inlaid dark border lines forming a diamond lattice accent
        for gy in range(2):
            for gx in range(2):
                ox, oy = gx * 16 + 8, gy * 16 + 8
                for k in range(-4, 5):
                    for (dx, dy) in [(k, 4 - abs(k)), (k, -(4 - abs(k)))]:
                        px(im, ox + dx, oy + dy, (120, 110, 130, 255))
                px(im, ox, oy, GOLD["dark"])
    return im

# ------------------------------------------------------------ carpets
def carpet_3x3(main, trim):
    tiles = {}
    for dr in range(3):
        for dc in range(3):
            im = new_tile()
            x0 = 3 if dc == 0 else 0
            x1 = 29 if dc == 2 else 32
            y0 = 3 if dr == 0 else 0
            y1 = 29 if dr == 2 else 32
            rect(im, x0, y0, x1, y1, main["base"])
            for y in range(y0, y1):
                for x in range(x0, x1):
                    if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                        px(im, x, y, main["mid"])
            if dr == 0:
                hline(im, x0, x1, y0, OUTLINE)
                hline(im, x0, x1, y0 + 1, main["hi"])
                hline(im, x0 + (3 if dc == 0 else 0), x1 - (3 if dc == 2 else 0), y0 + 3, trim["hi"])
                hline(im, x0 + (3 if dc == 0 else 0), x1 - (3 if dc == 2 else 0), y0 + 4, trim["base"])
            if dr == 2:
                hline(im, x0, x1, y1 - 1, OUTLINE)
                hline(im, x0, x1, y1 - 2, main["dark"])
                hline(im, x0 + (3 if dc == 0 else 0), x1 - (3 if dc == 2 else 0), y1 - 5, trim["base"])
                hline(im, x0 + (3 if dc == 0 else 0), x1 - (3 if dc == 2 else 0), y1 - 4, trim["hi"])
            if dc == 0:
                vline(im, x0, y0, y1, OUTLINE)
                vline(im, x0 + 1, y0, y1, main["hi"])
                vline(im, x0 + 3, y0 + (3 if dr == 0 else 0), y1 - (3 if dr == 2 else 0), trim["hi"])
                vline(im, x0 + 4, y0 + (3 if dr == 0 else 0), y1 - (3 if dr == 2 else 0), trim["base"])
            if dc == 2:
                vline(im, x1 - 1, y0, y1, OUTLINE)
                vline(im, x1 - 2, y0, y1, main["dark"])
                vline(im, x1 - 4, y0 + (3 if dr == 0 else 0), y1 - (3 if dr == 2 else 0), trim["base"])
                vline(im, x1 - 5, y0 + (3 if dr == 0 else 0), y1 - (3 if dr == 2 else 0), trim["hi"])
            if dc == 1 and dr == 1:
                for k in range(-6, 7):
                    for (dx, dy) in [(k, 6 - abs(k)), (k, -(6 - abs(k)))]:
                        px(im, 16 + dx, 16 + dy, trim["base"])
                rect(im, 14, 14, 18, 18, trim["hi"])
                px(im, 15, 15, trim["hi"])
            tiles[(dc, dr)] = im
    return tiles

def runner_h(main, trim, part):
    """Horizontal runner strip, 1 tile tall; part L/M/R (ends) ."""
    im = new_tile()
    x0 = 3 if part == "L" else 0
    x1 = 29 if part == "R" else 32
    rect(im, x0, 5, x1, 27, main["base"])
    for y in range(5, 27):
        for x in range(x0, x1):
            if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                px(im, x, y, main["mid"])
    hline(im, x0, x1, 5, OUTLINE); hline(im, x0, x1, 6, main["hi"])
    hline(im, x0, x1, 8, trim["base"])
    hline(im, x0, x1, 26, OUTLINE); hline(im, x0, x1, 25, main["dark"])
    hline(im, x0, x1, 23, trim["base"])
    if part == "L":
        vline(im, x0, 5, 27, OUTLINE)
        for fy in range(8, 25, 3): hline(im, 0, 3, fy, trim["base"])
    if part == "R":
        vline(im, x1 - 1, 5, 27, OUTLINE)
        for fy in range(8, 25, 3): hline(im, 29, 32, fy, trim["base"])
    return im

def runner_v(main, trim, part):
    im = new_tile()
    y0 = 3 if part == "T" else 0
    y1 = 29 if part == "B" else 32
    rect(im, 5, y0, 27, y1, main["base"])
    for y in range(y0, y1):
        for x in range(5, 27):
            if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                px(im, x, y, main["mid"])
    vline(im, 5, y0, y1, OUTLINE); vline(im, 6, y0, y1, main["hi"]); vline(im, 8, y0, y1, trim["base"])
    vline(im, 26, y0, y1, OUTLINE); vline(im, 25, y0, y1, main["dark"]); vline(im, 23, y0, y1, trim["base"])
    if part == "T":
        hline(im, 5, 27, y0, OUTLINE)
        for fx in range(8, 25, 3): vline(im, fx, 0, 3, trim["base"])
    if part == "B":
        hline(im, 5, 27, y1 - 1, OUTLINE)
        for fx in range(8, 25, 3): vline(im, fx, 29, 32, trim["base"])
    return im

# ------------------------------------------------------------ walls
def brick_fill(im, pal, mortar, course=8, blen=16, shade_top=False):
    for y in range(T):
        ri = y // course
        for x in range(T):
            bx = (x + (ri % 2) * (blen // 2)) % blen
            if y % course == 0 or bx == 0:
                col = mortar
            elif y % course == 1:
                col = pal["hi"]
            elif y % course == course - 1:
                col = pal["dark"]
            else:
                col = pal["base"] if ((x + (ri % 2) * 8) // blen + ri) % 2 == 0 else pal["mid"]
            px(im, x, y, col)

def dung_wall(kind="plain"):
    im = new_tile()
    brick_fill(im, DUNGEON, DUNGEON["mortar"])
    if kind == "mossy":
        for (mx, my, w, h) in [(2, 8, 8, 5), (18, 16, 10, 5), (9, 25, 7, 4), (25, 2, 6, 4)]:
            for y in range(my, min(T, my + h)):
                for x in range(mx, min(T, mx + w)):
                    if h2(x, y, 4) > 0.2:
                        px(im, x, y, MOSS["base"] if h2(x, y, 8) > 0.4 else MOSS["dark"])
            hline(im, mx, min(T, mx + w), my, MOSS["hi"])
    elif kind == "chains":
        for cx in (9, 22):
            for y in range(0, 24):
                if (y // 3) % 2 == 0:
                    px(im, cx, y, IRON["hi"]); px(im, cx + 1, y, IRON["base"])
                else:
                    px(im, cx - 1, y, IRON["base"]); px(im, cx + 2, y, IRON["dark"])
            # shackle ring
            fill_ellipse(im, cx + 0.5, 26, 3, 3, IRON["base"])
            fill_ellipse(im, cx + 0.5, 26, 1.5, 1.5, DUNGEON["mid"])
        rect(im, 6, 0, 12, 2, IRON["dark"]); rect(im, 19, 0, 25, 2, IRON["dark"])
    elif kind == "ring":
        rect(im, 12, 4, 20, 7, IRON["dark"])
        fill_ellipse(im, 16, 13, 6, 6, OUTLINE)
        fill_ellipse(im, 16, 13, 5, 5, IRON["base"])
        fill_ellipse(im, 16, 13, 3, 3, DUNGEON["mid"])
        px(im, 13, 10, IRON["hi"])
    elif kind == "grate":
        rect(im, 6, 5, 26, 22, OUTLINE)
        rect(im, 7, 6, 25, 21, (16, 13, 22, 255))
        for x in range(9, 25, 4):
            vline(im, x, 6, 21, IRON["base"]); vline(im, x + 1, 6, 21, IRON["dark"])
        hline(im, 7, 25, 13, IRON["base"])
        # stone frame highlight
        hline(im, 5, 27, 4, DUNGEON["hi"]); hline(im, 5, 27, 22, DUNGEON["dark"])
    elif kind == "top":
        hline(im, 0, T, 0, OUTLINE); hline(im, 0, T, 1, DUNGEON["hi"])
    return im

def ashlar_fill(im, pal=ASHLAR):
    course = 8; blen = 16
    for y in range(T):
        ri = y // course
        for x in range(T):
            bx = (x + (ri % 2) * (blen // 2)) % blen
            if y % course == 0 or bx == 0:
                col = pal["mortar"]
            elif y % course == 1 or bx == 1:
                col = pal["hi"]
            elif y % course == course - 1:
                col = pal["mid"]
            else:
                col = pal["base"]
            px(im, x, y, col)

def castle_wall(kind="plain"):
    im = new_tile()
    ashlar_fill(im)
    if kind == "pilaster":
        rect(im, 10, 0, 22, T, OUTLINE)
        rect(im, 11, 0, 21, T, ASHLAR["base"])
        vline(im, 12, 0, T, ASHLAR["hi"]); vline(im, 14, 0, T, ASHLAR["hi"])
        vline(im, 17, 0, T, ASHLAR["mid"]); vline(im, 19, 0, T, ASHLAR["dark"])
        for y in range(0, T, 8):
            hline(im, 11, 21, y, ASHLAR["mortar"])
        # capital bands
        rect(im, 8, 0, 24, 4, OUTLINE); rect(im, 9, 1, 23, 3, ASHLAR["hi"])
        rect(im, 8, 28, 24, 32, OUTLINE); rect(im, 9, 29, 23, 31, ASHLAR["mid"])
    elif kind == "arch":
        for y in range(4, T):
            for x in range(T):
                if y < 16:
                    d = math.hypot(x + 0.5 - 16, y + 0.5 - 16)
                    inside = d < 9; rim = 9 <= d < 12
                else:
                    inside = 7 <= x <= 24; rim = x in (4, 5, 6, 25, 26, 27)
                if inside:
                    px(im, x, y, ASHLAR["dark"] if y > 24 else ASHLAR["mid"])
                elif rim:
                    px(im, x, y, ASHLAR["hi"] if (x + y) % 6 else ASHLAR["mortar"])
        for y in range(3, T):
            for x in range(T):
                c = im.getpixel((x, y))[:3]
                if c in (ASHLAR["dark"][:3], ASHLAR["mid"][:3]) and y >= 4:
                    for nx, ny in ((x+1, y), (x-1, y), (x, y-1)):
                        if 0 <= nx < T and 0 <= ny < T:
                            cc = im.getpixel((nx, ny))[:3]
                            if cc not in (ASHLAR["dark"][:3], ASHLAR["mid"][:3], OUTLINE[:3], ASHLAR["hi"][:3]):
                                pass
        # inner shadow
        for y in range(16, T):
            px(im, 7, y, ASHLAR["deep"])
        hline(im, 7, 25, 31, ASHLAR["deep"])
    return im

def stained_glass(theme="royal"):
    """32x64 tall gothic stained-glass window set in castle wall."""
    im = new_tile(32, 64)
    ashlar_fill(im)
    lower = im.crop((0, 0, 32, 32)); ashlar_fill(lower)
    im.paste(lower, (0, 32))
    # stone surround
    for y in range(4, 60):
        for x in range(4, 28):
            if y < 16:
                d = math.hypot(x + 0.5 - 16, y + 0.5 - 16)
                inside = d < 10; frame = 10 <= d < 12.5
            else:
                inside = 6 <= x <= 25; frame = x in (4, 5, 26, 27) or y >= 58
            if frame:
                px(im, x, y, ASHLAR["hi"] if x < 16 else ASHLAR["mid"])
            elif inside:
                px(im, x, y, OUTLINE)
    panes = [SAPPHIRE, CRIMSON, {"base": (226, 180, 60, 255), "hi": (255, 226, 120, 255)}, CRYSTAL_T, CRYSTAL_V, {"base": (70, 150, 80, 255), "hi": (120, 200, 110, 255)}]
    for y in range(5, 58):
        for x in range(6, 26):
            if im.getpixel((x, y))[:3] == OUTLINE[:3]:
                gx = (x - 6) // 5; gy = (y - 5) // 7
                p = panes[(gx * 2 + gy + (1 if theme == "alt" else 0)) % len(panes)]
                col = p["base"]
                if (x - 6) % 5 == 0 or (y - 5) % 7 == 0:
                    col = OUTLINE
                elif (x - 6) % 5 == 1:
                    col = p.get("hi", p["base"])
                px(im, x, y, col)
    # central rose motif
    fill_ellipse(im, 16, 30, 4, 5, OUTLINE)
    fill_ellipse(im, 16, 30, 3, 4, GOLD["base"])
    px(im, 15, 28, GOLD["hi"])
    return im

def banner(pal, emblem="diamond"):
    im = new_tile(32, 64)
    ashlar_fill(im); lower = new_tile(); ashlar_fill(lower); im.paste(lower, (0, 32))
    # rod
    rect(im, 4, 4, 28, 7, OUTLINE); rect(im, 5, 5, 27, 6, GOLD["base"])
    px(im, 4, 5, GOLD["hi"]); px(im, 27, 5, GOLD["hi"])
    # cloth with pointed bottom
    for y in range(7, 52):
        rect(im, 7, y, 25, y + 1, pal["base"])
        px(im, 7, y, OUTLINE); px(im, 24, y, OUTLINE)
        vline(im, 8, y, y + 1, pal["hi"])
        vline(im, 22, y, y + 1, pal["dark"])
    for k in range(9):
        y = 52 + k
        rect(im, 7 + k, y, 25 - k, y + 1, pal["base"])
        px(im, 7 + k, y, OUTLINE); px(im, 24 - k, y, OUTLINE)
    px(im, 16, 60, OUTLINE)
    # emblem
    for k in range(-5, 6):
        for (dx, dy) in [(k, 5 - abs(k)), (k, -(5 - abs(k)))]:
            px(im, 16 + dx, 26 + dy, GOLD["base"])
    rect(im, 14, 24, 18, 28, GOLD["hi"])
    return im

# ------------------------------------------------------------ wall caps
def cap_set(pal, void=VOID_BG, rim=10):
    tiles = {}
    for dr in range(3):
        for dc in range(3):
            im = new_tile(bg=void)
            if dc == 1 and dr == 1:
                tiles[(dc, dr)] = im; continue
            def hbar(y0):
                x0 = 32 - rim if dc == 0 else 0
                x1 = rim if dc == 2 else 32
                rect(im, x0, y0, x1, y0 + rim, OUTLINE)
                hline(im, x0, x1, y0 + 1, pal["hi"])
                rect(im, x0, y0 + 2, x1, y0 + rim - 2, pal["base"])
                hline(im, x0, x1, y0 + rim - 2, pal["dark"])
            def vbar(x0):
                y0 = 32 - rim if dr == 0 else 0
                y1 = rim if dr == 2 else 32
                rect(im, x0, y0, x0 + rim, y1, OUTLINE)
                vline(im, x0 + 1, y0, y1, pal["hi"])
                rect(im, x0 + 2, y0, x0 + rim - 2, y1, pal["base"])
                vline(im, x0 + rim - 2, y0, y1, pal["dark"])
            if dr == 0: hbar(32 - rim)
            if dr == 2: hbar(0)
            if dc == 0: vbar(32 - rim)
            if dc == 2: vbar(0)
            # corner fill
            if dc in (0, 2) and dr in (0, 2):
                x0 = 32 - rim if dc == 0 else 0
                y0 = 32 - rim if dr == 0 else 0
                rect(im, x0 + 1, y0 + 1, x0 + rim - 1, y0 + rim - 1, pal["base"])
                px(im, x0 + 2, y0 + 2, pal["hi"])
            tiles[(dc, dr)] = im
    inner = {}
    for nm, (dc, dr) in {"iTL": (0, 0), "iTR": (1, 0), "iBL": (0, 1), "iBR": (1, 1)}.items():
        im = new_tile(bg=void)
        # inner corner: cap occupies the corner square rim x rim at the named corner
        x0 = 0 if dc == 0 else 32 - rim
        y0 = 0 if dr == 0 else 32 - rim
        rect(im, x0, y0, x0 + rim, y0 + rim, pal["base"])
        box_outline(im, x0, y0, x0 + rim, y0 + rim, OUTLINE)
        inner[nm] = im
    return tiles, inner

# ------------------------------------------------------------ prison bars & doors
def bars_h(kind="mid"):
    im = new_tile()
    # horizontal rails top and bottom with vertical bars
    rect(im, 0, 4, 32, 28, (18, 15, 24, 255))
    for x in range(2, 32, 5):
        rect(im, x, 4, x + 2, 28, IRON["base"]); vline(im, x, 4, 28, IRON["hi"])
    rect(im, 0, 3, 32, 7, OUTLINE); rect(im, 0, 4, 32, 6, IRON["base"]); hline(im, 0, 32, 4, IRON["hi"])
    rect(im, 0, 25, 32, 29, OUTLINE); rect(im, 0, 26, 32, 28, IRON["base"]); hline(im, 0, 32, 26, IRON["hi"])
    return im

def bars_v():
    im = new_tile()
    rect(im, 11, 0, 21, 32, (18, 15, 24, 255))
    rect(im, 12, 0, 15, 32, IRON["base"]); vline(im, 12, 0, 32, IRON["hi"])
    rect(im, 17, 0, 20, 32, IRON["base"]); vline(im, 17, 0, 32, IRON["hi"])
    for y in range(3, 32, 8):
        rect(im, 10, y, 22, y + 2, IRON["dark"])
    vline(im, 10, 0, 32, OUTLINE); vline(im, 21, 0, 32, OUTLINE)
    return im

def bars_corner(which):
    im = bars_h()
    v = bars_v()
    # merge vertical run
    for y in range(32):
        for x in range(32):
            p = v.getpixel((x, y))
            if p[3] and not (11 <= x < 21 and False):
                if p[:3] != (18, 15, 24):
                    im.putpixel((x, y), p)
                elif im.getpixel((x, y))[3] == 0:
                    im.putpixel((x, y), p)
    return im

def cell_door(opened=False):
    im = bars_h()
    if not opened:
        rect(im, 8, 2, 25, 30, OUTLINE)
        rect(im, 9, 3, 24, 29, (18, 15, 24, 255))
        for x in range(11, 24, 4):
            rect(im, x, 4, x + 2, 28, IRON["base"]); vline(im, x, 4, 28, IRON["hi"])
        rect(im, 9, 14, 24, 17, IRON["dark"])
        rect(im, 20, 18, 23, 22, GOLD["dark"]); px(im, 21, 19, GOLD["hi"])
    else:
        # door swung open: bars folded to left side
        rect(im, 8, 2, 25, 30, (18, 15, 24, 255))
        for y in range(3, 30):
            px(im, 8, y, OUTLINE)
        rect(im, 9, 3, 14, 29, IRON["dark"])
        vline(im, 10, 3, 29, IRON["hi"])
        hline(im, 8, 25, 2, OUTLINE); hline(im, 8, 25, 29, OUTLINE)
    return im

def dungeon_door(opened=False):
    im = new_tile(32, 64)
    brick_fill(im, DUNGEON, DUNGEON["mortar"])
    low = new_tile(); brick_fill(low, DUNGEON, DUNGEON["mortar"]); im.paste(low, (0, 32))
    # stone frame
    rect(im, 3, 8, 29, 64, OUTLINE)
    for y in range(8, 20):
        for x in range(3, 29):
            if math.hypot(x + 0.5 - 16, y + 0.5 - 20) > 13:
                px(im, x, y, DUNGEON["base"])
    if not opened:
        for y in range(10, 64):
            for x in range(5, 27):
                if y < 20 and math.hypot(x + 0.5 - 16, y + 0.5 - 20) > 11:
                    continue
                px(im, x, y, WOOD["base"] if (x // 4) % 2 == 0 else WOOD["mid"])
                if x % 4 == 0: px(im, x, y, WOOD["dark"])
        for y in (24, 40, 56):
            rect(im, 5, y, 27, y + 3, IRON["dark"]); hline(im, 5, 27, y, IRON["base"])
            for x in (7, 16, 24): px(im, x, y + 1, IRON["hi"])
        rect(im, 21, 42, 24, 46, GOLD["dark"]); px(im, 22, 43, GOLD["hi"])
    else:
        rect(im, 5, 10, 27, 64, (14, 11, 20, 255))
        for y in range(10, 20):
            for x in range(5, 27):
                if math.hypot(x + 0.5 - 16, y + 0.5 - 20) > 11:
                    px(im, x, y, DUNGEON["base"])
        # door slab swung to side
        for y in range(14, 64):
            rect(im, 5, y, 10, y + 1, WOOD["dark"])
        vline(im, 6, 14, 64, WOOD["mid"])
    return im

def portcullis(opened=False):
    im = new_tile(64, 64)
    # stone arch frame
    for y in range(64):
        for x in range(64):
            px(im, x, y, ASHLAR["base"])
    ash = new_tile(64, 64)
    tmp = new_tile(); ashlar_fill(tmp)
    for yy in range(2):
        for xx in range(2):
            ash.paste(tmp, (xx * 32, yy * 32))
    im = ash
    for y in range(6, 64):
        for x in range(8, 56):
            if y < 28:
                d = math.hypot(x + 0.5 - 32, y + 0.5 - 28)
                inside = d < 22; frame = 22 <= d < 26
            else:
                inside = 10 <= x <= 53; frame = x in (6, 7, 8, 9, 54, 55, 56, 57)
            if frame: px(im, x, y, ASHLAR["hi"] if x < 32 else ASHLAR["mid"])
            elif inside: px(im, x, y, (14, 11, 20, 255))
    top_limit = 12 if not opened else 12
    if not opened:
        for x in range(13, 53, 6):
            for y in range(8, 62):
                if y < 28 and math.hypot(x + 0.5 - 32, y + 0.5 - 28) > 21: continue
                vline(im, x, y, y + 1, IRON["base"]); px(im, x + 1, y, IRON["dark"])
            px(im, x, 62, IRON["hi"]); 
        for y in (22, 40, 56):
            for x in range(11, 54):
                if y < 28 and math.hypot(x + 0.5 - 32, y + 0.5 - 28) > 21: continue
                px(im, x, y, IRON["base"]); px(im, x, y + 1, IRON["dark"])
        # spikes at bottom
        for x in range(13, 53, 6):
            px(im, x, 63, IRON["hi"])
    else:
        # raised: only the lower tips visible at top of opening
        for y in range(8, 18):
            for x in range(13, 53, 6):
                if y < 28 and math.hypot(x + 0.5 - 32, y + 0.5 - 28) > 21: continue
                px(im, x, y, IRON["base"])
        for x in range(13, 53, 6):
            px(im, x, 18, IRON["hi"])
    return im

def dungeon_stairs(direction="up"):
    im = new_tile(32, 64)
    if direction == "up":
        rect(im, 2, 0, 30, 64, OUTLINE)
        for s in range(8):
            y0 = s * 8
            rect(im, 4, y0 + 1, 28, y0 + 8, DUNGEON["base"])
            hline(im, 4, 28, y0 + 1, DUNGEON["hi"])
            hline(im, 4, 28, y0 + 6, DUNGEON["mid"])
            hline(im, 4, 28, y0 + 7, DUNGEON["dark"])
    else:
        rect(im, 2, 0, 30, 64, OUTLINE)
        rect(im, 4, 2, 28, 62, (12, 10, 18, 255))
        for s in range(6):
            y0 = 14 + s * 8
            sh = DUNGEON["dark"] if s < 2 else (DUNGEON["mid"] if s < 4 else DUNGEON["base"])
            rect(im, 4, y0, 28, y0 + 7, sh)
            hline(im, 4, 28, y0, OUTLINE)
            hline(im, 4, 28, y0 + 1, DUNGEON["mid"] if s < 2 else DUNGEON["hi"])
    rect(im, 0, 0, 4, 64, OUTLINE); rect(im, 1, 0, 3, 64, DUNGEON["hi"])
    rect(im, 28, 0, 32, 64, OUTLINE); rect(im, 29, 0, 31, 64, DUNGEON["mid"])
    return im

# ------------------------------------------------------------ hazards & props
def floor_grate(floor):
    im = floor.copy()
    rect(im, 6, 6, 26, 26, OUTLINE)
    rect(im, 7, 7, 25, 25, (16, 13, 22, 255))
    for x in range(9, 25, 4): vline(im, x, 7, 25, IRON["base"])
    for y in range(9, 25, 4): hline(im, 7, 25, y, IRON["dark"])
    return im

def spike_trap(floor, extended=False):
    im = floor.copy()
    rect(im, 3, 3, 29, 29, OUTLINE)
    rect(im, 4, 4, 28, 28, IRON["dark"])
    for gy in range(3):
        for gx in range(3):
            cx, cy = 8 + gx * 8, 8 + gy * 8
            if extended:
                # spike pointing up: tall triangle
                for k in range(7):
                    w = k // 2
                    hline(im, cx - w, cx + w + 1, cy - 4 + k, IRON["hi"] if k < 2 else IRON["base"])
                px(im, cx, cy - 5, (230, 234, 244, 255))
            else:
                rect(im, cx - 2, cy - 2, cx + 3, cy + 3, OUTLINE)
                rect(im, cx - 1, cy - 1, cx + 2, cy + 2, (20, 17, 26, 255))
    return im

def wall_torch():
    im = new_tile()
    rect(im, 14, 14, 18, 30, OUTLINE); rect(im, 15, 15, 17, 29, WOOD["base"])
    rect(im, 11, 13, 21, 17, OUTLINE); rect(im, 12, 14, 20, 16, IRON["base"])
    # flame
    fill_ellipse(im, 16, 9, 4, 6, FLAME["low"])
    fill_ellipse(im, 16, 10, 3, 4.5, FLAME["mid"])
    fill_ellipse(im, 16, 11, 1.8, 3, FLAME["hi"])
    px(im, 16, 3, FLAME["mid"])
    return add_outline(im)

def bones_rubble():
    im = new_tile()
    # skull
    fill_ellipse(im, 11, 18, 5, 4.5, BONE["base"])
    rect(im, 8, 21, 14, 24, BONE["base"])
    px(im, 9, 18, OUTLINE); px(im, 13, 18, OUTLINE)
    px(im, 11, 20, BONE["dark"])
    hline(im, 7, 15, 14, BONE["hi"])
    # long bone
    for k in range(12):
        px(im, 17 + k, 25 - k // 3, BONE["base"])
    fill_ellipse(im, 17, 25, 2, 2, BONE["hi"]); fill_ellipse(im, 29, 21, 2, 2, BONE["base"])
    for (x, y) in [(20, 12), (25, 15), (5, 27)]:
        fill_ellipse(im, x, y, 2.5, 2, DUNGEON["mid"]); px(im, x - 1, y - 1, DUNGEON["hi"])
    return add_outline(im)

def iron_brazier(lit=True):
    im = new_tile(32, 64)
    # tripod legs
    for k in range(14):
        px(im, 9 - k // 4, 46 + k, IRON["dark"]); px(im, 10 - k // 4, 46 + k, IRON["base"])
        px(im, 22 + k // 4, 46 + k, IRON["dark"]); px(im, 23 + k // 4, 46 + k, IRON["base"])
    rect(im, 15, 46, 18, 60, IRON["dark"])
    rect(im, 7, 58, 11, 61, OUTLINE); rect(im, 21, 58, 25, 61, OUTLINE)
    # bowl
    for y in range(34, 47):
        w = 13 - int((y - 34) * 0.55)
        rect(im, 16 - w, y, 16 + w, y + 1, IRON["base"])
        px(im, 16 - w, y, OUTLINE); px(im, 15 + w, y, OUTLINE)
        if y > 40 and 16 + w - 3 > 16: px(im, 16 + w - 2, y, IRON["dark"])
    fill_ellipse(im, 16, 34, 13, 3, OUTLINE)
    fill_ellipse(im, 16, 34, 12, 2, (30, 26, 36, 255) if not lit else FLAME["low"])
    hline(im, 5, 12, 33, IRON["hi"])
    if lit:
        # flames
        pts = [(16, 14, 9, 18), (10, 22, 4, 10), (22, 21, 4, 11)]
        for (cx, cy, rx, ry) in pts:
            fill_ellipse(im, cx, cy + 6, rx, ry, FLAME["low"])
        for (cx, cy, rx, ry) in pts:
            fill_ellipse(im, cx, cy + 8, rx * 0.7, ry * 0.75, FLAME["mid"])
        fill_ellipse(im, 16, 28, 4, 6, FLAME["hi"])
        fill_ellipse(im, 16, 30, 2, 3, FLAME["core"])
        px(im, 16, 12, FLAME["mid"]); px(im, 9, 20, FLAME["low"]); px(im, 23, 18, FLAME["mid"])
    else:
        for (x, y) in [(11, 33), (16, 32), (21, 33)]:
            fill_ellipse(im, x, y, 3, 2, (52, 46, 52, 255))
    return add_outline(im)

def barrel():
    im = new_tile()
    fill_ellipse(im, 16, 27, 10, 3, WOOD["dark"])
    for y in range(8, 28):
        w = 9 + (2 if 12 < y < 24 else 0)
        rect(im, 16 - w, y, 16 + w, y + 1, WOOD["base"])
        px(im, 16 - w, y, OUTLINE); px(im, 15 + w, y, OUTLINE)
        if (16 - (16 - w)) and False: pass
    for x in range(7, 26, 4):
        vline(im, x, 9, 27, WOOD["dark"])
    fill_ellipse(im, 16, 8, 10, 3.5, OUTLINE)
    fill_ellipse(im, 16, 8, 9, 2.5, WOOD["hi"])
    for y in (12, 23):
        for x in range(32):
            if im.getpixel((x, y))[:3] in (WOOD["base"][:3], WOOD["dark"][:3]):
                px(im, x, y, IRON["base"])
    return add_outline(im)

def crate():
    im = new_tile()
    rect(im, 5, 8, 27, 29, OUTLINE)
    rect(im, 6, 9, 26, 28, WOOD["base"])
    box_outline(im, 6, 9, 26, 28, WOOD["dark"])
    for k in range(18):
        px(im, 7 + k, 10 + k, WOOD["mid"]); px(im, 24 - k, 10 + k, WOOD["mid"])
    hline(im, 6, 26, 9, WOOD["hi"])
    return im

# ------------------------------------------------------------ castle props
def double_door(opened=False):
    im = new_tile(64, 64)
    tmp = new_tile(); ashlar_fill(tmp)
    for yy in range(2):
        for xx in range(2):
            im.paste(tmp, (xx * 32, yy * 32))
    # arch frame
    for y in range(4, 64):
        for x in range(4, 60):
            if y < 26:
                d = math.hypot(x + 0.5 - 32, y + 0.5 - 26)
                inside = d < 24; frame = 24 <= d < 28
            else:
                inside = 8 <= x <= 55; frame = x in (4, 5, 6, 7, 56, 57, 58, 59)
            if frame: px(im, x, y, ASHLAR["hi"] if x < 32 else ASHLAR["mid"])
            elif inside:
                if opened:
                    px(im, x, y, (16, 13, 22, 255))
                else:
                    px(im, x, y, WOOD["base"] if ((x // 5) % 2 == 0) else WOOD["mid"])
                    if x % 5 == 0: px(im, x, y, WOOD["dark"])
    if not opened:
        vline(im, 31, 6, 64, OUTLINE); vline(im, 32, 6, 64, OUTLINE)
        for y in (30, 48):
            for x in range(8, 56):
                if im.getpixel((x, y))[:3] != ASHLAR["hi"][:3]:
                    px(im, x, y, IRON["dark"]); px(im, x, y + 1, IRON["base"])
        # gold handles & studs
        for (x, y) in [(27, 40), (36, 40)]:
            rect(im, x, y, x + 2, y + 4, GOLD["base"]); px(im, x, y, GOLD["hi"])
        for y in (31, 49):
            for x in range(11, 55, 6):
                px(im, x, y, GOLD["dark"])
        # outline around door
    else:
        for y in range(8, 64):
            rect(im, 8, y, 15, y + 1, WOOD["dark"])
            rect(im, 49, y, 56, y + 1, WOOD["dark"])
        vline(im, 9, 8, 64, WOOD["mid"]); vline(im, 54, 8, 64, WOOD["mid"])
    # keystone
    rect(im, 29, 0, 35, 6, OUTLINE); rect(im, 30, 1, 34, 5, ASHLAR["hi"])
    return im

def grand_stairs(direction="up", carpet=CRIMSON):
    W, H = 64, 64
    im = new_tile(W, H)
    if direction == "up":
        for s in range(8):
            y0 = s * 8
            rect(im, 6, y0, W - 6, y0 + 8, ASHLAR["base"])
            hline(im, 6, W - 6, y0, OUTLINE)
            hline(im, 6, W - 6, y0 + 1, ASHLAR["hi"])
            hline(im, 6, W - 6, y0 + 6, ASHLAR["mid"])
            hline(im, 6, W - 6, y0 + 7, ASHLAR["dark"])
    else:
        rect(im, 6, 0, W - 6, H, (14, 11, 20, 255))
        for s in range(6):
            y0 = 16 + s * 8
            tone = ASHLAR["dark"] if s < 2 else (ASHLAR["mid"] if s < 4 else ASHLAR["base"])
            rect(im, 6, y0, W - 6, y0 + 8, tone)
            hline(im, 6, W - 6, y0, OUTLINE)
            hline(im, 6, W - 6, y0 + 1, ASHLAR["mid"] if s < 2 else ASHLAR["hi"])
    # carpet runner down the middle
    rect(im, 20, 0, 44, H, carpet["base"])
    vline(im, 20, 0, H, GOLD["base"]); vline(im, 43, 0, H, GOLD["dark"])
    vline(im, 21, 0, H, carpet["hi"]); vline(im, 42, 0, H, carpet["dark"])
    for s in range(8):
        hline(im, 22, 42, s * 8 + 7, carpet["dark"])
    # balustrades
    for x0 in (0, W - 6):
        rect(im, x0, 0, x0 + 6, H, OUTLINE)
        rect(im, x0 + 1, 0, x0 + 5, H, ASHLAR["base"])
        vline(im, x0 + 1, 0, H, ASHLAR["hi"])
        rect(im, x0, H - 8, x0 + 6, H, OUTLINE); rect(im, x0 + 1, H - 7, x0 + 5, H - 1, ASHLAR["hi"])
        rect(im, x0, 0, x0 + 6, 5, OUTLINE); rect(im, x0 + 1, 1, x0 + 5, 4, ASHLAR["hi"])
    return im

def throne():
    im = new_tile(32, 64)
    # tall back
    rect(im, 5, 4, 27, 50, OUTLINE)
    rect(im, 6, 5, 26, 49, GOLD["dark"])
    rect(im, 8, 8, 24, 40, CRIMSON["base"])
    rect(im, 9, 9, 23, 14, CRIMSON["hi"])
    # tufting
    for (x, y) in [(12, 20), (19, 20), (12, 28), (19, 28), (16, 24)]:
        px(im, x, y, CRIMSON["dark"])
    # crown crest
    rect(im, 10, 0, 22, 6, OUTLINE)
    rect(im, 11, 2, 21, 5, GOLD["base"])
    for x in (11, 15, 20): px(im, x, 1, GOLD["hi"])
    px(im, 16, 3, CRIMSON["hi"])
    # seat
    rect(im, 4, 40, 28, 52, OUTLINE)
    rect(im, 5, 41, 27, 48, CRIMSON["base"]); hline(im, 5, 27, 41, CRIMSON["hi"])
    rect(im, 5, 48, 27, 51, GOLD["base"])
    # armrests
    for x0 in (2, 26):
        rect(im, x0, 34, x0 + 4, 52, OUTLINE)
        rect(im, x0 + 1, 35, x0 + 3, 51, GOLD["base"])
    # legs
    rect(im, 6, 52, 10, 60, OUTLINE); rect(im, 7, 52, 9, 59, GOLD["dark"])
    rect(im, 22, 52, 26, 60, OUTLINE); rect(im, 23, 52, 25, 59, GOLD["dark"])
    return im

def dais(part, carpet=CRIMSON):
    """Raised stone dais with carpet on top (3 wide x 2 tall). part=(row,col); row top/bot, col L/M/R."""
    row, col = part
    im = new_tile()
    # stone top surface
    rect(im, 0, 0, 32, 32, ASHLAR["mid"])
    for y in range(0, 32, 8):
        hline(im, 0, 32, y, ASHLAR["dark"])
    top_end = 32 if row == "top" else 21
    # carpet on the top surface, inset from outer stone rim
    cx0 = 5 if col == "L" else 0
    cx1 = 27 if col == "R" else 32
    cy0 = 5 if row == "top" else 0
    rect(im, cx0, cy0, cx1, top_end, carpet["base"])
    for y in range(cy0, top_end):
        for x in range(cx0, cx1):
            if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                px(im, x, y, carpet["mid"])
    if col == "L":
        vline(im, cx0, cy0, top_end, GOLD["base"])
        vline(im, 0, 0, 32, OUTLINE); vline(im, 1, 0, 32, ASHLAR["hi"])
    if col == "R":
        vline(im, cx1 - 1, cy0, top_end, GOLD["dark"])
        vline(im, 31, 0, 32, OUTLINE); vline(im, 30, 0, 32, ASHLAR["dark"])
    if row == "top":
        hline(im, cx0, cx1, cy0, GOLD["base"])
        hline(im, 0, 32, 0, OUTLINE); hline(im, 0, 32, 1, ASHLAR["hi"])
    if row == "bot":
        # front lip + vertical face of the raised step
        hline(im, 0, 32, 21, GOLD["dark"])
        rect(im, 0, 22, 32, 24, ASHLAR["hi"])
        rect(im, 0, 24, 32, 30, ASHLAR["base"])
        for x in range(0, 32, 8):
            vline(im, x, 24, 30, ASHLAR["dark"])
        hline(im, 0, 32, 30, OUTLINE)
        hline(im, 0, 32, 31, ASHLAR["deep"])
        if col == "M":
            # carpet runner spilling down the front step
            rect(im, 9, 21, 23, 31, carpet["base"])
            vline(im, 9, 21, 31, GOLD["base"]); vline(im, 22, 21, 31, GOLD["dark"])
            hline(im, 9, 23, 30, OUTLINE)
        if col == "L": vline(im, 0, 22, 31, OUTLINE)
        if col == "R": vline(im, 31, 22, 31, OUTLINE)
    return im

def candelabra():
    im = new_tile(32, 64)
    rect(im, 15, 22, 18, 56, GOLD["dark"]); vline(im, 15, 22, 56, GOLD["base"])
    fill_ellipse(im, 16, 58, 8, 3, GOLD["dark"]); hline(im, 9, 24, 56, GOLD["base"])
    # arms
    for y in range(20, 26):
        hline(im, 6, 27, y, GOLD["dark"])
    for x in (6, 16, 26):
        rect(im, x - 2, 16, x + 2, 21, GOLD["base"])
        rect(im, x - 1, 8, x + 1, 16, CREAM_CLOTH["base"])
        px(im, x, 7, CREAM_CLOTH["hi"])
        fill_ellipse(im, x, 4, 1.8, 3, FLAME["mid"])
        px(im, x, 4, FLAME["core"])
    return add_outline(im)

def armor_suit():
    im = new_tile(32, 64)
    ST = {"hi": (214, 220, 232, 255), "base": (168, 176, 194, 255), "mid": (128, 136, 156, 255), "dark": (88, 94, 114, 255)}
    # wooden stand
    fill_ellipse(im, 16, 60, 11, 3, WOOD["dark"])
    fill_ellipse(im, 16, 59, 10, 2.2, WOOD["base"])
    rect(im, 15, 52, 18, 60, WOOD["mid"])
    # helmet
    fill_ellipse(im, 16, 11, 6, 7, ST["base"])
    rect(im, 10, 10, 22, 18, ST["base"])
    vline(im, 11, 8, 17, ST["hi"])
    vline(im, 20, 8, 17, ST["dark"])
    rect(im, 11, 11, 21, 13, (22, 18, 28, 255))
    vline(im, 16, 13, 17, ST["dark"])
    hline(im, 10, 22, 17, OUTLINE)
    # plume
    for k in range(6):
        px(im, 16 + k // 2, 1 + k, CRIMSON["base"]); px(im, 17 + k // 2, 1 + k, CRIMSON["dark"])
    px(im, 16, 1, CRIMSON["hi"])
    # pauldrons
    fill_ellipse(im, 7, 22, 4, 3.5, ST["mid"]); fill_ellipse(im, 25, 22, 4, 3.5, ST["mid"])
    px(im, 6, 20, ST["hi"])
    # breastplate
    rect(im, 9, 19, 23, 36, ST["base"])
    vline(im, 10, 20, 35, ST["hi"])
    vline(im, 21, 20, 35, ST["dark"])
    for k in range(6):
        px(im, 11 + k, 20 + k // 2, ST["mid"]); px(im, 21 - k, 20 + k // 2, ST["mid"])
    # arms
    rect(im, 4, 25, 8, 38, ST["mid"]); vline(im, 5, 25, 37, ST["base"])
    rect(im, 24, 25, 28, 38, ST["dark"])
    rect(im, 4, 38, 8, 41, ST["base"]); rect(im, 24, 38, 28, 41, ST["mid"])
    # faulds & legs
    rect(im, 9, 36, 23, 42, ST["mid"]); hline(im, 9, 23, 36, ST["hi"])
    vline(im, 16, 37, 42, ST["dark"])
    rect(im, 10, 42, 15, 53, ST["base"]); vline(im, 11, 42, 52, ST["hi"])
    rect(im, 17, 42, 22, 53, ST["mid"]); vline(im, 21, 42, 52, ST["dark"])
    fill_ellipse(im, 12, 46, 3, 2, ST["hi"])
    # sabatons
    rect(im, 8, 53, 15, 57, ST["mid"]); rect(im, 17, 53, 24, 57, ST["dark"])
    return add_outline(im)

def pedestal(crystal=True):
    im = new_tile(32, 64)
    # crystal or bust on top
    if crystal:
        for k in range(18):
            w = 5 * (1 - abs(k - 6) / 14) if k > 2 else 2 + k
            for x in range(int(16 - w), int(16 + w) + 1):
                px(im, x, 24 - k, CRYSTAL_V["base"] if x < 16 else CRYSTAL_V["mid"])
            px(im, 15, 24 - k, CRYSTAL_V["hi"])
    rect(im, 6, 24, 26, 30, OUTLINE); rect(im, 7, 25, 25, 29, ASHLAR["hi"])
    rect(im, 10, 30, 22, 54, OUTLINE); rect(im, 11, 30, 21, 54, ASHLAR["base"])
    vline(im, 12, 30, 54, ASHLAR["hi"]); vline(im, 19, 30, 54, ASHLAR["dark"])
    rect(im, 5, 54, 27, 61, OUTLINE); rect(im, 6, 55, 26, 60, ASHLAR["mid"]); hline(im, 6, 26, 55, ASHLAR["hi"])
    return add_outline(im)

def banquet_part(part):
    im = new_tile(32, 32)
    rect(im, 0, 8, 32, 24, CRIMSON["dark"])
    rect(im, 0, 8, 32, 20, CREAM_CLOTH["base"])
    hline(im, 0, 32, 8, OUTLINE); hline(im, 0, 32, 9, CREAM_CLOTH["hi"])
    hline(im, 0, 32, 19, CREAM_CLOTH["dark"])
    # gold runner stripe
    hline(im, 0, 32, 14, GOLD["base"])
    rect(im, 0, 24, 32, 27, CRIMSON["base"])
    if part == "L":
        vline(im, 0, 8, 27, OUTLINE)
        rect(im, 3, 27, 6, 31, WOOD["dark"])
    if part == "R":
        vline(im, 31, 8, 27, OUTLINE)
        rect(im, 26, 27, 29, 31, WOOD["dark"])
    if part == "M":
        rect(im, 14, 27, 17, 31, WOOD["dark"])
    hline(im, 0, 32, 27, OUTLINE) if part == "M" else None
    return im

def ornate_chair(facing="down"):
    im = new_tile()
    if facing == "down":
        rect(im, 8, 2, 24, 18, OUTLINE); rect(im, 9, 3, 23, 17, GOLD["dark"])
        rect(im, 11, 5, 21, 15, CRIMSON["base"]); hline(im, 11, 15, 5, CRIMSON["hi"])
    else:
        rect(im, 8, 14, 24, 28, OUTLINE); rect(im, 9, 15, 23, 27, GOLD["dark"])
    rect(im, 7, 17, 25, 26, OUTLINE); rect(im, 8, 18, 24, 25, CRIMSON["base"])
    hline(im, 8, 24, 18, CRIMSON["hi"])
    rect(im, 8, 26, 11, 31, GOLD["dark"]); rect(im, 21, 26, 24, 31, GOLD["dark"])
    return im

def urn():
    im = new_tile()
    # plant
    for (cx, cy, r) in [(16, 8, 6), (10, 11, 4), (22, 11, 4), (16, 4, 4)]:
        fill_ellipse(im, cx, cy, r, r * 0.8, LEAF["base"])
        px(im, cx - 1, cy - 1, LEAF["hi"])
    # marble urn
    for y in range(15, 29):
        t = (y - 15) / 14
        w = 8 - 3 * t if y < 24 else 5 + (y - 24)
        rect(im, int(16 - w), y, int(16 + w), y + 1, ASHLAR["base"])
        px(im, int(16 - w), y, OUTLINE); px(im, int(16 + w) - 1, y, OUTLINE)
    hline(im, 8, 24, 15, OUTLINE); hline(im, 9, 23, 16, ASHLAR["hi"])
    vline(im, 12, 18, 24, ASHLAR["hi"])
    return add_outline(im)

# ------------------------------------------------------------ assemble
def build():
    sheet = Image.new("RGBA", (512, 448), TRANSP)
    for i in range(3): paste_tile_opaque(sheet, dungeon_flagstone(i), i, 0)
    for i in range(3): paste_tile_opaque(sheet, marble(i), 3 + i, 0)
    fl = dungeon_flagstone(0)
    paste_tile_opaque(sheet, floor_grate(fl), 6, 0)
    paste_tile_opaque(sheet, spike_trap(fl, False), 7, 0)
    paste_tile_opaque(sheet, spike_trap(fl, True), 8, 0)
    paste_tile(sheet, bones_rubble(), 9, 0)
    paste_tile(sheet, barrel(), 10, 0)
    paste_tile(sheet, crate(), 11, 0)
    paste_tile(sheet, wall_torch(), 12, 0)
    paste_tile(sheet, ornate_chair("down"), 13, 0)
    paste_tile(sheet, ornate_chair("down"), 14, 0)
    paste_tile(sheet, urn(), 15, 0)

    # rows 1-3: carpets
    cr = carpet_3x3(CRIMSON, GOLD)
    for (dc, dr), t in cr.items(): paste_tile(sheet, t, dc, 1 + dr)
    sb = carpet_3x3(SAPPHIRE, SILVER)
    for (dc, dr), t in sb.items(): paste_tile(sheet, t, 3 + dc, 1 + dr)
    # runners: crimson H (L,M,R) row1 cols 6-8; crimson V (T,M,B) col 9 rows1-3
    for i, p in enumerate(["L", "M", "R"]): paste_tile(sheet, runner_h(CRIMSON, GOLD, p), 6 + i, 1)
    for i, p in enumerate(["T", "M", "B"]): paste_tile(sheet, runner_v(CRIMSON, GOLD, p), 9, 1 + i)
    for i, p in enumerate(["L", "M", "R"]): paste_tile(sheet, runner_h(SAPPHIRE, SILVER, p), 6 + i, 2)
    for i, p in enumerate(["T", "M", "B"]): paste_tile(sheet, runner_v(SAPPHIRE, SILVER, p), 10, 1 + i)
    # dungeon caps cols 11-15 rows 1-3
    caps, inner = cap_set(DUNGEON)
    for (dc, dr), t in caps.items(): paste_tile_opaque(sheet, t, 11 + dc, 1 + dr)
    for i, n in enumerate(["iTL", "iTR", "iBL", "iBR"]):
        paste_tile_opaque(sheet, inner[n], 14 + i % 2, 1 + i // 2)

    # row 4-5: dungeon walls + bars
    for i, k in enumerate(["plain", "mossy", "chains", "ring", "grate", "top"]):
        paste_tile_opaque(sheet, dung_wall(k), i, 4)
    paste_tile(sheet, bars_h(), 6, 4)
    paste_tile(sheet, bars_v(), 7, 4)
    paste_tile(sheet, bars_corner("x"), 8, 4)
    paste_tile(sheet, cell_door(False), 9, 4)
    paste_tile(sheet, cell_door(True), 10, 4)
    paste_tile_opaque(sheet, dungeon_door(False), 11, 4)
    paste_tile_opaque(sheet, dungeon_door(True), 12, 4)
    paste_tile_opaque(sheet, dungeon_stairs("up"), 13, 4)
    paste_tile_opaque(sheet, dungeon_stairs("down"), 14, 4)
    paste_tile(sheet, iron_brazier(True), 15, 4)
    # row 5 leftovers: castle caps start? put portcullis at row 6
    paste_tile_opaque(sheet, portcullis(False), 0, 6)
    paste_tile_opaque(sheet, portcullis(True), 2, 6)
    # castle caps rows 6-8 cols 4-8
    ccaps, cinner = cap_set(ASHLAR)
    for (dc, dr), t in ccaps.items(): paste_tile_opaque(sheet, t, 4 + dc, 6 + dr)
    for i, n in enumerate(["iTL", "iTR", "iBL", "iBR"]):
        paste_tile_opaque(sheet, cinner[n], 7 + i % 2, 6 + i // 2)
    # castle walls row 6 cols 9..
    paste_tile_opaque(sheet, castle_wall("plain"), 9, 6)
    paste_tile_opaque(sheet, castle_wall("pilaster"), 10, 6)
    paste_tile_opaque(sheet, castle_wall("arch"), 11, 6)
    paste_tile_opaque(sheet, stained_glass("royal"), 12, 6)
    paste_tile_opaque(sheet, stained_glass("alt"), 13, 6)
    paste_tile_opaque(sheet, banner(CRIMSON), 14, 6)
    paste_tile_opaque(sheet, banner(SAPPHIRE), 15, 6)
    # row 8: double door, stairs
    paste_tile_opaque(sheet, double_door(False), 0, 11)
    paste_tile_opaque(sheet, double_door(True), 2, 11)
    paste_tile(sheet, grand_stairs("up"), 4, 11)
    paste_tile(sheet, grand_stairs("down"), 6, 11)
    sheet_note = None

    # royal props rows 9-12
    paste_tile(sheet, throne(), 0, 9)
    for ri, row in enumerate(["top", "bot"]):
        for ci, col in enumerate(["L", "M", "R"]):
            paste_tile_opaque(sheet, dais((row, col)), 1 + ci, 9 + ri)
    paste_tile(sheet, candelabra(), 4, 9)
    paste_tile(sheet, armor_suit(), 5, 9)
    paste_tile(sheet, pedestal(True), 6, 9)
    for i, p in enumerate(["L", "M", "R"]):
        paste_tile(sheet, banquet_part(p), 7 + i, 9)
    paste_tile(sheet, iron_brazier(False), 10, 9)

    sheet = enforce_hard_alpha(sheet)
    sheet.save(OUT)
    print("saved", OUT, sheet.size)
    return sheet

if __name__ == "__main__":
    s = build()
    bg = Image.new("RGBA", s.size, (60, 56, 70, 255)); bg.alpha_composite(s)
    bg.resize((s.width * 2, s.height * 2), Image.NEAREST).save("/tmp/dun2x.png")
