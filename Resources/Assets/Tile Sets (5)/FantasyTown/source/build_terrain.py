"""Generate final/town_terrain.png (512x320, 16x10 tiles of 32x32)."""
import math
import numpy as np
from PIL import Image
from palette import (
    T, OUTLINE, OUTLINE_SOFT, TRANSP,
    GRASS, DIRT, COBBLE, WATER, CLIFF, WOOD, STONE, LEAF,
    h2, new_tile, px, rect, hline, vline, box_outline, fill_ellipse,
    add_outline, enforce_hard_alpha, paste_tile, paste_tile_opaque
)

# ==============================================================================
# 1. SEAMLESS BASE GROUND GENERATORS (strictly periodic mod 32!)
# ==============================================================================

def make_grass(variant=0):
    im = new_tile(bg=GRASS["base"])
    # Subtle periodic meadow mottling using smooth periodic waves + pixel clusters
    for y in range(T):
        for x in range(T):
            r = h2(x, y, 10 + variant * 7)
            if r > 0.92:
                px(im, x, y, GRASS["hi"])
            elif r < 0.08:
                px(im, x, y, GRASS["mid"])

    # Structured small V-shaped grass tufts (classic Magi-Nation / GBA RPG look)
    tuft_sets = [
        [(5, 6), (20, 14), (10, 24), (26, 27)],
        [(3, 10), (15, 5), (25, 16), (8, 22), (21, 28)],
        [(6, 8), (22, 20)],
        [(4, 15), (18, 8), (26, 24), (12, 28)],
    ]
    for (tx, ty) in tuft_sets[variant % 4]:
        # 3-pixel crisp grass tuft: dark shadow underneath, light blade tip
        px(im, tx % T, ty % T, GRASS["mid"])
        px(im, (tx - 1) % T, (ty - 1) % T, GRASS["hi"])
        px(im, (tx + 1) % T, (ty - 1) % T, GRASS["hi"])
        px(im, tx % T, (ty + 1) % T, GRASS["dark"])

    if variant == 2:
        # Tiny white & yellow wildflowers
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
        # Clover clusters
        for cx, cy in [(10, 9), (23, 18), (7, 25)]:
            px(im, cx, cy, GRASS["deep"])
            px(im, cx - 1, cy - 1, GRASS["hi"])
            px(im, cx + 1, cy - 1, GRASS["hi"])
            px(im, cx, cy + 1, GRASS["mid"])
    return im


def make_dirt(variant=0):
    im = new_tile(bg=DIRT["base"])
    # Warm periodic earthen texture
    for y in range(T):
        for x in range(T):
            r = h2(x, y, 40 + variant * 11)
            if r > 0.91:
                px(im, x, y, DIRT["hi"])
            elif r < 0.10:
                px(im, x, y, DIRT["mid"])

    if variant == 1:
        # Neat small pebbles
        for (px0, py0) in [(7, 9), (21, 6), (14, 19), (26, 25), (6, 26)]:
            px(im, px0, py0, DIRT["hi"])
            px(im, (px0 + 1) % T, py0, DIRT["mid"])
            px(im, px0, (py0 + 1) % T, DIRT["dark"])
            px(im, (px0 + 1) % T, (py0 + 1) % T, DIRT["dark"])
    elif variant == 2:
        # Subtle packed-earth scuffs / warm speckles
        for (sx, sy) in [(4, 12), (17, 8), (11, 23), (23, 19)]:
            hline(im, sx, min(T, sx + 4), sy, DIRT["mid"])
            hline(im, sx + 1, min(T, sx + 3), sy - 1, DIRT["hi"])
    return im


def make_cobble(variant=0):
    """Seamless 32x32 brick-bond cobblestone pavers (4 rows of 8px height, staggered!)."""
    im = new_tile(bg=COBBLE["mortar"])
    # 4 rows of height 8px -> 32px exact periodic wrap!
    row_defs = [
        [(0, 10), (10, 12), (22, 10)],
        [(0, 6),  (6, 11),  (17, 10), (27, 5)],
        [(0, 11), (11, 9),  (20, 12)],
        [(0, 5),  (5, 12),  (17, 9),  (26, 6)],
    ]
    stone_tones = [COBBLE["base"], COBBLE["warm"], COBBLE["cool"], COBBLE["base"]]
    for ri, blocks in enumerate(row_defs):
        y0 = ri * 8
        y1 = y0 + 8
        # Notice blocks at x=0 and wrapping at x=32 share the same brick on odd rows!
        for bi, (x0, bw) in enumerate(blocks):
            # Pick deterministic stone color; make wrap-around left/right pieces match!
            key_bi = 0 if (ri % 2 == 1 and bi == len(blocks) - 1) else bi
            tone = stone_tones[(ri * 3 + key_bi + variant) % len(stone_tones)]
            # Inner stone rectangle (1px mortar at bottom & right, except wrapped seam)
            sx0 = x0
            sx1 = x0 + bw
            # Draw stone interior: y in [y0+1, y1-1], x in [sx0+1, sx1-1]
            # Handle wrap-around stone on odd rows (first & last block connect across x=0/32!)
            left_mortar = not (ri % 2 == 1 and bi == 0)
            right_mortar = not (ri % 2 == 1 and bi == len(blocks) - 1)
            ix0 = sx0 + (1 if left_mortar else 0)
            ix1 = sx1 - (1 if right_mortar else 0)
            iy0 = y0 + 1
            iy1 = y1
            # Fill main stone body
            rect(im, ix0, iy0, ix1, iy1 - 1, tone)
            # Top-left sunlit bevel
            hline(im, ix0, ix1, iy0, COBBLE["hi"])
            if left_mortar:
                vline(im, ix0, iy0, iy1 - 1, COBBLE["hi"])
            # Bottom-right shaded bevel
            hline(im, ix0, ix1, iy1 - 2, COBBLE["dark"])
            if right_mortar:
                vline(im, ix1 - 1, iy0 + 1, iy1 - 1, COBBLE["dark"])
            # Round off stone corners slightly into mortar
            if left_mortar:
                px(im, ix0, iy0, COBBLE["base"])
                px(im, ix0, iy1 - 2, COBBLE["mortar"])
            if right_mortar:
                px(im, ix1 - 1, iy0, COBBLE["mortar"])
                px(im, ix1 - 1, iy1 - 2, COBBLE["mortar"])

    if variant == 1:
        # Subtle worn stone highlight flecks
        for (fx, fy) in [(4, 3), (15, 11), (25, 19), (9, 27)]:
            px(im, fx, fy, COBBLE["hi"])
    elif variant == 2:
        # Tiny tufts of moss in mortar cracks
        for (mx, my) in [(10, 7), (17, 15), (20, 23), (5, 31)]:
            px(im, mx, my, GRASS["mid"])
            px(im, (mx + 1) % T, my, GRASS["dark"])
            px(im, mx, (my - 1) % T, GRASS["hi"])
    return im


def make_water(frame=0):
    """Seamless 32x32 clear blue town water with 3 animation frames."""
    im = new_tile(bg=WATER["base"])
    shift = frame * 10
    for y in range(T):
        for x in range(T):
            sx = (x + shift) % T
            v = math.sin(2*math.pi*y/16.0 + 0.7 * math.sin(2*math.pi*sx/T))
            if v > 0.58:
                px(im, x, y, WATER["mid"])
            elif v < -0.72:
                px(im, x, y, WATER["dark"])
    # Crisp horizontal wave highlights (periodic)
    waves = [(4, 6, 7), (19, 13, 6), (8, 22, 8), (24, 28, 6)]
    for (wx, wy, wl) in waves:
        for i in range(wl):
            xx = (wx + i + shift) % T
            col = WATER["foam"] if (i == 2 or i == 3) else WATER["hi"]
            px(im, xx, wy, col)
            if i in (1, 2, 3, 4):
                px(im, xx, (wy + 1) % T, WATER["mid"])
    return im


# ==============================================================================
# 2. MATHEMATICALLY SEAMLESS TERRAIN TRANSITION ENGINE (13 tiles per pair!)
# ==============================================================================
# Layout for each transition pair (Base A -> Overlay B):
# 3x3 outer block:
#   TL (0,0)  T (1,0)  TR (2,0)
#   L  (0,1)  C (1,1)  R  (2,1)
#   BL (0,2)  B (1,2)  BR (2,2)
# 2x2 inner corners (where A is only in that corner, B fills the rest):
#   iTL (3,0) iTR (4,0)
#   iBL (3,1) iBR (4,1)
#
# Exact boundary continuity:
# Every edge/corner crosses tile edges at exact distance E = 8 px from the A side!

EDGE_E = 8.0

def signed_dist_B(kind, x, y, wave_amp=1.4):
    """
    Returns signed distance into B (positive = inside B, negative = inside A, 0 = border).
    All corners and edges meet at exact offset EDGE_E = 8.0 at x=0,31 and y=0,31!
    """
    # Subtle organic wave that is STRICTLY 0 at endpoints 0 and 31!
    wx = wave_amp * math.sin(2.0 * math.pi * x / 31.0)
    wy = wave_amp * math.sin(2.0 * math.pi * y / 31.0)
    E = EDGE_E
    R_out = 31.0 - E  # 23.0 -> circle centered at (31,31) hits (31,8) and (8,31)!
    R_in = E          # 8.0  -> circle centered at (0,0) hits (0,8) and (8,0)!

    if kind == "C":
        return 100.0
    elif kind == "T":
        return y - (E + wx)
    elif kind == "B":
        return (31.0 - E + wx) - y
    elif kind == "L":
        return x - (E + wy)
    elif kind == "R":
        return (31.0 - E + wy) - x
    elif kind == "TL":
        # Outer corner: B is bottom-right, center of curvature at (31, 31)
        d = math.hypot(31.0 - x, 31.0 - y)
        return R_out - d
    elif kind == "TR":
        d = math.hypot(x, 31.0 - y)
        return R_out - d
    elif kind == "BL":
        d = math.hypot(31.0 - x, y)
        return R_out - d
    elif kind == "BR":
        d = math.hypot(x, y)
        return R_out - d
    elif kind == "iTL":
        # Inner corner: A is only in top-left corner, center at (0, 0)
        d = math.hypot(x, y)
        return d - R_in
    elif kind == "iTR":
        d = math.hypot(31.0 - x, y)
        return d - R_in
    elif kind == "iBL":
        d = math.hypot(x, 31.0 - y)
        return d - R_in
    elif kind == "iBR":
        d = math.hypot(31.0 - x, 31.0 - y)
        return d - R_in
    return 0.0


def build_transition_tile(kind, base_A, base_B, style="grass_dirt"):
    im = new_tile()
    arrA = np.array(base_A)
    arrB = np.array(base_B)
    out = np.zeros((T, T, 4), dtype=np.uint8)

    for y in range(T):
        for x in range(T):
            sd = signed_dist_B(kind, x, y, wave_amp=0.0 if "cobble" in style else 1.4)
            n = (h2(x, y, 77) - 0.5) * 1.2

            if style == "grass_dirt":
                # Organic grassy lip overhanging warm packed dirt
                sd_n = sd + (0.0 if (x in (0, 31) or y in (0, 31)) else n)
                if sd_n < -1.2:
                    out[y, x] = arrA[y, x]
                elif sd_n < 0.4:
                    # Grass edge blade tips
                    out[y, x] = GRASS["hi"] if (x + y) % 3 == 0 else GRASS["mid"]
                elif sd_n < 1.8:
                    # Crisp dark grassy shadow lip
                    out[y, x] = GRASS["deep"] if sd_n < 1.1 else DIRT["dark"]
                elif sd_n < 3.4:
                    # Slightly shaded dirt margin
                    out[y, x] = DIRT["mid"]
                else:
                    out[y, x] = arrB[y, x]

            elif style == "grass_cobble":
                # Neat stone curb border separating grass from town cobblestone
                if sd < -0.5:
                    out[y, x] = arrA[y, x]
                elif sd < 0.6:
                    # Dark grass/curb contact line
                    out[y, x] = GRASS["deep"]
                elif sd < 3.6:
                    # Dressed stone curb blocks (segmented every 8px!)
                    seg = ((x + y) // 8)
                    is_joint = ((x % 8 == 0 and kind in ("T", "B")) or
                                (y % 8 == 0 and kind in ("L", "R")))
                    if is_joint:
                        out[y, x] = COBBLE["mortar"]
                    elif sd < 1.6:
                        out[y, x] = COBBLE["hi"]
                    elif sd < 2.8:
                        out[y, x] = COBBLE["warm"] if seg % 2 == 0 else COBBLE["base"]
                    else:
                        out[y, x] = COBBLE["mortar"]
                else:
                    out[y, x] = arrB[y, x]

            elif style == "dirt_cobble":
                # Weathered stone edging between dirt road and cobblestone plaza
                if sd < -0.4:
                    out[y, x] = arrA[y, x]
                elif sd < 0.7:
                    out[y, x] = DIRT["dark"]
                elif sd < 3.4:
                    is_joint = ((x % 8 == 0 and kind in ("T", "B")) or
                                (y % 8 == 0 and kind in ("L", "R")))
                    if is_joint:
                        out[y, x] = COBBLE["mortar"]
                    elif sd < 2.3:
                        out[y, x] = COBBLE["warm"]
                    else:
                        out[y, x] = COBBLE["dark"]
                else:
                    out[y, x] = arrB[y, x]

            elif style == "grass_water":
                # 3/4 RPG shoreline: grass lip -> earthy bank (taller on top/north bank!) -> dark water edge -> white foam -> water
                bank_extra = 2.5 if kind in ("T", "TL", "TR", "iTL", "iTR") and y < 18 else 0.0
                if sd < -0.6:
                    out[y, x] = arrA[y, x]
                elif sd < 0.7:
                    out[y, x] = GRASS["dark"] if (x + y) % 2 == 0 else GRASS["deep"]
                elif sd < 3.8 + bank_extra:
                    # Earthy/stone riverbank face
                    if sd < 1.8:
                        out[y, x] = CLIFF["hi"]
                    elif sd < 2.9 + bank_extra * 0.6:
                        out[y, x] = CLIFF["base"] if (x // 4 + y) % 2 == 0 else CLIFF["mid"]
                    else:
                        out[y, x] = CLIFF["dark"]
                elif sd < 5.2 + bank_extra:
                    # Deep water shadow directly below bank
                    out[y, x] = WATER["deep"]
                elif sd < 6.6 + bank_extra:
                    # Crisp animated-style foam rim
                    out[y, x] = WATER["foam"] if ((x + y) % 3 != 0) else WATER["hi"]
                elif sd < 8.4 + bank_extra:
                    out[y, x] = WATER["dark"]
                else:
                    out[y, x] = arrB[y, x]

    return Image.fromarray(out, "RGBA")


def paste_transition_block(sheet, start_col, start_row, base_A, base_B, style):
    """Places 3x3 outer block + 2x2 inner corners (13 tiles total)."""
    outer = [
        ("TL", 0, 0), ("T", 1, 0), ("TR", 2, 0),
        ("L",  0, 1), ("C", 1, 1), ("R",  2, 1),
        ("BL", 0, 2), ("B", 1, 2), ("BR", 2, 2),
    ]
    inner = [
        ("iTL", 3, 0), ("iTR", 4, 0),
        ("iBL", 3, 1), ("iBR", 4, 1),
    ]
    for kind, dc, dr in outer + inner:
        tile = build_transition_tile(kind, base_A, base_B, style)
        paste_tile_opaque(sheet, tile, start_col + dc, start_row + dr)


# ==============================================================================
# 3. GROUND OVERLAYS, BRIDGES, WATER ACCENTS, CLIFFS, WALLS & STAIRS
# ==============================================================================

def make_overlay_flowers():
    im = new_tile()
    specs = [
        (7, 10, (252, 248, 224, 255), (242, 198, 68, 255)),
        (14, 17, (242, 118, 128, 255), (255, 232, 120, 255)),
        (23, 12, (132, 188, 252, 255), (252, 244, 172, 255)),
        (19, 24, (252, 248, 224, 255), (242, 198, 68, 255)),
        (9, 23, (250, 212, 92, 255), (208, 122, 46, 255)),
    ]
    for fx, fy, pet, ctr in specs:
        px(im, fx, fy + 2, GRASS["deep"])
        px(im, fx - 1, fy + 1, GRASS["dark"]); px(im, fx + 1, fy + 1, GRASS["dark"])
        px(im, fx - 1, fy, pet); px(im, fx + 1, fy, pet)
        px(im, fx, fy - 1, pet); px(im, fx, fy + 1, pet)
        px(im, fx, fy, ctr)
    return im

def make_overlay_stepping_stones():
    im = new_tile()
    stones = [(9, 10, 6, 4), (22, 14, 5, 4), (13, 23, 7, 4)]
    for cx, cy, rx, ry in stones:
        fill_ellipse(im, cx, cy + 1, rx, ry, COBBLE["deep"])
        fill_ellipse(im, cx, cy, rx, ry, COBBLE["base"])
        fill_ellipse(im, cx - 1, cy - 1, rx - 2, ry - 1, COBBLE["hi"])
    return im

def make_overlay_clover():
    im = new_tile()
    for (cx, cy) in [(8, 9), (19, 8), (14, 18), (24, 22), (9, 25)]:
        px(im, cx, cy, GRASS["deep"])
        px(im, cx - 1, cy - 1, GRASS["hi"]); px(im, cx + 1, cy - 1, GRASS["hi"])
        px(im, cx - 1, cy + 1, GRASS["mid"]); px(im, cx + 1, cy + 1, GRASS["mid"])
    return im

def make_hbridge_tile(part, row_type="single"):
    """
    Wooden horizontal bridge on transparent background (places directly over water!).
    row_type: 'single' (1 tile tall), 'wide_top', 'wide_bot'
    part: 'L', 'M', 'R'
    """
    im = new_tile()
    # Deck y-range
    if row_type == "single":
        y_top, y_bot = 3, 28
    elif row_type == "wide_top":
        y_top, y_bot = 3, 32
    else:
        y_top, y_bot = 0, 26

    # Vertical planks every 6px
    for x in range(0, T):
        if (part == "L" and x < 2) or (part == "R" and x > 29):
            continue
        is_seam = (x % 6 == 0)
        for y in range(y_top, y_bot):
            if is_seam:
                px(im, x, y, WOOD["deep"])
            else:
                # Subtle plank tone variation
                pidx = x // 6
                col = WOOD["base"] if pidx % 2 == 0 else WOOD["mid"]
                if x % 6 == 1:
                    col = WOOD["hi"]
                elif x % 6 == 5:
                    col = WOOD["dark"]
                px(im, x, y, col)

    # Top railing (on single and wide_top)
    if row_type in ("single", "wide_top"):
        x0 = 2 if part == "L" else 0
        x1 = 30 if part == "R" else 32
        hline(im, x0, x1, 1, OUTLINE)
        hline(im, x0, x1, 2, WOOD["hi"])
        hline(im, x0, x1, 3, WOOD["base"])
        hline(im, x0, x1, 4, WOOD["dark"])
        hline(im, x0, x1, 5, OUTLINE)
        # Posts
        posts = [2, 16] if part == "L" else ([16, 28] if part == "R" else [15])
        for px0 in posts:
            rect(im, px0 - 1, 0, px0 + 3, 7, OUTLINE)
            rect(im, px0, 1, px0 + 2, 6, WOOD["hi"])
            px(im, px0 + 1, 5, WOOD["dark"])

    # Bottom railing & water pilings (on single and wide_bot)
    if row_type in ("single", "wide_bot"):
        x0 = 2 if part == "L" else 0
        x1 = 30 if part == "R" else 32
        ry = 24 if row_type == "single" else 22
        hline(im, x0, x1, ry, OUTLINE)
        hline(im, x0, x1, ry + 1, WOOD["hi"])
        hline(im, x0, x1, ry + 2, WOOD["base"])
        hline(im, x0, x1, ry + 3, WOOD["dark"])
        hline(im, x0, x1, ry + 4, OUTLINE)
        # Underside pilings dipping into water
        posts = [2, 16] if part == "L" else ([16, 28] if part == "R" else [15])
        for px0 in posts:
            rect(im, px0 - 1, ry - 1, px0 + 3, 31, OUTLINE)
            rect(im, px0, ry, px0 + 2, 30, WOOD["dark"])
            rect(im, px0, ry, px0 + 1, ry + 4, WOOD["hi"])
            # Tiny water foam around piling base
            hline(im, max(0, px0 - 1), min(T, px0 + 3), 31, WATER["foam"])
    return im

def make_vbridge_tile(part, col_type="single"):
    """Vertical wooden bridge on transparent background."""
    im = new_tile()
    if col_type == "single":
        x0, x1 = 4, 28
    elif col_type == "wide_L":
        x0, x1 = 4, 32
    else:
        x0, x1 = 0, 28

    y0 = 2 if part == "T" else 0
    y1 = 30 if part == "B" else 32

    # Horizontal planks every 6px
    for y in range(y0, y1):
        is_seam = (y % 6 == 0)
        for x in range(x0, x1):
            if is_seam:
                px(im, x, y, WOOD["deep"])
            else:
                pidx = y // 6
                col = WOOD["base"] if pidx % 2 == 0 else WOOD["mid"]
                if y % 6 == 1:
                    col = WOOD["hi"]
                elif y % 6 == 5:
                    col = WOOD["dark"]
                px(im, x, y, col)

    # Left railing
    if col_type in ("single", "wide_L"):
        vline(im, 2, y0, y1, OUTLINE)
        vline(im, 3, y0, y1, WOOD["hi"])
        vline(im, 4, y0, y1, WOOD["base"])
        vline(im, 5, y0, y1, OUTLINE)
        for py0 in ([2, 16] if part == "T" else ([16, 28] if part == "B" else [15])):
            rect(im, 1, py0 - 1, 7, py0 + 3, OUTLINE)
            rect(im, 2, py0, 6, py0 + 2, WOOD["hi"])

    # Right railing
    if col_type in ("single", "wide_R"):
        vline(im, 26, y0, y1, OUTLINE)
        vline(im, 27, y0, y1, WOOD["hi"])
        vline(im, 28, y0, y1, WOOD["base"])
        vline(im, 29, y0, y1, OUTLINE)
        for py0 in ([2, 16] if part == "T" else ([16, 28] if part == "B" else [15])):
            rect(im, 25, py0 - 1, 31, py0 + 3, OUTLINE)
            rect(im, 26, py0, 30, py0 + 2, WOOD["hi"])
    return im

def make_water_decor(kind):
    im = new_tile()
    if kind == "lilies":
        for (cx, cy, rx, ry) in [(10, 12, 5, 4), (22, 20, 6, 4), (11, 24, 4, 3)]:
            fill_ellipse(im, cx, cy + 1, rx, ry, WATER["deep"])
            fill_ellipse(im, cx, cy, rx, ry, LEAF["base"])
            fill_ellipse(im, cx - 1, cy - 1, rx - 2, ry - 1, LEAF["hi"])
            px(im, cx + rx - 1, cy, WATER["base"])  # Notch
    elif kind == "lotus":
        fill_ellipse(im, 16, 18, 8, 6, WATER["deep"])
        fill_ellipse(im, 16, 17, 8, 5, LEAF["base"])
        fill_ellipse(im, 14, 16, 5, 3, LEAF["hi"])
        # Pink lotus flower
        fill_ellipse(im, 16, 14, 4, 3, (244, 146, 178, 255))
        fill_ellipse(im, 16, 13, 3, 2, (255, 206, 224, 255))
        px(im, 16, 13, (252, 224, 96, 255))
    elif kind == "reeds":
        for rx, rh in [(7, 14), (11, 18), (15, 13), (22, 16), (25, 12)]:
            vline(im, rx, 26 - rh, 27, LEAF["dark"])
            vline(im, rx + 1, 26 - rh + 2, 27, LEAF["base"])
            rect(im, rx, 26 - rh, rx + 2, 26 - rh + 4, WOOD["dark"])  # Cattail head
            hline(im, rx - 1, rx + 3, 27, WATER["foam"])
    elif kind == "water_stones":
        for (cx, cy, rx, ry) in [(10, 11, 5, 4), (21, 21, 6, 4)]:
            fill_ellipse(im, cx, cy + 1, rx + 1, ry + 1, WATER["foam"])
            fill_ellipse(im, cx, cy, rx, ry, COBBLE["base"])
            fill_ellipse(im, cx - 1, cy - 1, rx - 2, ry - 1, COBBLE["hi"])
    return im

# ==============================================================================
# 4. CLIFFS, STONE RETAINING WALLS, STAIRS & WATERFALL
# ==============================================================================

def make_cliff_tile(row_kind, col_kind, grass_base):
    """
    Grassy earth/rock cliff (3 rows: top lip, mid rock face, base shadow).
    col_kind: 'L', 'M', 'R', 'iL', 'iR' (for top), or variants on mid/bot.
    """
    im = grass_base.copy()
    if row_kind == "top":
        # Upper half grass, lower half curved cliff lip + start of rock face
        x0 = 4 if col_kind == "L" else 0
        x1 = 28 if col_kind == "R" else 32
        for y in range(14, T):
            for x in range(x0, x1):
                if y == 14:
                    px(im, x, y, GRASS["hi"])
                elif y == 15:
                    px(im, x, y, GRASS["dark"])
                elif y == 16:
                    px(im, x, y, CLIFF["deep"])
                else:
                    # Rock striations
                    b = ((x + (y // 5) * 7) % 10)
                    col = CLIFF["hi"] if y < 20 else CLIFF["base"]
                    if b == 0:
                        col = CLIFF["dark"]
                    elif b == 1 and y > 18:
                        col = CLIFF["hi"]
                    px(im, x, y, col)
        # Side outlines
        if col_kind == "L":
            vline(im, 4, 15, T, CLIFF["deep"])
            vline(im, 5, 16, T, CLIFF["hi"])
        elif col_kind == "R":
            vline(im, 27, 15, T, CLIFF["deep"])
            vline(im, 26, 16, T, CLIFF["dark"])
        elif col_kind in ("iL", "iR"):
            # Corner grass cap over rock
            for y in range(14, T):
                for x in range(T):
                    if (col_kind == "iL" and x < 14 and y < 24) or (col_kind == "iR" and x >= 18 and y < 24):
                        px(im, x, y, grass_base.getpixel((x, y)))
    elif row_kind == "mid":
        x0 = 4 if col_kind == "L" else 0
        x1 = 28 if col_kind == "R" else 32
        for y in range(T):
            for x in range(x0, x1):
                # Layered craggy stone cliff face
                strata = (y // 8)
                b = ((x + strata * 5) % 11)
                if y % 8 == 0:
                    col = CLIFF["dark"]
                elif y % 8 == 1:
                    col = CLIFF["hi"]
                elif b == 0:
                    col = CLIFF["deep"]
                elif b < 4:
                    col = CLIFF["base"]
                else:
                    col = CLIFF["mid"]
                px(im, x, y, col)
        if col_kind == "L":
            vline(im, 4, 0, T, CLIFF["deep"])
            vline(im, 5, 0, T, CLIFF["hi"])
        elif col_kind == "R":
            vline(im, 27, 0, T, CLIFF["deep"])
            vline(im, 26, 0, T, CLIFF["dark"])
        elif col_kind == "moss":
            for (mx, my) in [(6, 4), (16, 12), (24, 6), (10, 22)]:
                rect(im, mx, my, mx + 5, my + 4, GRASS["base"])
                hline(im, mx, mx + 4, my, GRASS["hi"])
                hline(im, mx + 1, mx + 5, my + 4, GRASS["deep"])
        elif col_kind == "crevice":
            rect(im, 12, 8, 20, 24, CLIFF["deep"])
            rect(im, 13, 10, 19, 22, OUTLINE)
    elif row_kind == "bot":
        x0 = 4 if col_kind in ("L", "endL") else 0
        x1 = 28 if col_kind in ("R", "endR") else 32
        for y in range(0, 20):
            for x in range(x0, x1):
                b = ((x + (y // 6) * 4) % 10)
                if y == 19:
                    col = CLIFF["deep"]
                elif y > 15:
                    col = CLIFF["dark"]
                elif b == 0:
                    col = CLIFF["dark"]
                else:
                    col = CLIFF["mid"] if y > 8 else CLIFF["base"]
                px(im, x, y, col)
        # Cast shadow on grass below cliff
        for y in range(20, 25):
            for x in range(x0, x1):
                px(im, x, y, GRASS["deep"] if y < 22 else GRASS["dark"])
        if col_kind in ("L", "endL"):
            vline(im, 4, 0, 20, CLIFF["deep"])
        if col_kind in ("R", "endR"):
            vline(im, 27, 0, 20, CLIFF["deep"])
    return im


def make_retaining_wall_tile(row_kind, col_kind, grass_base):
    """Neater dressed stone terrace wall for elevated town plazas."""
    im = grass_base.copy()
    x0 = 3 if col_kind in ("L", "cL") else 0
    x1 = 29 if col_kind in ("R", "cR") else 32

    if row_kind == "top":
        # Top cap stone ledge
        rect(im, x0, 12, x1, 20, STONE["hi"])
        hline(im, x0, x1, 12, OUTLINE)
        hline(im, x0, x1, 13, (226, 228, 234, 255))
        hline(im, x0, x1, 19, STONE["dark"])
        hline(im, x0, x1, 20, OUTLINE)
        for sx in range(x0 + 8, x1, 8):
            vline(im, sx, 13, 20, STONE["mid"])
        # Upper stone wall courses below cap
        for y in range(21, T):
            for x in range(x0, x1):
                row_i = (y - 21) // 6
                bx = (x + row_i * 6) % 12
                if (y - 21) % 6 == 0 or bx == 0:
                    px(im, x, y, STONE["deep"])
                elif (y - 21) % 6 == 1:
                    px(im, x, y, STONE["hi"])
                else:
                    px(im, x, y, STONE["base"] if (x // 12 + row_i) % 2 == 0 else STONE["mid"])
        if col_kind in ("L", "cL"):
            vline(im, x0, 12, T, OUTLINE)
        if col_kind in ("R", "cR"):
            vline(im, x1 - 1, 12, T, OUTLINE)
    elif row_kind == "mid":
        for y in range(T):
            for x in range(x0, x1):
                row_i = y // 8
                bx = (x + row_i * 6) % 12
                if y % 8 == 0 or bx == 0:
                    px(im, x, y, STONE["deep"])
                elif y % 8 == 1:
                    px(im, x, y, STONE["hi"])
                else:
                    px(im, x, y, STONE["base"] if (x // 12 + row_i) % 2 == 0 else STONE["mid"])
        if col_kind == "L":
            vline(im, x0, 0, T, OUTLINE)
        elif col_kind == "R":
            vline(im, x1 - 1, 0, T, OUTLINE)
        elif col_kind == "ivy":
            # Draped ivy vines over stone wall
            for (ix, iy, iw, ih) in [(4, 0, 8, 16), (14, 0, 10, 22), (24, 0, 6, 12)]:
                for y in range(iy, iy + ih):
                    for x in range(ix, ix + iw):
                        if h2(x, y, 31) > 0.32 and (y - iy) < ih - abs(x - (ix + iw/2)):
                            px(im, x, y, LEAF["hi"] if y % 3 == 0 else LEAF["base"])
        elif col_kind == "grate":
            rect(im, 9, 8, 23, 24, OUTLINE)
            rect(im, 10, 9, 22, 23, STONE["deep"])
            for gx in range(12, 22, 3):
                vline(im, gx, 9, 23, STONE["hi"])
            hline(im, 10, 22, 16, STONE["hi"])
    elif row_kind == "bot":
        for y in range(0, 22):
            for x in range(x0, x1):
                row_i = y // 8
                bx = (x + row_i * 6) % 12
                if y == 21:
                    px(im, x, y, OUTLINE)
                elif y >= 18:
                    px(im, x, y, STONE["dark"])
                elif y % 8 == 0 or bx == 0:
                    px(im, x, y, STONE["deep"])
                else:
                    px(im, x, y, STONE["mid"])
        for y in range(22, 27):
            for x in range(x0, x1):
                px(im, x, y, GRASS["deep"] if y < 24 else GRASS["dark"])
        if col_kind in ("L", "cL"):
            vline(im, x0, 0, 22, OUTLINE)
        if col_kind in ("R", "cR"):
            vline(im, x1 - 1, 0, 22, OUTLINE)
    return im


def make_stairs_tile(row_kind, col_kind, wood=False):
    """Modular stone (or wooden) vertical flight of stairs (4 steps per 32px tile)."""
    pal = WOOD if wood else STONE
    im = new_tile()
    # 4 steps of 8px each
    x0 = 4 if col_kind in ("L", "single") else 0
    x1 = 28 if col_kind in ("R", "single") else 32
    y_start = 12 if row_kind == "top" else 0
    y_end = 22 if row_kind == "bot" else 32

    for y in range(y_start, y_end):
        step_y = y % 8
        for x in range(x0, x1):
            if step_y == 0:
                col = OUTLINE if wood else pal["deep"]
            elif step_y == 1:
                col = pal["hi"]
            elif step_y < 5:
                col = pal["base"]
            elif step_y == 5:
                col = pal["mid"]
            else:
                col = pal["dark"]
            px(im, x, y, col)

    # Side stone/wood rails
    if col_kind in ("L", "single"):
        rect(im, 0, y_start, 5, y_end, OUTLINE)
        rect(im, 1, y_start, 4, y_end, pal["hi"])
        vline(im, 3, y_start, y_end, pal["mid"])
    if col_kind in ("R", "single"):
        rect(im, 27, y_start, 32, y_end, OUTLINE)
        rect(im, 28, y_start, 31, y_end, pal["hi"])
        vline(im, 30, y_start, y_end, pal["mid"])
    if row_kind == "top":
        hline(im, x0, x1, y_start, OUTLINE)
    if row_kind == "bot":
        hline(im, x0, x1, y_end, OUTLINE)
    return im


def make_waterfall_tile(row_kind):
    """32x32 cliff waterfall (top, mid, splash-bot) for Magi-Nation scenic charm."""
    im = new_tile(bg=CLIFF["base"])
    # Rock borders on left and right (cols 0..4 and 27..31)
    rect(im, 0, 0, 5, T, CLIFF["dark"])
    rect(im, 27, 0, T, T, CLIFF["dark"])
    vline(im, 4, 0, T, CLIFF["deep"])
    vline(im, 27, 0, T, CLIFF["deep"])
    # Flowing water column x in [5..27)
    for y in range(T):
        for x in range(5, 27):
            stripe = (x - 5) % 5
            if stripe == 0 or stripe == 4:
                col = WATER["foam"] if (y + x) % 4 < 2 else WATER["hi"]
            elif stripe == 2:
                col = WATER["hi"] if (y // 3) % 2 == 0 else WATER["mid"]
            else:
                col = WATER["base"]
            px(im, x, y, col)
    if row_kind == "top":
        # Rounded water crest lip at top
        rect(im, 5, 0, 27, 5, WATER["base"])
        hline(im, 5, 27, 5, WATER["foam"])
        hline(im, 6, 26, 6, WATER["foam"])
        hline(im, 5, 27, 7, WATER["hi"])
    elif row_kind == "bot":
        # Foamy splash pool at base
        rect(im, 0, 22, T, T, WATER["base"])
        for cx, cy, rx, ry in [(10, 23, 6, 4), (16, 25, 8, 4), (22, 23, 6, 4)]:
            fill_ellipse(im, cx, cy, rx, ry, WATER["foam"])
        for cx, cy, rx, ry in [(12, 26, 5, 2), (20, 27, 5, 2)]:
            fill_ellipse(im, cx, cy, rx, ry, WATER["hi"])
    return im


def build_terrain_sheet():
    cols, rows = 16, 10
    sheet = Image.new("RGBA", (cols * T, rows * T), TRANSP)

    grass = [make_grass(i) for i in range(4)]
    dirt = [make_dirt(i) for i in range(3)]
    cobble = [make_cobble(i) for i in range(3)]
    water = [make_water(i) for i in range(3)]

    # Row 0: Base seamless ground tiles + 3 decorative overlays
    for i, g in enumerate(grass):
        paste_tile_opaque(sheet, g, i, 0)
    for i, d in enumerate(dirt):
        paste_tile_opaque(sheet, d, 4 + i, 0)
    for i, c in enumerate(cobble):
        paste_tile_opaque(sheet, c, 7 + i, 0)
    for i, w in enumerate(water):
        paste_tile_opaque(sheet, w, 10 + i, 0)
    paste_tile(sheet, make_overlay_flowers(), 13, 0)
    paste_tile(sheet, make_overlay_stepping_stones(), 14, 0)
    paste_tile(sheet, make_overlay_clover(), 15, 0)

    # Rows 1-3: 3 complete 13-tile transition sets (Grass<->Dirt, Grass<->Cobble, Dirt<->Cobble)
    paste_transition_block(sheet, 0, 1, grass[0], dirt[0], "grass_dirt")
    paste_transition_block(sheet, 5, 1, grass[0], cobble[0], "grass_cobble")
    paste_transition_block(sheet, 10, 1, dirt[0], cobble[0], "dirt_cobble")

    # Fill Col 15, Rows 1-3 with handy ground accents (cobble drain, dirt crossroads, grass wildflowers)
    drain = cobble[0].copy()
    rect(drain, 9, 9, 23, 23, OUTLINE)
    rect(drain, 10, 10, 22, 22, COBBLE["deep"])
    for gx in range(12, 21, 3):
        vline(drain, gx, 11, 21, COBBLE["dark"])
    paste_tile_opaque(sheet, drain, 15, 1)
    paste_tile_opaque(sheet, dirt[1], 15, 2)
    paste_tile_opaque(sheet, grass[2], 15, 3)

    # Rows 4-6: Grass<->Water transition (cols 0..4), Bridges (cols 5..10), Water decor (cols 11..14)
    paste_transition_block(sheet, 0, 4, grass[0], water[0], "grass_water")

    # Horizontal bridges: Row 4 = single-tile height (L,M,R); Rows 5-6 = 2-tile height (wide_top, wide_bot)
    for i, part in enumerate(["L", "M", "R"]):
        paste_tile(sheet, make_hbridge_tile(part, "single"), 5 + i, 4)
        paste_tile(sheet, make_hbridge_tile(part, "wide_top"), 5 + i, 5)
        paste_tile(sheet, make_hbridge_tile(part, "wide_bot"), 5 + i, 6)

    # Vertical bridges: Col 8 = single-tile width (T,M,B); Cols 9..10 = 2-tile width (wide_L, wide_R)
    for j, part in enumerate(["T", "M", "B"]):
        paste_tile(sheet, make_vbridge_tile(part, "single"), 8, 4 + j)
        paste_tile(sheet, make_vbridge_tile(part, "wide_L"), 9, 4 + j)
        paste_tile(sheet, make_vbridge_tile(part, "wide_R"), 10, 4 + j)

    # Water decor overlays
    paste_tile(sheet, make_water_decor("lilies"), 11, 4)
    paste_tile(sheet, make_water_decor("lotus"), 12, 4)
    paste_tile(sheet, make_water_decor("reeds"), 13, 4)
    paste_tile(sheet, make_water_decor("water_stones"), 14, 4)

    # Rows 7-9: Cliffs (cols 0..4), Stone Retaining Walls (cols 5..9), Stairs & Waterfall (cols 10..15)
    for i, ck in enumerate(["L", "M", "R", "iL", "iR"]):
        paste_tile_opaque(sheet, make_cliff_tile("top", ck, grass[0]), i, 7)
    for i, ck in enumerate(["L", "M", "R", "crevice", "moss"]):
        paste_tile_opaque(sheet, make_cliff_tile("mid", ck, grass[0]), i, 8)
    for i, ck in enumerate(["L", "M", "R", "endL", "endR"]):
        paste_tile_opaque(sheet, make_cliff_tile("bot", ck, grass[0]), i, 9)

    for i, ck in enumerate(["L", "M", "R", "cL", "cR"]):
        paste_tile_opaque(sheet, make_retaining_wall_tile("top", ck, grass[0]), 5 + i, 7)
    for i, ck in enumerate(["L", "M", "R", "ivy", "grate"]):
        paste_tile_opaque(sheet, make_retaining_wall_tile("mid", ck, grass[0]), 5 + i, 8)
    for i, ck in enumerate(["L", "M", "R", "cL", "cR"]):
        paste_tile_opaque(sheet, make_retaining_wall_tile("bot", ck, grass[0]), 5 + i, 9)

    # 3-wide stone stairs (cols 10..12)
    for j, rk in enumerate(["top", "mid", "bot"]):
        for i, ck in enumerate(["L", "M", "R"]):
            paste_tile(sheet, make_stairs_tile(rk, ck, wood=False), 10 + i, 7 + j)
        # 1-wide stone stairs (col 13)
        paste_tile(sheet, make_stairs_tile(rk, "single", wood=False), 13, 7 + j)
        # 1-wide wood steps (col 14)
        paste_tile(sheet, make_stairs_tile(rk, "single", wood=True), 14, 7 + j)
        # Cliff waterfall (col 15)
        paste_tile_opaque(sheet, make_waterfall_tile(rk), 15, 7 + j)

    sheet = enforce_hard_alpha(sheet)
    out_path = "/workspace/qualia_out/tilesets/fantasy_town/final/town_terrain.png"
    sheet.save(out_path)
    print("Saved", out_path, sheet.size)

    # Quick visual test: 2x preview of sheet + a 6x4 seamless tiling & transition test
    bg = Image.new("RGBA", sheet.size, (34, 38, 48, 255))
    bg.paste(sheet, (0, 0), sheet)
    bg.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("/tmp/test_terrain_2x.png")

if __name__ == "__main__":
    build_terrain_sheet()
