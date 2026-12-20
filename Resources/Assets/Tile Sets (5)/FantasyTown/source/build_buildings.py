"""Generate final/town_buildings.png (512x320, 16x10 tiles of 32x32)."""
import math
from PIL import Image
from palette import (
    T, OUTLINE, OUTLINE_SOFT, TRANSP,
    ROOF_RED, ROOF_BLUE, PLASTER, TIMBER, STONE, WOOD, GRASS, LEAF,
    WINDOW_LIT, WINDOW_DARK, GOLD, IRON, CRYSTAL_V, CRYSTAL_T,
    RED_CLOTH, TEAL_CLOTH, PURPLE_CLOTH, CREAM_CLOTH,
    h2, new_tile, px, rect, hline, vline, box_outline, fill_ellipse,
    add_outline, enforce_hard_alpha, paste_tile, paste_tile_opaque
)

# ==============================================================================
# 1. MODULAR SHINGLED ROOF KIT (8x3 block per palette: Terracotta & Slate-Blue)
# ==============================================================================

def draw_shingles(im, x0, y0, x1, y1, pal, row_offset=0):
    """Draws crisp overlapping RPG roof shingles (8px wide x 8px tall staggered rows)."""
    for y in range(max(0, y0), min(im.height, y1)):
        r_idx = (y + row_offset) // 8
        sy = (y + row_offset) % 8
        stag = (r_idx % 2) * 4
        for x in range(max(0, x0), min(im.width, x1)):
            sx = (x + stag) % 8
            # Scalloped bottom shadow curve per shingle
            is_bottom = (sy == 7) or (sy == 6 and sx in (0, 7))
            is_seam = (sx == 0 and sy >= 2)
            if is_bottom:
                col = pal["deep"]
            elif is_seam:
                col = pal["dark"]
            elif sy == 0:
                col = pal["mid"]
            elif sy == 1:
                col = pal["hi"]
            elif sy in (2, 3):
                col = pal["base"] if ((x + stag) // 8 + r_idx) % 3 != 0 else pal["hi"]
            elif sy == 4:
                col = pal["base"]
            else:
                col = pal["mid"]
            px(im, x, y, col)

def make_roof_kit(pal):
    """Returns dict of (dc, dr) -> 32x32 tile for an 8x3 modular roof kit."""
    tiles = {}

    # --- Row 0: Ridge (L, Mid, R), Gable Peak (L, Mid, R), Chimney, Dormer ---
    for i, kind in enumerate(["L", "M", "R"]):
        im = new_tile()
        x0 = 4 if kind == "L" else 0
        x1 = 28 if kind == "R" else 32
        # Shingles below ridge cap (y=12..32)
        draw_shingles(im, x0, 12, x1, T, pal)
        # Rounded horizontal ridge cap tiles (y=4..12)
        rect(im, x0, 4, x1, 13, OUTLINE)
        hline(im, x0, x1, 5, pal["hi"])
        hline(im, x0, x1, 6, pal["hi"])
        hline(im, x0, x1, 7, pal["base"])
        hline(im, x0, x1, 8, pal["base"])
        hline(im, x0, x1, 9, pal["mid"])
        hline(im, x0, x1, 10, pal["dark"])
        hline(im, x0, x1, 11, pal["deep"])
        # Ridge tile joints every 8px
        for rx in range(x0 + 8, x1, 8):
            vline(im, rx, 5, 12, pal["dark"])
            vline(im, rx + 1, 5, 10, pal["hi"])
        # Side wooden bargeboards on L/R
        if kind == "L":
            rect(im, 2, 4, 6, T, OUTLINE)
            rect(im, 3, 5, 5, T, TIMBER["hi"])
            vline(im, 4, 5, T, TIMBER["base"])
        elif kind == "R":
            rect(im, 26, 4, 30, T, OUTLINE)
            rect(im, 27, 5, 29, T, TIMBER["base"])
            vline(im, 27, 5, T, TIMBER["hi"])
        tiles[(i, 0)] = im

    # Gable Peak L, Mid, R (cols 3,4,5 row 0) — pitched triangular roof peak!
    # Peak Mid (col 4, row 0)
    im = new_tile()
    for y in range(6, T):
        half_w = min(16, (y - 6) * 16 // 22 + 2)
        cx = 16
        # Plaster gable triangle interior
        if y >= 14:
            iw = max(0, half_w - 5)
            rect(im, cx - iw, y, cx + iw, y + 1, PLASTER["base"])
        # Sloped roof trim on both sides
        for dx in range(-half_w, half_w):
            if abs(dx) >= max(0, half_w - 5) or y < 14:
                col = pal["hi"] if abs(dx) >= half_w - 2 else pal["base"]
                if abs(dx) == half_w - 1 or y == 6:
                    col = OUTLINE
                px(im, cx + dx, y, col)
    # Peak finial
    rect(im, 14, 3, 18, 7, OUTLINE)
    rect(im, 15, 4, 17, 6, TIMBER["hi"])
    tiles[(4, 0)] = im

    # Gable Peak L (col 3, row 0) & R (col 5, row 0) — lower sloped edges continuing peak
    for side, col_i in [("L", 3), ("R", 5)]:
        im = new_tile()
        for y in range(0, T):
            # Diagonal slope from corner
            edge = (T - 1 - y) if side == "L" else y
            for x in range(T):
                d = (x - edge) if side == "L" else (edge - x)
                if d >= 0:
                    if d < 2:
                        px(im, x, y, OUTLINE)
                    elif d < 6:
                        px(im, x, y, TIMBER["hi"] if d < 4 else TIMBER["dark"])
                    elif d < 12:
                        px(im, x, y, pal["base"] if (x + y) % 4 != 0 else pal["hi"])
                    else:
                        px(im, x, y, PLASTER["base"])
        tiles[(col_i, 0)] = im

    # Brick Chimney (col 6, row 0) — transparent BG so it drops onto any roof tile!
    im = new_tile()
    rect(im, 9, 4, 23, 28, OUTLINE)
    # Chimney cap
    rect(im, 7, 3, 25, 9, OUTLINE)
    rect(im, 8, 4, 24, 8, STONE["hi"])
    hline(im, 8, 24, 7, STONE["mid"])
    rect(im, 10, 5, 22, 6, STONE["deep"])  # Flue
    # Brick courses
    for y in range(9, 27):
        ri = (y - 9) // 4
        for x in range(10, 22):
            bx = (x + ri * 3) % 6
            if (y - 9) % 4 == 0 or bx == 0:
                px(im, x, y, STONE["deep"])
            else:
                px(im, x, y, ROOF_RED["mid"] if (x // 6 + ri) % 2 == 0 else ROOF_RED["base"])
    # Subtle puff of smoke
    fill_ellipse(im, 17, 1, 3, 1, (236, 240, 246, 255))
    tiles[(6, 0)] = im

    # Dormer Window (col 7, row 0) — sits on a roof slope!
    im = new_tile()
    draw_shingles(im, 0, 0, T, T, pal)
    # Mini gable roof over dormer
    for y in range(4, 14):
        hw = min(11, (y - 4) + 3)
        for dx in range(-hw, hw + 1):
            col = OUTLINE if abs(dx) >= hw - 1 or y == 4 else (pal["hi"] if dx < 0 else pal["mid"])
            px(im, 16 + dx, y, col)
    # Dormer timber frame & warm lit window
    rect(im, 8, 13, 24, 28, OUTLINE)
    rect(im, 9, 14, 23, 27, PLASTER["base"])
    rect(im, 11, 15, 21, 25, OUTLINE)
    rect(im, 12, 16, 20, 24, WINDOW_LIT["base"])
    rect(im, 12, 16, 16, 20, WINDOW_LIT["hi"])
    vline(im, 16, 16, 24, TIMBER["dark"])
    hline(im, 12, 20, 20, TIMBER["dark"])
    # Sill
    rect(im, 9, 25, 23, 28, OUTLINE)
    hline(im, 10, 22, 26, WOOD["hi"])
    tiles[(7, 0)] = im

    # --- Row 1: Upper Slope (L, Mid, R), Gable Slope (L, WallFill, R), Inner Corners L/R ---
    for i, kind in enumerate(["L", "M", "R"]):
        im = new_tile()
        x0 = 4 if kind == "L" else 0
        x1 = 28 if kind == "R" else 32
        draw_shingles(im, x0, 0, x1, T, pal)
        if kind == "L":
            rect(im, 2, 0, 6, T, OUTLINE)
            rect(im, 3, 0, 5, T, TIMBER["hi"])
            vline(im, 4, 0, T, TIMBER["base"])
        elif kind == "R":
            rect(im, 26, 0, 30, T, OUTLINE)
            rect(im, 27, 0, 29, T, TIMBER["base"])
        tiles[(i, 1)] = im

    # Gable Slope L (col 3), Gable Wall Fill (col 4), Gable Slope R (col 5)
    for side, col_i in [("L", 3), ("R", 5)]:
        im = new_tile()
        if side == "L":
            draw_shingles(im, 2, 0, 12, T, pal)
            rect(im, 11, 0, 14, T, OUTLINE)
            rect(im, 14, 0, T, T, PLASTER["base"])
            vline(im, 14, 0, T, PLASTER["mid"])
        else:
            rect(im, 0, 0, 18, T, PLASTER["base"])
            vline(im, 17, 0, T, PLASTER["mid"])
            rect(im, 18, 0, 21, T, OUTLINE)
            draw_shingles(im, 21, 0, 30, T, pal)
        tiles[(col_i, 1)] = im

    # Gable wall fill with timber framing (col 4, row 1)
    im = new_tile(bg=PLASTER["base"])
    rect(im, 0, 0, T, 4, TIMBER["dark"])
    rect(im, 0, 1, T, 3, TIMBER["base"])
    rect(im, 14, 0, 18, T, TIMBER["dark"])
    rect(im, 15, 0, 17, T, TIMBER["base"])
    tiles[(4, 1)] = im

    # Inner roof corners L/R (cols 6, 7 row 1) — for L-shaped buildings!
    for side, col_i in [("L", 6), ("R", 7)]:
        im = new_tile()
        draw_shingles(im, 0, 0, T, T, pal)
        for i in range(T):
            x = i if side == "L" else (T - 1 - i)
            px(im, x, i, pal["deep"])
            px(im, max(0, min(31, x + 1)), i, pal["hi"])
        tiles[(col_i, 1)] = im

    # --- Row 2: Bottom Eaves (L, Mid, R), Eaves Gable L/Shadow/R, Side Roof L/R ---
    for i, kind in enumerate(["L", "M", "R"]):
        im = new_tile()
        x0 = 4 if kind == "L" else 0
        x1 = 28 if kind == "R" else 32
        draw_shingles(im, x0, 0, x1, 24, pal)
        # Scalloped bottom shingle edge + wooden fascia + cast shadow
        for x in range(x0, x1):
            scallop = 24 if (x % 8) in (0, 7) else 25
            px(im, x, scallop - 1, pal["dark"])
            px(im, x, scallop, OUTLINE)
        rect(im, x0, 25, x1, 29, TIMBER["dark"])
        hline(im, x0, x1, 26, TIMBER["hi"])
        hline(im, x0, x1, 27, TIMBER["base"])
        hline(im, x0, x1, 29, OUTLINE)
        # Side trim
        if kind == "L":
            rect(im, 2, 0, 6, 29, OUTLINE)
            rect(im, 3, 0, 5, 28, TIMBER["hi"])
        elif kind == "R":
            rect(im, 26, 0, 30, 29, OUTLINE)
            rect(im, 27, 0, 29, 28, TIMBER["base"])
        tiles[(i, 2)] = im

    # Gable eaves L, Overhang Shadow, Gable eaves R (cols 3,4,5 row 2)
    for col_i, kind in [(3, "L"), (4, "M"), (5, "R")]:
        im = new_tile()
        x0 = 2 if kind == "L" else 0
        x1 = 30 if kind == "R" else 32
        draw_shingles(im, x0, 0, x1, 18, pal)
        hline(im, x0, x1, 18, OUTLINE)
        rect(im, x0, 19, x1, 23, TIMBER["base"])
        hline(im, x0, x1, 19, TIMBER["hi"])
        hline(im, x0, x1, 23, OUTLINE)
        tiles[(col_i, 2)] = im

    # Side-facing roof slopes L/R (cols 6,7 row 2)
    for col_i, side in [(6, "L"), (7, "R")]:
        im = new_tile()
        if side == "L":
            draw_shingles(im, 6, 0, T, T, pal)
            rect(im, 4, 0, 7, T, OUTLINE)
            vline(im, 5, 0, T, TIMBER["hi"])
        else:
            draw_shingles(im, 0, 0, 26, T, pal)
            rect(im, 25, 0, 28, T, OUTLINE)
            vline(im, 26, 0, T, TIMBER["base"])
        tiles[(col_i, 2)] = im

    return tiles


# ==============================================================================
# 2. MODULAR WALL KITS (8x3 block per material: Half-Timbered Plaster & Stone)
# ==============================================================================

def draw_plaster_bg(im, shaded_top=False):
    rect(im, 0, 0, T, T, PLASTER["base"])
    # Subtle warm plaster texture
    for y in range(T):
        for x in range(T):
            r = h2(x, y, 101)
            if r > 0.92:
                px(im, x, y, PLASTER["hi"])
            elif r < 0.08:
                px(im, x, y, PLASTER["mid"])
    if shaded_top:
        # Roof eaves cast shadow band at top of wall!
        rect(im, 0, 0, T, 3, PLASTER["shd"])
        rect(im, 0, 3, T, 6, PLASTER["dark"])
        rect(im, 0, 6, T, 8, PLASTER["mid"])

def draw_timber_beam_h(im, y0, h=4):
    rect(im, 0, y0, T, y0 + h, OUTLINE)
    hline(im, 0, T, y0 + 1, TIMBER["hi"])
    if h >= 4:
        hline(im, 0, T, y0 + 2, TIMBER["base"])

def draw_timber_post_v(im, x0, w=5):
    rect(im, x0, 0, x0 + w, T, OUTLINE)
    vline(im, x0 + 1, 0, T, TIMBER["hi"])
    rect(im, x0 + 2, 0, x0 + w - 1, T, TIMBER["base"])

def make_plaster_wall_kit():
    tiles = {}
    # Row 0 (sheet row 3): Upper wall under eaves
    for i in range(8):
        im = new_tile()
        draw_plaster_bg(im, shaded_top=True)
        draw_timber_beam_h(im, 6, 4)
        if i in (0, 5):
            draw_timber_post_v(im, 0, 5)
        if i in (2, 6):
            draw_timber_post_v(im, T - 5, 5)
        if i == 3:
            draw_timber_post_v(im, 14, 4)
        if i == 4:
            # Diagonal half-timber cross brace
            for k in range(10, T):
                for d in (-1, 0, 1):
                    px(im, k - 10 + d, k, TIMBER["dark"] if d != 0 else TIMBER["base"])
                    px(im, T - 1 - (k - 10) + d, k, TIMBER["dark"] if d != 0 else TIMBER["base"])
        if i == 7:
            # Plain plaster under-eaves (no extra beams)
            im = new_tile()
            draw_plaster_bg(im, shaded_top=True)
        tiles[(i, 0)] = im

    # Row 1 (sheet row 4): Main wall body
    for i in range(8):
        im = new_tile()
        draw_plaster_bg(im, shaded_top=False)
        draw_timber_beam_h(im, 0, 3)
        if i == 0:
            draw_timber_post_v(im, 0, 5)
        elif i == 2:
            draw_timber_post_v(im, T - 5, 5)
        elif i == 3:
            draw_timber_post_v(im, 14, 4)
        elif i == 4:
            # Cross brace
            for k in range(3, T):
                px(im, k, k, TIMBER["base"]); px(im, k - 1, k, TIMBER["dark"])
                px(im, T - 1 - k, k, TIMBER["base"]); px(im, T - k, k, TIMBER["dark"])
        elif i == 5:
            # Decorative timber arch top
            for x in range(T):
                dy = int(8 - 8 * math.sin(math.pi * x / 31.0))
                rect(im, x, 0, x + 1, dy + 4, TIMBER["base"])
                px(im, x, dy + 4, OUTLINE)
        elif i == 6:
            # Small wall shield/crest accent
            rect(im, 11, 8, 21, 22, OUTLINE)
            rect(im, 12, 9, 20, 21, RED_CLOTH["base"])
            rect(im, 15, 11, 17, 19, GOLD["hi"])
            rect(im, 13, 14, 19, 16, GOLD["hi"])
        elif i == 7:
            im = new_tile()
            draw_plaster_bg(im, shaded_top=False)
        tiles[(i, 1)] = im

    # Row 2 (sheet row 5): Stone foundation plinth + ground contact shadow
    for i in range(8):
        im = new_tile()
        draw_plaster_bg(im, shaded_top=False)
        # Wooden wainscot trim at y=16..19
        draw_timber_beam_h(im, 16, 4)
        # Stone foundation courses y=20..30
        for y in range(20, 30):
            ri = (y - 20) // 5
            for x in range(T):
                bx = (x + ri * 5) % 10
                if y == 29:
                    px(im, x, y, OUTLINE)
                elif (y - 20) % 5 == 0 or bx == 0:
                    px(im, x, y, STONE["deep"])
                elif (y - 20) % 5 == 1:
                    px(im, x, y, STONE["hi"])
                else:
                    px(im, x, y, STONE["base"] if (x // 10 + ri) % 2 == 0 else STONE["mid"])
        # Ground contact shadow band (solid dark pixel line at bottom of tile)
        hline(im, 0, T, 30, OUTLINE)
        hline(im, 0, T, 31, (38, 27, 42, 180))  # will harden to 255 or keep crisp dark shadow
        # Actually keep 1px crisp dark base + transparent row 31 so it sits cleanly on any ground!
        hline(im, 0, T, 31, TRANSP)

        if i in (0, 3):
            draw_timber_post_v(im, 0, 5)
            # Corner quoins on foundation
            rect(im, 0, 20, 6, 30, OUTLINE)
            rect(im, 1, 21, 5, 29, STONE["hi"])
        if i in (2, 4):
            draw_timber_post_v(im, T - 5, 5)
            rect(im, T - 6, 20, T, 30, OUTLINE)
            rect(im, T - 5, 21, T - 1, 29, STONE["mid"])
        if i == 6:
            # Cellar vent grate in foundation
            rect(im, 9, 21, 23, 29, OUTLINE)
            rect(im, 10, 22, 22, 28, STONE["deep"])
            for gx in range(12, 21, 3):
                vline(im, gx, 22, 28, IRON["hi"])
        tiles[(i, 2)] = im

    return tiles


def draw_stone_wall_bg(im, shaded_top=False):
    for y in range(T):
        ri = y // 8
        for x in range(T):
            bx = (x + ri * 6) % 12
            if y % 8 == 0 or bx == 0:
                col = STONE["deep"]
            elif y % 8 == 1:
                col = STONE["hi"]
            else:
                col = STONE["base"] if ((x + ri * 6) // 12 + ri) % 2 == 0 else STONE["mid"]
            if shaded_top and y < 5:
                col = STONE["dark"] if y >= 2 else STONE["deep"]
            px(im, x, y, col)

def make_stone_wall_kit():
    tiles = {}
    # Row 0: Upper dressed stone wall with cornice trim
    for i in range(8):
        im = new_tile()
        draw_stone_wall_bg(im, shaded_top=True)
        # Molded stone cornice at y=5..9
        hline(im, 0, T, 5, OUTLINE)
        hline(im, 0, T, 6, STONE["hi"])
        hline(im, 0, T, 7, STONE["base"])
        hline(im, 0, T, 8, STONE["dark"])
        if i in (0, 5):
            # Left dressed corner quoins
            for qy in range(0, T, 8):
                qw = 7 if (qy // 8) % 2 == 0 else 5
                rect(im, 0, qy, qw, qy + 8, OUTLINE)
                rect(im, 1, qy + 1, qw - 1, qy + 7, STONE["hi"])
        if i in (2, 6):
            for qy in range(0, T, 8):
                qw = 7 if (qy // 8) % 2 == 0 else 5
                rect(im, T - qw, qy, T, qy + 8, OUTLINE)
                rect(im, T - qw + 1, qy + 1, T - 1, qy + 7, STONE["mid"])
        if i == 3:
            # Stone pilaster
            rect(im, 12, 0, 20, T, OUTLINE)
            rect(im, 13, 0, 19, T, STONE["hi"])
            vline(im, 18, 0, T, STONE["mid"])
        tiles[(i, 0)] = im

    # Row 1: Main dressed stone wall
    for i in range(8):
        im = new_tile()
        draw_stone_wall_bg(im, shaded_top=False)
        if i == 0:
            for qy in range(0, T, 8):
                qw = 7 if (qy // 8) % 2 == 0 else 5
                rect(im, 0, qy, qw, qy + 8, OUTLINE)
                rect(im, 1, qy + 1, qw - 1, qy + 7, STONE["hi"])
        elif i == 2:
            for qy in range(0, T, 8):
                qw = 7 if (qy // 8) % 2 == 0 else 5
                rect(im, T - qw, qy, T, qy + 8, OUTLINE)
                rect(im, T - qw + 1, qy + 1, T - 1, qy + 7, STONE["mid"])
        elif i == 3:
            rect(im, 12, 0, 20, T, OUTLINE)
            rect(im, 13, 0, 19, T, STONE["hi"])
        elif i == 5:
            # Stone arch header
            for x in range(T):
                dy = int(10 - 10 * math.sin(math.pi * x / 31.0))
                rect(im, x, 0, x + 1, dy + 4, STONE["hi"])
                px(im, x, dy + 4, OUTLINE)
        elif i == 6:
            # Glowing crystal sconce inlaid in forge stone wall!
            rect(im, 12, 8, 20, 22, OUTLINE)
            rect(im, 13, 9, 19, 21, CRYSTAL_V["mid"])
            rect(im, 14, 10, 18, 18, CRYSTAL_V["base"])
            rect(im, 15, 11, 17, 15, CRYSTAL_V["hi"])
        tiles[(i, 1)] = im

    # Row 2: Heavy stone foundation base
    for i in range(8):
        im = new_tile()
        draw_stone_wall_bg(im, shaded_top=False)
        hline(im, 0, T, 17, OUTLINE)
        hline(im, 0, T, 18, STONE["hi"])
        for y in range(19, 30):
            for x in range(T):
                if y == 29:
                    px(im, x, y, OUTLINE)
                elif x % 16 == 0 or y == 24:
                    px(im, x, y, STONE["deep"])
                else:
                    px(im, x, y, STONE["dark"] if y > 24 else STONE["mid"])
        hline(im, 0, T, 30, OUTLINE)
        hline(im, 0, T, 31, TRANSP)
        if i in (0, 3):
            rect(im, 0, 18, 7, 30, OUTLINE)
            rect(im, 1, 19, 6, 29, STONE["hi"])
        if i in (2, 4):
            rect(im, T - 7, 18, T, 30, OUTLINE)
            rect(im, T - 6, 19, T - 1, 29, STONE["mid"])
        if i == 6:
            rect(im, 9, 20, 23, 29, OUTLINE)
            rect(im, 10, 21, 22, 28, STONE["deep"])
            for gx in range(12, 21, 3):
                vline(im, gx, 21, 28, IRON["hi"])
        tiles[(i, 2)] = im

    return tiles


# ==============================================================================
# 3. DOORS (32x64, 64x64, 32x32) & WINDOWS (32x32)
# ==============================================================================

def make_tall_cottage_door(open_door=False):
    """32x64 tall cottage wooden door (transparent BG so it overlays any wall!)."""
    im = Image.new("RGBA", (T, T * 2), TRANSP)
    # Outer timber doorframe
    rect(im, 3, 14, 29, 62, OUTLINE)
    rect(im, 4, 15, 28, 61, TIMBER["base"])
    hline(im, 4, 28, 15, TIMBER["hi"])
    vline(im, 4, 15, 61, TIMBER["hi"])
    # Door opening (x=7..25, y=18..60)
    rect(im, 6, 17, 26, 61, OUTLINE)
    if open_door:
        rect(im, 7, 18, 25, 60, (28, 20, 34, 255))
        # Warm interior floor glow at bottom
        rect(im, 7, 52, 25, 60, (78, 56, 44, 255))
        rect(im, 7, 56, 25, 60, (116, 84, 58, 255))
    else:
        # Vertical wooden door planks
        for x in range(7, 25):
            if (x - 7) % 6 == 0:
                vline(im, x, 18, 60, WOOD["deep"])
            else:
                col = WOOD["hi"] if (x - 7) % 6 == 1 else WOOD["base"]
                vline(im, x, 18, 60, col)
        # Iron strap hinges
        rect(im, 7, 25, 15, 28, IRON["dark"])
        hline(im, 8, 14, 26, IRON["hi"])
        rect(im, 7, 48, 15, 51, IRON["dark"])
        hline(im, 8, 14, 49, IRON["hi"])
        # Brass door ring handle
        rect(im, 20, 38, 24, 42, OUTLINE)
        rect(im, 21, 39, 23, 41, GOLD["hi"])
    # Stone threshold step
    rect(im, 2, 59, 30, 63, OUTLINE)
    rect(im, 3, 60, 29, 62, STONE["hi"])
    return im

def make_double_inn_door():
    """64x64 grand double Inn/Shop entrance with lit transom window!"""
    im = Image.new("RGBA", (T * 2, T * 2), TRANSP)
    # Grand timber portico frame
    rect(im, 4, 8, 60, 62, OUTLINE)
    rect(im, 5, 9, 59, 61, TIMBER["base"])
    hline(im, 5, 59, 9, TIMBER["hi"])
    # Warm lit transom window across top (y=12..22)
    rect(im, 9, 12, 55, 23, OUTLINE)
    rect(im, 10, 13, 54, 22, WINDOW_LIT["base"])
    rect(im, 10, 13, 54, 17, WINDOW_LIT["hi"])
    for mx in range(18, 54, 9):
        vline(im, mx, 13, 22, TIMBER["dark"])
    # Double wooden doors (y=25..59)
    rect(im, 9, 25, 55, 60, OUTLINE)
    for x in range(10, 54):
        if x == 31 or x == 32:
            vline(im, x, 26, 59, OUTLINE)
        elif (x - 10) % 5 == 0:
            vline(im, x, 26, 59, WOOD["deep"])
        else:
            vline(im, x, 26, 59, WOOD["base"] if (x - 10) % 5 != 1 else WOOD["hi"])
    # Recessed decorative panels on each door
    for (px0, px1) in [(13, 28), (36, 51)]:
        box_outline(im, px0, 29, px1, 41, WOOD["dark"])
        box_outline(im, px0, 44, px1, 56, WOOD["dark"])
    # Twin brass handles
    rect(im, 27, 41, 30, 45, GOLD["hi"])
    rect(im, 34, 41, 37, 45, GOLD["hi"])
    # Wide stone step
    rect(im, 2, 59, 62, 64, OUTLINE)
    rect(im, 3, 60, 61, 63, STONE["hi"])
    hline(im, 3, 61, 62, STONE["mid"])
    return im

def make_forge_arch_door(open_door=False):
    """32x64 stone-arched Gemsmith Forge door."""
    im = Image.new("RGBA", (T, T * 2), TRANSP)
    # Stone arch surround
    for y in range(12, 62):
        for x in range(2, 30):
            if y < 26:
                d = math.hypot(x - 15.5, y - 26.0)
                if d > 14.0:
                    continue
                if d > 12.6:
                    px(im, x, y, OUTLINE)
                elif d > 9.0:
                    px(im, x, y, STONE["hi"] if (x + y) % 5 != 0 else STONE["dark"])
                elif d > 8.0:
                    px(im, x, y, OUTLINE)
                else:
                    px(im, x, y, (46, 30, 64, 255) if open_door else WOOD["dark"])
            else:
                if x in (2, 29):
                    px(im, x, y, OUTLINE)
                elif x < 7 or x > 24:
                    px(im, x, y, STONE["hi"] if y % 6 != 0 else STONE["deep"])
                elif x in (7, 24):
                    px(im, x, y, OUTLINE)
                else:
                    if open_door:
                        # Glowing violet-amber crystal forge interior
                        col = (76, 44, 112, 255) if y > 42 else (42, 28, 62, 255)
                        if y > 52:
                            col = (152, 92, 188, 255)
                        px(im, x, y, col)
                    else:
                        col = WOOD["mid"] if (x % 4 != 0) else WOOD["deep"]
                        px(im, x, y, col)
    if not open_door:
        # Iron reinforcement bands & crystal emblem
        rect(im, 8, 30, 24, 33, IRON["dark"]); hline(im, 8, 24, 31, IRON["hi"])
        rect(im, 8, 48, 24, 51, IRON["dark"]); hline(im, 8, 24, 49, IRON["hi"])
        # Small crystal diamond inset
        px(im, 16, 38, CRYSTAL_T["hi"]); px(im, 15, 39, CRYSTAL_T["base"]); px(im, 17, 39, CRYSTAL_T["base"])
        px(im, 16, 39, CRYSTAL_T["hi"]); px(im, 16, 40, CRYSTAL_T["mid"])
    rect(im, 2, 59, 30, 63, OUTLINE)
    rect(im, 3, 60, 29, 62, STONE["hi"])
    return im

def make_window(style="shutter_dark"):
    """32x32 window overlay (transparent BG)."""
    im = new_tile()
    pal = WINDOW_LIT if "lit" in style else WINDOW_DARK

    if style == "round":
        fill_ellipse(im, 16, 16, 10, 10, OUTLINE)
        fill_ellipse(im, 16, 16, 9, 9, TIMBER["base"])
        fill_ellipse(im, 16, 16, 7, 7, OUTLINE)
        fill_ellipse(im, 16, 16, 6, 6, WINDOW_LIT["base"])
        fill_ellipse(im, 14, 14, 3, 3, WINDOW_LIT["hi"])
        vline(im, 16, 10, 22, TIMBER["dark"])
        hline(im, 10, 22, 16, TIMBER["dark"])
        return im

    if style == "forge_arch":
        for y in range(4, 27):
            for x in range(6, 26):
                if y < 14:
                    d = math.hypot(x - 15.5, y - 14.0)
                    if d > 10.0: continue
                    if d > 8.8: px(im, x, y, OUTLINE)
                    elif d > 6.5: px(im, x, y, STONE["hi"])
                    elif d > 5.5: px(im, x, y, OUTLINE)
                    else: px(im, x, y, WINDOW_LIT["hi"] if x < 16 else WINDOW_LIT["base"])
                else:
                    if x in (6, 25): px(im, x, y, OUTLINE)
                    elif x < 9 or x > 22: px(im, x, y, STONE["hi"] if y % 5 != 0 else STONE["mid"])
                    elif x in (9, 22): px(im, x, y, OUTLINE)
                    else: px(im, x, y, WINDOW_LIT["base"] if y < 22 else WINDOW_LIT["mid"])
        # Mullion bars
        vline(im, 16, 8, 25, IRON["dark"])
        hline(im, 10, 22, 17, IRON["dark"])
        rect(im, 5, 25, 27, 29, OUTLINE)
        rect(im, 6, 26, 26, 28, STONE["hi"])
        return im

    if style in ("shop_L", "shop_R"):
        x0 = 2 if style == "shop_L" else 0
        x1 = 30 if style == "shop_R" else 32
        rect(im, x0, 5, x1, 27, OUTLINE)
        rect(im, x0 + (1 if style == "shop_L" else 0), 6, x1 - (1 if style == "shop_R" else 0), 26, TIMBER["base"])
        ix0 = 5 if style == "shop_L" else 0
        ix1 = 27 if style == "shop_R" else 32
        rect(im, ix0, 8, ix1, 24, WINDOW_LIT["base"])
        rect(im, ix0, 8, ix1, 14, WINDOW_LIT["hi"])
        # Panes
        for mx in range(8, 28, 8):
            vline(im, mx, 8, 24, TIMBER["dark"])
        hline(im, ix0, ix1, 16, TIMBER["dark"])
        rect(im, x0, 25, x1, 29, OUTLINE)
        hline(im, x0 + 1, x1 - 1, 26, WOOD["hi"])
        hline(im, x0 + 1, x1 - 1, 27, WOOD["base"])
        return im

    # Standard shuttered / flowerbox / shopfront window
    if "shutter" in style or "flower" in style:
        # Side shutters (deep teal-wood)
        for (sx0, sx1) in [(2, 8), (24, 30)]:
            rect(im, sx0, 6, sx1, 25, OUTLINE)
            rect(im, sx0 + 1, 7, sx1 - 1, 24, TEAL_CLOTH["base"])
            for ly in range(9, 24, 3):
                hline(im, sx0 + 1, sx1 - 1, ly, TEAL_CLOTH["dark"])
                hline(im, sx0 + 1, sx1 - 1, ly - 1, TEAL_CLOTH["hi"])

    # Main window frame
    fx0, fx1 = (8, 24) if ("shutter" in style or "flower" in style) else (4, 28)
    rect(im, fx0, 5, fx1, 26, OUTLINE)
    rect(im, fx0 + 1, 6, fx1 - 1, 25, TIMBER["base"])
    rect(im, fx0 + 2, 7, fx1 - 2, 24, OUTLINE)
    rect(im, fx0 + 3, 8, fx1 - 3, 23, pal["base"])
    # Highlight glass reflection
    rect(im, fx0 + 3, 8, fx0 + 8, 13, pal["hi"])
    px(im, fx0 + 4, 15, pal["hi"])
    # Mullions
    vline(im, 16, 8, 23, TIMBER["dark"])
    hline(im, fx0 + 3, fx1 - 3, 15, TIMBER["dark"])
    # Sill
    rect(im, fx0 - 1, 24, fx1 + 1, 28, OUTLINE)
    hline(im, fx0, fx1, 25, WOOD["hi"])
    hline(im, fx0, fx1, 26, WOOD["base"])

    if "flower" in style:
        # Overflowing wooden flowerbox
        rect(im, 7, 23, 25, 30, OUTLINE)
        rect(im, 8, 24, 24, 29, WOOD["base"])
        hline(im, 8, 24, 25, WOOD["hi"])
        # Greenery & red/yellow blooms
        for bx in range(8, 24, 2):
            px(im, bx, 22, LEAF["base"]); px(im, bx + 1, 23, LEAF["dark"])
        for fx, fc in [(10, (242, 86, 86, 255)), (15, (252, 222, 86, 255)), (20, (242, 86, 86, 255)), (23, (132, 188, 252, 255))]:
            rect(im, fx, 20, fx + 2, 22, fc)
    return im


# ==============================================================================
# 4. AWNINGS, NPC HANGING SIGNS & FACADE ACCENTS (Rows 8-9)
# ==============================================================================

def make_awning(kind, cloth_pal):
    """32x32 striped shop awning (L, M, R)."""
    im = new_tile()
    x0 = 2 if kind == "L" else 0
    x1 = 30 if kind == "R" else 32
    # Sloped canopy y=6..23
    for y in range(6, 24):
        for x in range(x0, x1):
            stripe = ((x // 4) % 2 == 0)
            p = cloth_pal if stripe else CREAM_CLOTH
            if y == 6:
                col = OUTLINE
            elif y < 10:
                col = p["hi"]
            elif y < 19:
                col = p["base"]
            else:
                col = p["dark"]
            px(im, x, y, col)
    # Scalloped valance edge y=24..27
    for x in range(x0, x1):
        sc = 26 if (x % 4) in (1, 2) else 25
        p = cloth_pal if ((x // 4) % 2 == 0) else CREAM_CLOTH
        for y in range(23, sc):
            px(im, x, y, p["dark"])
        px(im, x, sc, OUTLINE)
    if kind == "L":
        vline(im, 2, 6, 26, OUTLINE)
    if kind == "R":
        vline(im, 29, 6, 26, OUTLINE)
    return im

def make_shop_sign(kind="inn"):
    """32x32 hanging town shop sign tailored to Qualia's NPCs."""
    im = new_tile()
    # Wrought-iron wall bracket at top
    rect(im, 0, 5, 26, 8, OUTLINE)
    hline(im, 1, 25, 6, IRON["hi"])
    rect(im, 0, 3, 3, 14, OUTLINE)  # Wall mount plate
    px(im, 1, 4, IRON["hi"]); px(im, 1, 12, IRON["hi"])
    # Hanging chains
    vline(im, 8, 8, 12, IRON["base"])
    vline(im, 22, 8, 12, IRON["base"])
    # Wooden sign plaque (x=5..26, y=11..28)
    rect(im, 5, 11, 26, 28, OUTLINE)
    rect(im, 6, 12, 25, 27, WOOD["base"])
    box_outline(im, 6, 12, 25, 27, WOOD["hi"])
    rect(im, 7, 13, 24, 26, WOOD["dark"])

    if kind == "inn":
        # Foaming golden mug + crescent moon
        rect(im, 11, 17, 19, 24, GOLD["base"])
        rect(im, 12, 18, 16, 23, GOLD["hi"])
        rect(im, 19, 18, 22, 22, GOLD["base"])  # Mug handle
        px(im, 20, 19, WOOD["dark"]); px(im, 20, 20, WOOD["dark"])
        rect(im, 11, 15, 19, 17, CREAM_CLOTH["hi"])  # Foam head
        px(im, 12, 14, CREAM_CLOTH["hi"]); px(im, 16, 14, CREAM_CLOTH["hi"])
    elif kind == "merchant":
        # Golden coin pouch / scales
        fill_ellipse(im, 15, 21, 5, 4, GOLD["base"])
        fill_ellipse(im, 14, 20, 3, 2, GOLD["hi"])
        rect(im, 13, 15, 18, 18, GOLD["dark"])
        hline(im, 12, 19, 17, RED_CLOTH["hi"])  # Drawstring tie
        # Sparkle coin
        px(im, 21, 16, GOLD["hi"]); px(im, 21, 15, GOLD["hi"])
    elif kind == "forge":
        # Glowing faceted violet & teal Qualia crystal!
        pts = [(15, 14), (16, 14), (14, 15), (15, 15), (16, 15), (17, 15),
               (13, 16), (14, 16), (15, 16), (16, 16), (17, 16), (18, 16)]
        for y in range(14, 25):
            hw = 4 - abs(y - 19) * 4 // 6
            for dx in range(-hw, hw + 1):
                col = CRYSTAL_V["hi"] if dx < 0 and y < 20 else (CRYSTAL_V["base"] if dx <= 0 else CRYSTAL_V["mid"])
                px(im, 15 + dx, y, col)
        # Side teal shard
        rect(im, 19, 18, 22, 23, CRYSTAL_T["base"])
        px(im, 20, 17, CRYSTAL_T["hi"]); px(im, 20, 19, CRYSTAL_T["hi"])
    else:
        # Blank heraldic shield plaque
        rect(im, 11, 15, 20, 24, CREAM_CLOTH["base"])
        hline(im, 12, 19, 17, WOOD["mid"])
        hline(im, 12, 19, 20, WOOD["mid"])
    return im


def build_buildings_sheet():
    cols, rows = 16, 10
    sheet = Image.new("RGBA", (cols * T, rows * T), TRANSP)

    # Rows 0-2: Terracotta Roof Kit (cols 0..7) & Slate-Blue Roof Kit (cols 8..15)
    for (dc, dr), tile in make_roof_kit(ROOF_RED).items():
        paste_tile(sheet, tile, dc, dr)
    for (dc, dr), tile in make_roof_kit(ROOF_BLUE).items():
        paste_tile(sheet, tile, 8 + dc, dr)

    # Rows 3-5: Half-Timbered Plaster Wall Kit (cols 0..7) & Dressed Stone Wall Kit (cols 8..15)
    for (dc, dr), tile in make_plaster_wall_kit().items():
        paste_tile(sheet, tile, dc, 3 + dr)
    for (dc, dr), tile in make_stone_wall_kit().items():
        paste_tile(sheet, tile, 8 + dc, 3 + dr)

    # Rows 6-7: Doors (cols 0..9) & Windows (cols 10..15)
    # 32x64 and 64x64 tall doors
    sheet.paste(make_tall_cottage_door(False), (0 * T, 6 * T), make_tall_cottage_door(False))
    sheet.paste(make_tall_cottage_door(True),  (1 * T, 6 * T), make_tall_cottage_door(True))
    inn_d = make_double_inn_door()
    sheet.paste(inn_d, (2 * T, 6 * T), inn_d)
    sheet.paste(make_forge_arch_door(False), (4 * T, 6 * T), make_forge_arch_door(False))
    sheet.paste(make_forge_arch_door(True),  (5 * T, 6 * T), make_forge_arch_door(True))

    # Row 6, cols 6..9: 32x32 compact doors
    for ci, (open_d, hatch) in enumerate([(False, False), (True, False), (False, True), (False, "side")]):
        im = new_tile()
        if hatch is True:
            # Cellar hatch
            rect(im, 4, 8, 28, 28, OUTLINE)
            rect(im, 5, 9, 27, 27, WOOD["base"])
            for y in range(13, 27, 4): hline(im, 5, 27, y, WOOD["deep"])
            rect(im, 14, 15, 18, 19, IRON["hi"])
        else:
            rect(im, 5, 2, 27, 31, OUTLINE)
            rect(im, 6, 3, 26, 30, TIMBER["base"])
            rect(im, 8, 5, 24, 30, OUTLINE)
            if open_d:
                rect(im, 9, 6, 23, 29, (28, 20, 34, 255))
            else:
                for x in range(9, 23):
                    vline(im, x, 6, 29, WOOD["deep"] if (x - 9) % 5 == 0 else WOOD["base"])
                rect(im, 19, 17, 22, 20, GOLD["hi"])
        paste_tile(sheet, im, 6 + ci, 6)

    # Row 7, cols 6..9: Doorsteps & thresholds
    for ci, kind in enumerate(["stone", "wood", "cobble", "mat"]):
        im = new_tile()
        if kind == "stone":
            rect(im, 3, 10, 29, 24, OUTLINE)
            rect(im, 4, 11, 28, 19, STONE["hi"])
            rect(im, 4, 19, 28, 23, STONE["mid"])
        elif kind == "wood":
            rect(im, 3, 10, 29, 24, OUTLINE)
            rect(im, 4, 11, 28, 23, WOOD["base"])
            hline(im, 4, 28, 12, WOOD["hi"]); hline(im, 4, 28, 17, WOOD["deep"])
        elif kind == "cobble":
            fill_ellipse(im, 16, 17, 13, 8, OUTLINE)
            fill_ellipse(im, 16, 16, 12, 7, STONE["base"])
            fill_ellipse(im, 15, 15, 9, 5, STONE["hi"])
        else:
            rect(im, 5, 12, 27, 24, OUTLINE)
            rect(im, 6, 13, 26, 23, RED_CLOTH["base"])
            box_outline(im, 8, 15, 24, 21, GOLD["hi"])
        paste_tile(sheet, im, 6 + ci, 7)

    # Row 6, cols 10..15: Windows
    win_r6 = ["shutter_dark", "shutter_lit", "flower_dark", "flower_lit", "shopfront_lit", "round"]
    for i, st in enumerate(win_r6):
        paste_tile(sheet, make_window(st), 10 + i, 6)

    # Row 7, cols 10..15: Wide shop windows, forge arch window, wall lantern, climbing ivy (top/bot)
    paste_tile(sheet, make_window("shop_L"), 10, 7)
    paste_tile(sheet, make_window("shop_R"), 11, 7)
    paste_tile(sheet, make_window("forge_arch"), 12, 7)

    # Wall lantern (col 13, row 7)
    lan = new_tile()
    rect(lan, 14, 5, 18, 11, OUTLINE); vline(lan, 15, 6, 10, IRON["hi"])
    rect(lan, 11, 10, 21, 13, OUTLINE); hline(lan, 12, 20, 11, IRON["hi"])
    rect(lan, 12, 13, 20, 23, OUTLINE)
    rect(lan, 13, 14, 19, 22, WINDOW_LIT["base"])
    rect(lan, 14, 15, 18, 20, WINDOW_LIT["hi"])
    rect(lan, 11, 23, 21, 26, OUTLINE); hline(lan, 12, 20, 24, IRON["base"])
    paste_tile(sheet, lan, 13, 7)

    # Climbing ivy upper (col 14, row 7) & lower (col 15, row 7)
    for ci, lower in enumerate([False, True]):
        ivy = new_tile()
        for y in range(0, T):
            for x in range(4, 28):
                cx = 16 + 5 * math.sin(y * 0.25 + (3 if lower else 0))
                if abs(x - cx) < (7 if not lower else 9) and h2(x, y, 88 + ci) > 0.42:
                    px(ivy, x, y, LEAF["hi"] if h2(x, y, 99) > 0.6 else LEAF["base"])
                    px(ivy, x, min(31, y + 1), LEAF["dark"])
        paste_tile(sheet, ivy, 14 + ci, 7)

    # Row 8: Awnings (0..8), NPC Shop Signs (9..12), Balcony Railings (13..15)
    for i, kind in enumerate(["L", "M", "R"]):
        paste_tile(sheet, make_awning(kind, RED_CLOTH), i, 8)
        paste_tile(sheet, make_awning(kind, TEAL_CLOTH), 3 + i, 8)
        paste_tile(sheet, make_awning(kind, PURPLE_CLOTH), 6 + i, 8)

    for i, sk in enumerate(["inn", "merchant", "forge", "blank"]):
        paste_tile(sheet, make_shop_sign(sk), 9 + i, 8)

    # Balcony railing L, M, R (cols 13..15, row 8)
    for i, kind in enumerate(["L", "M", "R"]):
        bal = new_tile()
        x0 = 2 if kind == "L" else 0
        x1 = 30 if kind == "R" else 32
        rect(bal, x0, 12, x1, 16, OUTLINE); hline(bal, x0, x1, 13, WOOD["hi"]); hline(bal, x0, x1, 14, WOOD["base"])
        rect(bal, x0, 26, x1, 30, OUTLINE); hline(bal, x0, x1, 27, WOOD["hi"]); hline(bal, x0, x1, 28, WOOD["base"])
        for bx in range(x0 + 3, x1 - 2, 6):
            rect(bal, bx, 15, bx + 4, 27, OUTLINE)
            rect(bal, bx + 1, 16, bx + 3, 26, WOOD["base"])
        paste_tile(sheet, bal, 13 + i, 8)

    # Row 9: Porch posts (0..2), Flowerboxes (3..5), Firewood stack (6..7), Stone Forge Chimney (8..10), Banners (11..13), Shutters & Weathervane (14..15)
    for i, part in enumerate(["top", "mid", "bot"]):
        po = new_tile()
        rect(po, 12, 0, 20, T, OUTLINE)
        rect(po, 13, 0, 19, T, WOOD["base"])
        vline(po, 14, 0, T, WOOD["hi"])
        if part == "top":
            rect(po, 8, 0, 24, 6, OUTLINE); rect(po, 9, 1, 23, 5, WOOD["hi"])
        elif part == "bot":
            rect(po, 10, 24, 22, 31, OUTLINE); rect(po, 11, 25, 21, 30, STONE["hi"])
        paste_tile(sheet, po, i, 9)

    for i, fcol in enumerate([(242, 86, 86, 255), (252, 222, 86, 255), (168, 132, 248, 255)]):
        fb = new_tile()
        rect(fb, 4, 16, 28, 27, OUTLINE); rect(fb, 5, 17, 27, 26, WOOD["base"]); hline(fb, 5, 27, 18, WOOD["hi"])
        for bx in range(6, 26, 3):
            rect(fb, bx, 13, bx + 3, 17, LEAF["base"])
            rect(fb, bx, 11, bx + 2, 14, fcol)
        paste_tile(sheet, fb, 3 + i, 9)

    # Firewood stack (64x32 at cols 6..7, row 9)
    fw = Image.new("RGBA", (64, 32), TRANSP)
    for row_l in range(3):
        ly = 25 - row_l * 5
        for lx in range(8 + row_l * 4, 57 - row_l * 4, 6):
            fill_ellipse(fw, lx, ly, 3, 3, WOOD["dark"])
            fill_ellipse(fw, lx, ly, 2, 2, WOOD["hi"])
            px(fw, lx, ly, WOOD["mid"])
    fw = add_outline(fw, OUTLINE)
    sheet.paste(fw, (6 * T, 9 * T), fw)

    # Ground-level Stone Forge Chimney (cols 8..10, row 9: base, mid, top)
    for i, part in enumerate(["bot", "mid", "top"]):
        ch = new_tile()
        rect(ch, 5, 0, 27, T, OUTLINE)
        for y in range(0, T):
            ri = y // 6
            for x in range(6, 26):
                if y % 6 == 0 or (x + ri * 4) % 8 == 0:
                    px(ch, x, y, STONE["deep"])
                else:
                    px(ch, x, y, STONE["base"] if (x // 8 + ri) % 2 == 0 else STONE["mid"])
        if part == "top":
            rect(ch, 3, 4, 29, 10, OUTLINE); rect(ch, 4, 5, 28, 9, STONE["hi"])
            rect(ch, 5, 0, 27, 4, TRANSP)
            fill_ellipse(ch, 16, 2, 5, 2, (230, 236, 244, 255))
        elif part == "bot":
            rect(ch, 3, 22, 29, 31, OUTLINE); rect(ch, 4, 23, 28, 30, STONE["dark"])
        paste_tile(sheet, ch, 8 + i, 9)

    # Hanging cloth banners (cols 11..13, row 9)
    for i, bpal in enumerate([TEAL_CLOTH, RED_CLOTH, PURPLE_CLOTH]):
        bn = new_tile()
        rect(bn, 7, 3, 25, 6, OUTLINE); hline(bn, 8, 24, 4, GOLD["hi"])
        for y in range(6, 29):
            notch = max(0, (y - 22) * 2) if y > 22 else 0
            for x in range(9, 23):
                if abs(x - 15.5) < notch: continue
                col = OUTLINE if x in (9, 22) or y == 28 else (bpal["hi"] if x < 14 else bpal["base"])
                px(bn, x, y, col)
        rect(bn, 14, 11, 18, 17, GOLD["hi"])  # Crest emblem
        paste_tile(sheet, bn, 11 + i, 9)

    # Decorative open shutter accent (col 14) & Roof weathervane (col 15)
    sh = new_tile()
    rect(sh, 10, 6, 22, 26, OUTLINE); rect(sh, 11, 7, 21, 25, TEAL_CLOTH["base"])
    for ly in range(9, 25, 3): hline(sh, 11, 21, ly, TEAL_CLOTH["dark"])
    paste_tile(sheet, sh, 14, 9)

    wv = new_tile()
    vline(wv, 16, 4, 30, OUTLINE); vline(wv, 15, 4, 30, IRON["hi"])
    hline(wv, 7, 25, 11, OUTLINE); hline(wv, 7, 25, 10, GOLD["hi"])
    rect(wv, 6, 9, 10, 13, GOLD["base"])  # Arrowhead
    rect(wv, 22, 8, 26, 14, GOLD["base"])  # Tail vane
    paste_tile(sheet, wv, 15, 9)

    sheet = enforce_hard_alpha(sheet)
    out_path = "/workspace/qualia_out/tilesets/fantasy_town/final/town_buildings.png"
    sheet.save(out_path)
    print("Saved", out_path, sheet.size)

    bg = Image.new("RGBA", sheet.size, (34, 38, 48, 255))
    bg.paste(sheet, (0, 0), sheet)
    bg.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("/tmp/test_buildings_2x.png")

if __name__ == "__main__":
    build_buildings_sheet()
