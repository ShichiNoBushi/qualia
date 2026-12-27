"""Generate final/outdoor_entrances.png - cliff kit + cave, mine, crypt & castle entrances (32x32 units)."""
import math
import numpy as np
from PIL import Image
from cdc_palette import *

OUT = "/workspace/qualia_out/tilesets/caverns_dungeons_castles/final/outdoor_entrances.png"
GRASS0 = town_grass(0)
DIRT0 = town_dirt()

def cliff_tex(x, y, gy=0):
    strata = ((y + gy) // 8)
    b = ((x + strata * 5) % 11)
    if (y + gy) % 8 == 0: return CLIFF["dark"]
    if (y + gy) % 8 == 1: return CLIFF["hi"]
    if b == 0: return CLIFF["deep"]
    if b < 4: return CLIFF["base"]
    return CLIFF["mid"]

def fill_cliff(im, x0, y0, x1, y1, gy=0):
    for y in range(y0, y1):
        for x in range(x0, x1):
            px(im, x, y, cliff_tex(x, y, gy))

# ------------------------------------------------------------ cliff kit (3 rows x 5 cols), opaque over grass
def cliff_tile(row_kind, col_kind):
    im = GRASS0.copy()
    if row_kind == "top":
        x0 = 4 if col_kind == "L" else 0
        x1 = 28 if col_kind == "R" else 32
        for y in range(14, T):
            for x in range(x0, x1):
                if y == 14: px(im, x, y, GRASS["hi"])
                elif y == 15: px(im, x, y, GRASS["dark"])
                elif y == 16: px(im, x, y, CLIFF["deep"])
                else:
                    b = ((x + (y // 5) * 7) % 10)
                    col = CLIFF["hi"] if y < 20 else CLIFF["base"]
                    if b == 0: col = CLIFF["dark"]
                    elif b == 1 and y > 18: col = CLIFF["hi"]
                    px(im, x, y, col)
        if col_kind == "L":
            vline(im, 4, 15, T, CLIFF["deep"]); vline(im, 5, 16, T, CLIFF["hi"])
        elif col_kind == "R":
            vline(im, 27, 15, T, CLIFF["deep"]); vline(im, 26, 16, T, CLIFF["dark"])
        elif col_kind in ("iL", "iR"):
            for y in range(14, T):
                for x in range(T):
                    if (col_kind == "iL" and x < 14 and y < 24) or (col_kind == "iR" and x >= 18 and y < 24):
                        px(im, x, y, GRASS0.getpixel((x, y)))
    elif row_kind == "mid":
        x0 = 4 if col_kind == "L" else 0
        x1 = 28 if col_kind == "R" else 32
        for y in range(T):
            for x in range(x0, x1):
                px(im, x, y, cliff_tex(x, y))
        if col_kind == "L":
            vline(im, 4, 0, T, CLIFF["deep"]); vline(im, 5, 0, T, CLIFF["hi"])
        elif col_kind == "R":
            vline(im, 27, 0, T, CLIFF["deep"]); vline(im, 26, 0, T, CLIFF["dark"])
        elif col_kind == "moss":
            for (mx, my) in [(6, 4), (16, 12), (24, 6), (10, 22)]:
                rect(im, mx, my, mx + 5, my + 4, GRASS["base"])
                hline(im, mx, mx + 4, my, GRASS["hi"])
                hline(im, mx + 1, mx + 5, my + 4, GRASS["deep"])
        elif col_kind == "crevice":
            rect(im, 12, 8, 20, 24, CLIFF["deep"]); rect(im, 13, 10, 19, 22, OUTLINE)
    elif row_kind == "bot":
        x0 = 4 if col_kind in ("L", "endL") else 0
        x1 = 28 if col_kind in ("R", "endR") else 32
        for y in range(0, 20):
            for x in range(x0, x1):
                b = ((x + (y // 6) * 4) % 10)
                if y == 19: col = CLIFF["deep"]
                elif y > 15: col = CLIFF["dark"]
                elif b == 0: col = CLIFF["dark"]
                else: col = CLIFF["mid"] if y > 8 else CLIFF["base"]
                px(im, x, y, col)
        for y in range(20, 25):
            for x in range(x0, x1):
                px(im, x, y, GRASS["deep"] if y < 22 else GRASS["dark"])
        if col_kind in ("L", "endL"): vline(im, 4, 0, 20, CLIFF["deep"])
        if col_kind in ("R", "endR"): vline(im, 27, 0, 20, CLIFF["deep"])
    return im

def cliff_canvas(w, h, face_bottom=20):
    """Opaque canvas: cliff face on top, grass at bottom (like cliff bottom row)."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for ty in range(0, h, T):
        for tx in range(0, w, T):
            im.paste(GRASS0, (tx, ty))
    fb = h - 32 + face_bottom  # face ends inside bottom tile row
    fill_cliff(im, 0, 0, w, fb)
    for y in range(fb, fb + 3):
        for x in range(w):
            px(im, x, y, GRASS["deep"] if y < fb + 2 else GRASS["dark"])
    # dark base line
    hline(im, 0, w, fb - 1, CLIFF["deep"])
    return im, fb

def arch_opening(im, cx, top, bottom, half_w, dark=(16, 13, 22, 255), rim=CLIFF["hi"], rim_dark=OUTLINE, arch_h=None):
    """Rounded-top opening. top = top of arch."""
    ah = arch_h if arch_h else half_w
    spring = top + ah
    for y in range(top, bottom):
        for x in range(cx - half_w - 4, cx + half_w + 5):
            if y < spring:
                d = math.hypot((x + 0.5 - cx), (y + 0.5 - spring) * (half_w / max(1, ah)))
                inside = d < half_w
                rimz = half_w <= d < half_w + 3
            else:
                inside = abs(x + 0.5 - cx) < half_w
                rimz = half_w <= abs(x + 0.5 - cx) < half_w + 3
            if inside:
                px(im, x, y, dark)
            elif rimz:
                px(im, x, y, rim if x < cx else CLIFF["base"])
    # outline outside rim
    return im

def outline_dark(im, darks, col=OUTLINE):
    W, H = im.size
    src = im.copy()
    for y in range(H):
        for x in range(W):
            if src.getpixel((x, y))[:3] in darks: continue
            for nx, ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if 0 <= nx < W and 0 <= ny < H and src.getpixel((nx, ny))[:3] in darks:
                    px(im, x, y, col); break

DARKS = [(16, 13, 22), (22, 18, 30), (30, 24, 40)]

def rocky_path(im, cx, y0, y1, half_w):
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        hw = half_w + int(4 * t)
        for x in range(cx - hw, cx + hw):
            r = h2(x, y, 44)
            col = DIRT["base"] if r > 0.3 else DIRT["mid"]
            if r > 0.9: col = DIRT["hi"]
            px(im, x, y, col)
        px(im, cx - hw, y, DIRT["dark"]); px(im, cx + hw - 1, y, DIRT["dark"])

# ------------------------------------------------------------ cave entrances
def cave_entrance(tall=False, blocked=None):
    H = 96 if tall else 64
    im, fb = cliff_canvas(96, H)
    top = 14 if tall else 8
    arch_opening(im, 48, top, fb + 1, 22, arch_h=20)
    outline_dark(im, [(16, 13, 22)])
    # rubble stones around mouth
    for (cx, cy, r) in [(18, fb - 4, 6), (78, fb - 3, 7), (26, top + 4, 4), (70, top + 2, 5)]:
        fill_ellipse(im, cx, cy, r, r * 0.75, CLIFF["mid"])
        fill_ellipse(im, cx - 1, cy - 2, r * 0.6, r * 0.4, CLIFF["hi"])
    for (cx, cy, r) in [(18, fb - 4, 6), (78, fb - 3, 7), (26, top + 4, 4), (70, top + 2, 5)]:
        # outline
        pass
    rocky_path(im, 48, fb + 1, H, 18)
    if blocked == "boulders":
        for (cx, cy, r) in [(38, fb - 8, 11), (58, fb - 7, 12), (48, fb - 20, 10), (47, fb - 2, 9)]:
            fill_ellipse(im, cx, cy, r, r * 0.85, OUTLINE)
            fill_ellipse(im, cx, cy, r - 1, r * 0.85 - 1, ROCK["mid"])
            fill_ellipse(im, cx - 2, cy - 3, r * 0.5, r * 0.35, ROCK["base"])
            px(im, cx - 3, cy - 4, ROCK["hi"])
    elif blocked == "boards":
        for i, y in enumerate(range(top + 12, fb - 2, 9)):
            rect(im, 24, y, 72, y + 6, OUTLINE)
            rect(im, 25, y + 1, 71, y + 5, WOOD["base"])
            hline(im, 25, 71, y + 1, WOOD["hi"])
        for k in range(40):
            x = 26 + k; y = top + 12 + int(k * (fb - top - 16) / 40)
            px(im, x, y, WOOD["dark"]); px(im, x, y + 1, WOOD["mid"])
        for (x, y) in [(28, top + 14), (67, top + 14), (28, fb - 6), (67, fb - 6)]:
            px(im, x, y, IRON["hi"])
    return im

# ------------------------------------------------------------ mine entrance
def mine_entrance(tall=False):
    H = 96 if tall else 64
    im, fb = cliff_canvas(96, H)
    top = 16 if tall else 8
    # dark tunnel
    rect(im, 30, top + 8, 66, fb + 1, (14, 11, 20, 255))
    # timber frame
    for x0 in (24, 66):
        rect(im, x0, top + 4, x0 + 7, fb + 2, OUTLINE)
        rect(im, x0 + 1, top + 5, x0 + 6, fb + 1, WOOD["base"])
        vline(im, x0 + 2, top + 5, fb + 1, WOOD["hi"]); vline(im, x0 + 5, top + 5, fb + 1, WOOD["dark"])
        # notches
        for y in range(top + 12, fb, 14):
            hline(im, x0 + 1, x0 + 6, y, WOOD["dark"])
    rect(im, 20, top, 76, top + 9, OUTLINE)
    rect(im, 21, top + 1, 75, top + 8, WOOD["base"])
    hline(im, 21, 75, top + 2, WOOD["hi"]); hline(im, 21, 75, top + 6, WOOD["dark"])
    # braces
    for k in range(8):
        px(im, 31 + k, top + 9 + k, WOOD["mid"]); px(im, 64 - k, top + 9 + k, WOOD["mid"])
    # lantern hanging
    vline(im, 48, top + 9, top + 13, IRON["dark"])
    rect(im, 45, top + 13, 52, top + 21, OUTLINE)
    rect(im, 46, top + 14, 51, top + 20, FLAME["mid"])
    rect(im, 47, top + 15, 50, top + 19, FLAME["hi"])
    # rails emerging
    for y in range(fb - 6, H):
        t = (y - (fb - 6)) / max(1, H - (fb - 6))
        spread = int(3 * t)
        for rx in (40 - spread, 54 + spread):
            px(im, rx, y, IRON["hi"]); px(im, rx + 1, y, IRON["base"]); px(im, rx - 1, y, OUTLINE); px(im, rx + 2, y, OUTLINE)
    for y in range(fb + 2, H, 6):
        t = (y - (fb - 6)) / max(1, H - (fb - 6))
        spread = int(3 * t)
        rect(im, 37 - spread, y, 59 + spread, y + 2, WOOD["dark"])
        hline(im, 37 - spread, 59 + spread, y, WOOD["mid"])
    # redraw rails over sleepers
    for y in range(fb - 6, H):
        t = (y - (fb - 6)) / max(1, H - (fb - 6))
        spread = int(3 * t)
        for rx in (40 - spread, 54 + spread):
            px(im, rx, y, IRON["hi"]); px(im, rx + 1, y, IRON["base"])
    # small ore cart on left & timber pile right
    rect(im, 4, fb - 12, 20, fb - 2, OUTLINE); rect(im, 5, fb - 11, 19, fb - 3, WOOD["base"])
    hline(im, 5, 19, fb - 8, WOOD["dark"])
    rect(im, 6, fb - 14, 18, fb - 11, ROCK["mid"]); px(im, 9, fb - 14, GOLD["base"]); px(im, 14, fb - 13, IRON["hi"])
    fill_ellipse(im, 7, fb - 1, 2, 2, IRON["dark"]); fill_ellipse(im, 17, fb - 1, 2, 2, IRON["dark"])
    for i, y in enumerate((fb - 8, fb - 4)):
        rect(im, 76, y, 93, y + 4, OUTLINE); rect(im, 77, y + 1, 92, y + 3, WOOD["base"]); hline(im, 77, 92, y + 1, WOOD["hi"])
    return im

# ------------------------------------------------------------ crypt entrance
def crypt_entrance():
    H = 96
    im, fb = cliff_canvas(96, H)
    # ruined stone facade
    rect(im, 10, 10, 86, fb + 1, OUTLINE)
    for y in range(11, fb):
        for x in range(11, 85):
            ri = y // 8
            bx = (x + (ri % 2) * 8) % 16
            if y % 8 == 0 or bx == 0: col = STONE["deep"]
            elif y % 8 == 1: col = STONE["hi"]
            else: col = STONE["base"] if ((x // 16) + ri) % 2 == 0 else STONE["mid"]
            px(im, x, y, col)
    # broken top edge
    for x in range(10, 86):
        jag = int(3 * (0.5 + 0.5 * math.sin(x * 0.45))) + (4 if 40 < x < 50 else 0)
        for y in range(10, 10 + jag):
            px(im, x, y, GRASS0.getpixel((x % 32, y % 32)) if y < 12 else CLIFF["dark"])
        px(im, x, 10 + jag, OUTLINE)
    # moss
    for (mx, my) in [(14, 30), (74, 24), (20, 56), (70, 60)]:
        rect(im, mx, my, mx + 6, my + 3, MOSS["base"]); hline(im, mx, mx + 5, my, MOSS["hi"])
    # pillars
    for x0 in (12, 74):
        rect(im, x0, 22, x0 + 10, fb, OUTLINE)
        rect(im, x0 + 1, 23, x0 + 9, fb - 1, STONE["base"])
        vline(im, x0 + 2, 23, fb - 1, STONE["hi"]); vline(im, x0 + 7, 23, fb - 1, STONE["dark"])
        rect(im, x0 - 2, 20, x0 + 12, 25, OUTLINE); rect(im, x0 - 1, 21, x0 + 11, 24, STONE["hi"])
    # lintel with skull
    rect(im, 20, 16, 76, 28, OUTLINE); rect(im, 21, 17, 75, 27, STONE["mid"]); hline(im, 21, 75, 18, STONE["hi"])
    fill_ellipse(im, 48, 21, 4, 3.5, BONE["base"]); rect(im, 46, 23, 50, 26, BONE["base"])
    px(im, 46, 21, OUTLINE); px(im, 50, 21, OUTLINE)
    # doorway with descending stairs
    arch_opening(im, 48, 30, fb + 1, 18, dark=(12, 10, 18, 255), rim=STONE["hi"], arch_h=14)
    outline_dark(im, [(12, 10, 18)])
    for s in range(5):
        y0 = fb - 4 - s * 6
        if y0 < 46: break
        shade = [STONE["mid"], STONE["dark"], STONE["deep"], (50, 48, 64, 255), (36, 34, 48, 255)][s]
        rect(im, 32, y0, 64, y0 + 5, shade)
        hline(im, 32, y0 and 64, y0, STONE["hi"] if s < 2 else STONE["mid"])
    rocky_path(im, 48, fb + 1, H, 18)
    return im

def cellar_hatch():
    """64x64 ground-level crypt stairway hatch on grass: stone rim, open hatch doors, stairs descending into darkness."""
    im = Image.new("RGBA", (64, 64))
    for ty in (0, 32):
        for tx in (0, 32):
            im.paste(GRASS0, (tx, ty))
    # stone rim
    rect(im, 6, 4, 58, 60, OUTLINE)
    rect(im, 7, 5, 57, 59, STONE["mid"])
    hline(im, 7, 57, 5, STONE["hi"]); vline(im, 7, 5, 59, STONE["hi"])
    hline(im, 7, 57, 58, STONE["deep"])
    for (x, y) in [(7, 5), (52, 5), (7, 54), (52, 54)]:
        rect(im, x, y, x + 5, y + 5, STONE["base"]); px(im, x + 1, y + 1, STONE["hi"])
    # pit
    rect(im, 13, 11, 51, 54, OUTLINE)
    rect(im, 14, 12, 50, 53, (12, 10, 18, 255))
    # stairs descending away from viewer: nearest (bottom) brightest
    tones = [(30, 28, 40, 255), (52, 50, 66, 255), STONE["deep"], STONE["dark"], STONE["mid"], STONE["base"]]
    for s_i in range(6):
        y0 = 12 + s_i * 7
        rect(im, 15, y0, 49, min(53, y0 + 7), tones[s_i])
        if s_i > 0:
            hline(im, 15, 49, y0, OUTLINE)
        hline(im, 15, 49, y0 + 1, STONE["hi"] if s_i >= 4 else (STONE["mid"] if s_i >= 2 else (60, 58, 76, 255)))
    # side walls of stairwell
    vline(im, 14, 12, 53, STONE["dark"]); vline(im, 49, 12, 53, STONE["deep"])
    # moss on rim
    rect(im, 8, 30, 12, 36, MOSS["base"]); hline(im, 8, 12, 30, MOSS["hi"])
    rect(im, 52, 18, 56, 23, MOSS["dark"])
    return im

# ------------------------------------------------------------ castle exterior
def castle_stone_fill(im, x0, y0, x1, y1):
    for y in range(y0, y1):
        ri = y // 8
        for x in range(x0, x1):
            bx = (x + (ri % 2) * 8) % 16
            if y % 8 == 0 or bx == 0: col = STONE["deep"]
            elif y % 8 == 1: col = STONE["hi"]
            else: col = STONE["base"] if ((x // 16) + ri) % 2 == 0 else STONE["mid"]
            px(im, x, y, col)

def battlement(part):
    """Exterior castle wall with crenellations, 32x64. part L/M/R."""
    im = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
    # merlons: blocks at top
    for x0 in (1, 12, 23):
        rect(im, x0, 2, x0 + 8, 14, OUTLINE)
        rect(im, x0 + 1, 3, x0 + 7, 13, STONE["base"])
        hline(im, x0 + 1, x0 + 7, 3, STONE["hi"])
    # wall walk band
    rect(im, 0, 14, 32, 20, OUTLINE)
    rect(im, 0, 15, 32, 19, STONE["mid"]); hline(im, 0, 32, 15, STONE["hi"])
    castle_stone_fill(im, 0, 20, 32, 60)
    vline(im, 0, 20, 60, OUTLINE) if part == "L" else None
    vline(im, 31, 20, 60, OUTLINE) if part == "R" else None
    hline(im, 0, 32, 60, OUTLINE)
    rect(im, 0, 61, 32, 64, (0, 0, 0, 0))
    # arrow slit
    if part == "M":
        rect(im, 14, 30, 18, 44, OUTLINE); rect(im, 15, 31, 17, 43, (20, 17, 28, 255))
    return im

def tower_cap():
    """64x96 round tower with crenellated top."""
    im = Image.new("RGBA", (64, 96), (0, 0, 0, 0))
    for x0 in (4, 18, 32, 46):
        rect(im, x0, 2, x0 + 10, 16, OUTLINE)
        rect(im, x0 + 1, 3, x0 + 9, 15, STONE["base"]); hline(im, x0 + 1, x0 + 9, 3, STONE["hi"])
    rect(im, 2, 16, 62, 24, OUTLINE)
    rect(im, 3, 17, 61, 23, STONE["mid"]); hline(im, 3, 61, 17, STONE["hi"])
    rect(im, 5, 24, 59, 92, OUTLINE)
    castle_stone_fill(im, 6, 24, 58, 91)
    # cylindrical shading
    for y in range(24, 91):
        for x in range(6, 12): px(im, x, y, STONE["hi"] if x > 7 else STONE["base"])
        for x in range(50, 58):
            c = im.getpixel((x, y)); px(im, x, y, STONE["dark"] if x < 56 else STONE["deep"])
    rect(im, 29, 36, 35, 56, OUTLINE); rect(im, 30, 37, 34, 55, (20, 17, 28, 255))
    rect(im, 29, 66, 35, 82, OUTLINE); rect(im, 30, 67, 34, 81, (20, 17, 28, 255))
    hline(im, 5, 59, 92, OUTLINE)
    return im

def gatehouse(portcullis="closed"):
    """128x96 grand gatehouse: flanking arrow-slit turrets, banners, arch, threshold."""
    W, H = 128, 96
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # central wall
    for x0 in range(30, 98, 11):
        rect(im, x0, 8, x0 + 7, 20, OUTLINE)
        rect(im, x0 + 1, 9, x0 + 6, 19, STONE["base"]); hline(im, x0 + 1, x0 + 6, 9, STONE["hi"])
    rect(im, 26, 20, 102, 27, OUTLINE)
    rect(im, 27, 21, 101, 26, STONE["mid"]); hline(im, 27, 101, 21, STONE["hi"])
    rect(im, 28, 27, 100, 90, OUTLINE)
    castle_stone_fill(im, 29, 27, 99, 90)
    # turrets
    for tx in (0, 100):
        for x0 in (tx + 2, tx + 11, tx + 20):
            if x0 + 6 > tx + 28: continue
            rect(im, x0, 0, x0 + 6, 10, OUTLINE); rect(im, x0 + 1, 1, x0 + 5, 9, STONE["base"])
        rect(im, tx + 1, 10, tx + 27, 16, OUTLINE); rect(im, tx + 2, 11, tx + 26, 15, STONE["mid"])
        rect(im, tx + 2, 16, tx + 26, 92, OUTLINE)
        castle_stone_fill(im, tx + 3, 16, tx + 25, 91)
        rect(im, tx + 12, 30, tx + 16, 48, OUTLINE); rect(im, tx + 13, 31, tx + 15, 47, (20, 17, 28, 255))
        rect(im, tx + 12, 60, tx + 16, 76, OUTLINE); rect(im, tx + 13, 61, tx + 15, 75, (20, 17, 28, 255))
    # arch
    for y in range(34, 88):
        for x in range(40, 88):
            if y < 58:
                d = math.hypot(x + 0.5 - 64, y + 0.5 - 58)
                inside = d < 20; frame = 20 <= d < 24
            else:
                inside = 44 <= x <= 83; frame = x in (40, 41, 42, 43, 84, 85, 86, 87)
            if frame: px(im, x, y, STONE["hi"] if x < 64 else STONE["mid"])
            elif inside: px(im, x, y, (14, 11, 20, 255))
    if portcullis in ("closed", "open"):
        if portcullis == "closed":
            for x in range(47, 83, 5):
                for y in range(36, 86):
                    if y < 58 and math.hypot(x + 0.5 - 64, y + 0.5 - 58) > 19: continue
                    px(im, x, y, IRON["base"]); px(im, x + 1, y, IRON["dark"])
                px(im, x, 86, IRON["hi"])
            for y in (50, 66, 80):
                for x in range(45, 84):
                    if y < 58 and math.hypot(x + 0.5 - 64, y + 0.5 - 58) > 19: continue
                    px(im, x, y, IRON["base"])
        else:
            for x in range(47, 83, 5):
                for y in range(36, 46):
                    if y < 58 and math.hypot(x + 0.5 - 64, y + 0.5 - 58) > 19: continue
                    px(im, x, y, IRON["base"])
                px(im, x, 46, IRON["hi"])
    # banners
    for bx, pal in ((31, CRIMSON), (91, SAPPHIRE)):
        rect(im, bx - 1, 28, bx + 7, 30, OUTLINE); hline(im, bx, bx + 6, 29, GOLD["base"])
        for y in range(30, 52):
            rect(im, bx, y, bx + 6, y + 1, pal["base"]); px(im, bx, y, OUTLINE); px(im, bx + 5, y, OUTLINE)
        for k in range(3):
            rect(im, bx + k, 52 + k, bx + 6 - k, 53 + k, pal["base"])
        px(im, bx + 2, 38, GOLD["hi"]); px(im, bx + 3, 38, GOLD["base"])
    # threshold: cobble/stone bridge
    rect(im, 40, 88, 88, 96, STONE["dark"])
    for y in range(88, 96):
        for x in range(40, 88):
            if (x // 6 + y // 4) % 2 == 0: px(im, x, y, STONE["mid"])
            else: px(im, x, y, STONE["base"])
    hline(im, 40, 88, 88, STONE["hi"])
    return im

def portcullis_insert(opened=False):
    """32x64 insert for the gate arch (transparent outside the bars)."""
    im = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
    if not opened:
        for x in range(2, 32, 5):
            rect(im, x, 0, x + 2, 60, IRON["base"]); vline(im, x, 0, 60, IRON["hi"])
            px(im, x, 61, IRON["base"]); px(im, x, 62, IRON["hi"])
        for y in (14, 32, 50):
            rect(im, 0, y, 32, y + 2, IRON["base"]); hline(im, 0, 32, y + 1, IRON["dark"])
    else:
        for x in range(2, 32, 5):
            rect(im, x, 0, x + 2, 8, IRON["base"]); px(im, x, 9, IRON["hi"])
        rect(im, 0, 2, 32, 4, IRON["base"])
    return im

# ------------------------------------------------------------ props
def path_threshold(kind="stone"):
    if kind == "stone":
        im = DIRT0.copy()
        return im
    im = GRASS0.copy()
    return im

def stone_path_tile(variant=0):
    im = GRASS0.copy()
    # worn stone path patch centered, blending into grass
    for y in range(T):
        for x in range(T):
            edge = min(x, 31 - x)
            if edge >= 4 + (1 if h2(x, y, 5) > 0.6 else 0):
                r = h2(x, y, 60 + variant)
                col = DIRT["base"] if r > 0.25 else DIRT["mid"]
                if r > 0.92: col = STONE["mid"]
                px(im, x, y, col)
    return im

def outdoor_torch():
    im = new_tile(32, 64)
    rect(im, 14, 22, 19, 60, OUTLINE); rect(im, 15, 23, 18, 59, WOOD["base"]); vline(im, 15, 23, 59, WOOD["hi"])
    rect(im, 11, 20, 22, 25, OUTLINE); rect(im, 12, 21, 21, 24, IRON["base"])
    fill_ellipse(im, 16, 13, 5, 8, FLAME["low"])
    fill_ellipse(im, 16, 14, 3.5, 6, FLAME["mid"])
    fill_ellipse(im, 16, 16, 2, 3.5, FLAME["hi"])
    px(im, 16, 16, FLAME["core"])
    return add_outline(im)

def outdoor_brazier():
    im = new_tile(32, 32)
    rect(im, 10, 20, 13, 30, IRON["dark"]); rect(im, 19, 20, 22, 30, IRON["dark"])
    for y in range(12, 22):
        w = 11 - (y - 12) // 2
        rect(im, 16 - w, y, 16 + w, y + 1, IRON["base"])
    hline(im, 5, 27, 12, IRON["hi"])
    fill_ellipse(im, 16, 7, 6, 6, FLAME["low"])
    fill_ellipse(im, 16, 8, 4, 4.5, FLAME["mid"])
    fill_ellipse(im, 16, 9, 2, 2.5, FLAME["hi"])
    return add_outline(im)

def warning_sign():
    im = new_tile(32, 32)
    rect(im, 14, 14, 18, 31, OUTLINE); rect(im, 15, 15, 17, 30, WOOD["base"])
    rect(im, 3, 3, 29, 17, OUTLINE); rect(im, 4, 4, 28, 16, WOOD["base"]); hline(im, 4, 28, 4, WOOD["hi"])
    # skull warning
    fill_ellipse(im, 16, 9, 4, 3.5, BONE["base"]); rect(im, 14, 11, 18, 14, BONE["base"])
    px(im, 14, 9, OUTLINE); px(im, 18, 9, OUTLINE)
    return im

def track_end_ground(base):
    im = base.copy()
    for sy in range(3, 32, 8):
        rect(im, 6, sy, 26, sy + 3, WOOD["dark"]); hline(im, 6, 26, sy, WOOD["mid"])
    for rx in (9, 20):
        rect(im, rx, 0, rx + 3, 26, OUTLINE); vline(im, rx + 1, 0, 26, IRON["hi"]); vline(im, rx + 2, 0, 26, IRON["base"])
    rect(im, 5, 25, 27, 31, OUTLINE); rect(im, 6, 26, 26, 30, WOOD["base"]); hline(im, 6, 26, 26, WOOD["hi"])
    return im

def mossy_boulder(big=False):
    im = new_tile()
    fill_ellipse(im, 16, 19, 12, 9, ROCK["mid"])
    fill_ellipse(im, 14, 16, 8, 5, ROCK["base"])
    fill_ellipse(im, 12, 13, 5, 2.5, MOSS["base"])
    px(im, 11, 12, MOSS["hi"])
    rect(im, 18, 12, 23, 14, MOSS["dark"])
    return add_outline(im)

def build():
    sheet = Image.new("RGBA", (512, 416), TRANSP)
    # cliff kit rows 0-2 cols 0-4
    for i, ck in enumerate(["L", "M", "R", "iL", "iR"]):
        paste_tile_opaque(sheet, cliff_tile("top", ck), i, 0)
    for i, ck in enumerate(["L", "M", "R", "crevice", "moss"]):
        paste_tile_opaque(sheet, cliff_tile("mid", ck), i, 1)
    for i, ck in enumerate(["L", "M", "R", "endL", "endR"]):
        paste_tile_opaque(sheet, cliff_tile("bot", ck), i, 2)
    # cave entrances
    sheet.paste(cave_entrance(False), (5 * T, 0))
    sheet.paste(cave_entrance(True), (8 * T, 0))
    sheet.paste(cave_entrance(True, "boulders"), (11 * T, 0))
    sheet.paste(cave_entrance(False, "boards"), (5 * T, 2 * T))
    # mine
    sheet.paste(mine_entrance(False), (8 * T, 3 * T))
    sheet.paste(mine_entrance(True), (11 * T, 3 * T))
    # crypt
    sheet.paste(crypt_entrance(), (0, 3 * T))
    sheet.paste(cellar_hatch(), (3 * T, 3 * T))
    # props rows 3-5 cols 5-7
    paste_tile_opaque(sheet, stone_path_tile(0), 5, 4)
    paste_tile_opaque(sheet, stone_path_tile(1), 6, 4)
    paste_tile_opaque(sheet, track_end_ground(DIRT0), 7, 4)
    paste_tile_opaque(sheet, track_end_ground(GRASS0), 5, 5)
    paste_tile(sheet, outdoor_brazier(), 6, 5)
    paste_tile(sheet, warning_sign(), 7, 5)
    paste_tile(sheet, mossy_boulder(), 14, 3)
    paste_tile(sheet, outdoor_torch(), 15, 3)
    # castle kit rows 6-8
    for i, p in enumerate(["L", "M", "R"]):
        sheet.paste(battlement(p), ((i) * T, 6 * T))
    sheet.paste(tower_cap(), (3 * T, 6 * T))
    sheet.paste(gatehouse("closed"), (5 * T, 6 * T))
    sheet.paste(gatehouse("open"), (9 * T, 6 * T))
    sheet.paste(gatehouse("none"), (5 * T, 9 * T))
    sheet.paste(portcullis_insert(False), (9 * T, 9 * T))
    sheet.paste(portcullis_insert(True), (10 * T, 9 * T))
    paste_tile(sheet, mossy_boulder(), 11, 9)
    sheet = enforce_hard_alpha(sheet)
    sheet.save(OUT)
    print("saved", OUT, sheet.size)
    return sheet

if __name__ == "__main__":
    s = build()
    bg = Image.new("RGBA", s.size, (60, 56, 70, 255)); bg.alpha_composite(s)
    bg.resize((s.width * 2, s.height * 2), Image.NEAREST).save("/tmp/ent2x.png")
