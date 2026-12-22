"""Generate final/indoor_structure.png (512x320, 16x10 tiles of 32x32)."""
import math
from PIL import Image
from indoor_palette import (
    T, OUTLINE, VOID_BG, TRANSP,
    OAK, WALNUT, FLAGSTONE, TILE_CREAM, TILE_TERRA, TILE_SAGE, TILE_TAN,
    PLASTER, TIMBER, WOOD, STONE, RED_CLOTH, TEAL_CLOTH, CREAM_CLOTH,
    GOLD, IRON, DAYLIGHT,
    h2, new_tile, px, rect, hline, vline, box_outline, fill_ellipse,
    add_outline, enforce_hard_alpha, paste_tile, paste_tile_opaque
)

# ==============================================================================
# 1. SEAMLESS INDOOR FLOORS (strictly periodic mod 32!)
# ==============================================================================

def make_plank_floor(pal, variant=0):
    """4 horizontal planks of 8px height -> seamless mod 32."""
    im = new_tile(bg=pal["base"])
    # Staggered vertical plank joints per row
    joints = [14, 28, 8, 22]
    for ri in range(4):
        y0 = ri * 8
        y1 = y0 + 8
        jx = joints[ri]
        for y in range(y0, y1):
            sy = y - y0
            for x in range(T):
                if sy == 7:
                    col = pal["seam"]
                elif x == jx:
                    col = pal["seam"]
                elif sy == 0:
                    col = pal["hi"]
                elif sy == 6:
                    col = pal["dark"]
                else:
                    # Gentle plank tone variation per board
                    board_id = (ri * 2 + (1 if x > jx else 0) + variant) % 3
                    col = pal["base"] if board_id != 2 else pal["mid"]
                    r = h2(x, y, 20 + variant * 7)
                    if r > 0.94:
                        col = pal["hi"]
                    elif r < 0.06:
                        col = pal["mid"]
                px(im, x, y, col)
        # Subtle nail dots near plank joint
        px(im, (jx - 2) % T, y0 + 2, pal["dark"])
        px(im, (jx - 2) % T, y0 + 5, pal["dark"])
        px(im, (jx + 2) % T, y0 + 2, pal["dark"])
        px(im, (jx + 2) % T, y0 + 5, pal["dark"])

    if variant == 1:
        # Subtle wood knot
        for kx, ky in [(6, 3), (20, 19)]:
            px(im, kx, ky, pal["dark"]); px(im, kx + 1, ky, pal["seam"]); px(im, kx, ky + 1, pal["mid"])
    elif variant == 2:
        # Subtle horizontal grain highlight streaks
        for gx, gy in [(3, 11), (16, 27)]:
            hline(im, gx, gx + 5, gy, pal["hi"])
    return im


def make_flagstone_floor(variant=0):
    """Seamless 32x32 dressed indoor stone flagstones (2 large courses of 16px height)."""
    im = new_tile(bg=FLAGSTONE["mortar"])
    # 2 rows x 16px height, staggered 16px blocks (periodic wrap at x=0/32!)
    rows_def = [
        [(0, 16), (16, 16)],
        [(0, 8), (8, 16), (24, 8)],
    ]
    tones = [FLAGSTONE["base"], FLAGSTONE["warm"], FLAGSTONE["mid"], FLAGSTONE["base"]]
    for ri, blocks in enumerate(rows_def):
        y0 = ri * 16
        y1 = y0 + 16
        for bi, (x0, bw) in enumerate(blocks):
            key_bi = 0 if (ri == 1 and bi == len(blocks) - 1) else bi
            tone = tones[(ri * 2 + key_bi + variant) % len(tones)]
            left_m = not (ri == 1 and bi == 0)
            right_m = not (ri == 1 and bi == len(blocks) - 1)
            ix0 = x0 + (1 if left_m else 0)
            ix1 = x0 + bw - (1 if right_m else 0)
            rect(im, ix0, y0 + 1, ix1, y1 - 1, tone)
            hline(im, ix0, ix1, y0 + 1, FLAGSTONE["hi"])
            if left_m:
                vline(im, ix0, y0 + 1, y1 - 1, FLAGSTONE["hi"])
            hline(im, ix0, ix1, y1 - 2, FLAGSTONE["dark"])
            if right_m:
                vline(im, ix1 - 1, y0 + 2, y1 - 1, FLAGSTONE["dark"])
            # Subtle stone fleck
            for y in range(y0 + 3, y1 - 3):
                for x in range(ix0 + 2, ix1 - 2):
                    r = h2(x, y, 50 + variant * 9)
                    if r > 0.96: px(im, x, y, FLAGSTONE["hi"])
                    elif r < 0.04: px(im, x, y, FLAGSTONE["dark"])
    if variant == 2:
        # Subtle hairline crack on one slab
        for k in range(5):
            px(im, 6 + k, 6 + k // 2, FLAGSTONE["mortar"])
    return im


def make_checker_floor(pal_a, pal_b):
    """Seamless 2x2 checkerboard (each tile 16x16px) with subtle bevel & grout."""
    im = new_tile(bg=STONE["deep"])
    for gy in range(2):
        for gx in range(2):
            pal = pal_a if (gx + gy) % 2 == 0 else pal_b
            x0, y0 = gx * 16, gy * 16
            rect(im, x0 + 1, y0 + 1, x0 + 15, y0 + 15, pal["base"])
            hline(im, x0 + 1, x0 + 15, y0 + 1, pal["hi"])
            vline(im, x0 + 1, y0 + 1, y0 + 15, pal["hi"])
            hline(im, x0 + 1, x0 + 15, y0 + 14, pal["dark"])
            vline(im, x0 + 14, y0 + 2, y0 + 15, pal["dark"])
    return im


# ==============================================================================
# 2. MODULAR 3x3 BORDERED RUGS (transparent outer margin so they lay over any floor)
# ==============================================================================

def make_rug_3x3(main_pal, trim_pal):
    """Returns dict of (dc, dr) -> 32x32 tile for a 3x3 bordered rug."""
    tiles = {}
    for dr in range(3):
        for dc in range(3):
            im = new_tile()
            # Outer bounds of rug inside this 32x32 cell
            x0 = 4 if dc == 0 else 0
            x1 = 28 if dc == 2 else 32
            y0 = 4 if dr == 0 else 0
            y1 = 28 if dr == 2 else 32

            # Fill rug body
            rect(im, x0, y0, x1, y1, main_pal["base"])
            # Subtle woven diamond pattern in interior
            for y in range(y0, y1):
                for x in range(x0, x1):
                    if ((x + y) % 8 == 0) or ((x - y) % 8 == 0):
                        px(im, x, y, main_pal["mid"])

            # Decorative gold/cream inner trim border (3px inset from outer edge)
            if dr == 0:
                hline(im, x0, x1, y0, OUTLINE)
                hline(im, x0 + (1 if dc == 0 else 0), x1 - (1 if dc == 2 else 0), y0 + 1, main_pal["hi"])
                hline(im, x0 + (3 if dc == 0 else 0), x1 - (3 if dc == 2 else 0), y0 + 3, trim_pal["hi"])
                hline(im, x0 + (3 if dc == 0 else 0), x1 - (3 if dc == 2 else 0), y0 + 4, trim_pal["base"])
            if dr == 2:
                hline(im, x0, x1, y1 - 1, OUTLINE)
                hline(im, x0 + (1 if dc == 0 else 0), x1 - (1 if dc == 2 else 0), y1 - 2, main_pal["dark"])
                hline(im, x0 + (3 if dc == 0 else 0), x1 - (3 if dc == 2 else 0), y1 - 5, trim_pal["hi"])
                hline(im, x0 + (3 if dc == 0 else 0), x1 - (3 if dc == 2 else 0), y1 - 4, trim_pal["base"])
            if dc == 0:
                vline(im, x0, y0, y1, OUTLINE)
                vline(im, x0 + 1, y0 + (1 if dr == 0 else 0), y1 - (1 if dr == 2 else 0), main_pal["hi"])
                vline(im, x0 + 3, y0 + (3 if dr == 0 else 0), y1 - (3 if dr == 2 else 0), trim_pal["hi"])
                vline(im, x0 + 4, y0 + (3 if dr == 0 else 0), y1 - (3 if dr == 2 else 0), trim_pal["base"])
                # Cream woven fringe tassels along left edge!
                for fy in range(y0 + 2, y1 - 2, 3):
                    hline(im, 1, 4, fy, CREAM_CLOTH["base"])
                    px(im, 2, fy, CREAM_CLOTH["hi"])
            if dc == 2:
                vline(im, x1 - 1, y0, y1, OUTLINE)
                vline(im, x1 - 2, y0 + (1 if dr == 0 else 0), y1 - (1 if dr == 2 else 0), main_pal["dark"])
                vline(im, x1 - 5, y0 + (3 if dr == 0 else 0), y1 - (3 if dr == 2 else 0), trim_pal["hi"])
                vline(im, x1 - 4, y0 + (3 if dr == 0 else 0), y1 - (3 if dr == 2 else 0), trim_pal["base"])
                # Fringe tassels along right edge!
                for fy in range(y0 + 2, y1 - 2, 3):
                    hline(im, 28, 31, fy, CREAM_CLOTH["base"])
                    px(im, 29, fy, CREAM_CLOTH["hi"])

            if dc == 1 and dr == 1:
                # Subtle central medallion motif
                box_outline(im, 11, 11, 21, 21, trim_pal["base"])
                rect(im, 14, 14, 18, 18, trim_pal["hi"])

            tiles[(dc, dr)] = im
    return tiles


# ==============================================================================
# 3. MODULAR WALL-TOP CAPS / VOID FRAMING (Flush 32x32!)
# ==============================================================================

def make_wall_cap_3x3(trim_pal):
    """
    Classic 3/4 RPG room wall-top cap framing around dark interior void (VOID_BG).
    Every edge aligns flush to 32x32 bounds!
    """
    tiles = {}
    cap_hi = trim_pal["hi"]
    cap_base = trim_pal["base"]
    cap_dark = trim_pal["dark"]

    for dr in range(3):
        for dc in range(3):
            im = new_tile(bg=VOID_BG)
            if dc == 1 and dr == 1:
                # Solid interior void fill
                tiles[(dc, dr)] = im
                continue

            # Horizontal cap bar along bottom of top-row tiles (y=22..32) -> sits right above upper wall!
            if dr == 0:
                x0 = 22 if dc == 0 else 0
                x1 = 10 if dc == 2 else 32
                rect(im, x0, 22, x1, 32, OUTLINE)
                hline(im, x0, x1, 23, cap_hi)
                rect(im, x0, 24, x1, 30, cap_base)
                hline(im, x0, x1, 30, cap_dark)
                hline(im, x0, x1, 31, OUTLINE)
            # Bottom room border cap along top of bottom-row tiles (y=0..10)
            if dr == 2:
                x0 = 22 if dc == 0 else 0
                x1 = 10 if dc == 2 else 32
                rect(im, x0, 0, x1, 10, OUTLINE)
                hline(im, x0, x1, 1, cap_hi)
                rect(im, x0, 2, x1, 8, cap_base)
                hline(im, x0, x1, 8, cap_dark)
                hline(im, x0, x1, 9, OUTLINE)
            # Left vertical side-wall cap (x=22..32)
            if dc == 0:
                y0 = 22 if dr == 0 else 0
                y1 = 10 if dr == 2 else 32
                rect(im, 22, y0, 32, y1, OUTLINE)
                vline(im, 23, y0, y1, cap_hi)
                rect(im, 24, y0, 30, y1, cap_base)
                vline(im, 30, y0, y1, cap_dark)
                vline(im, 31, y0, y1, OUTLINE)
            # Right vertical side-wall cap (x=0..10)
            if dc == 2:
                y0 = 22 if dr == 0 else 0
                y1 = 10 if dr == 2 else 32
                rect(im, 0, y0, 10, y1, OUTLINE)
                vline(im, 1, y0, y1, cap_hi)
                rect(im, 2, y0, 8, y1, cap_base)
                vline(im, 8, y0, y1, cap_dark)
                vline(im, 9, y0, y1, OUTLINE)

            # Clean corner miters
            if dc == 0 and dr == 0:
                rect(im, 24, 24, 32, 32, cap_base); hline(im, 24, 32, 31, OUTLINE); vline(im, 31, 24, 32, OUTLINE)
            elif dc == 2 and dr == 0:
                rect(im, 0, 24, 8, 32, cap_base); hline(im, 0, 8, 31, OUTLINE); vline(im, 0, 24, 32, OUTLINE)
            elif dc == 0 and dr == 2:
                rect(im, 24, 0, 32, 8, cap_base); hline(im, 24, 32, 0, OUTLINE); vline(im, 31, 0, 8, OUTLINE)
            elif dc == 2 and dr == 2:
                rect(im, 0, 0, 8, 8, cap_base); hline(im, 0, 8, 0, OUTLINE); vline(im, 0, 0, 8, OUTLINE)

            tiles[(dc, dr)] = im
    return tiles


# ==============================================================================
# 4. MODULAR INTERIOR WALLS (100% Opaque Full 32x32, Flush x=0..31 y=0..31, NO Floor Strips!)
# ==============================================================================

def draw_plaster_fill(im, top_shadow=False):
    rect(im, 0, 0, T, T, PLASTER["base"])
    for y in range(T):
        for x in range(T):
            r = h2(x, y, 109)
            if r > 0.93: px(im, x, y, PLASTER["hi"])
            elif r < 0.07: px(im, x, y, PLASTER["mid"])
    if top_shadow:
        rect(im, 0, 0, T, 2, PLASTER["shd"])
        rect(im, 0, 2, T, 4, PLASTER["dark"])

def draw_beam_h(im, y0, h=4):
    rect(im, 0, y0, T, y0 + h, OUTLINE)
    hline(im, 0, T, y0 + 1, TIMBER["hi"])
    if h >= 4:
        hline(im, 0, T, y0 + 2, TIMBER["base"])

def draw_post_v(im, x0, w=5):
    rect(im, x0, 0, x0 + w, T, OUTLINE)
    vline(im, x0 + 1, 0, T, TIMBER["hi"])
    rect(im, x0 + 2, 0, x0 + w - 1, T, TIMBER["base"])

def make_plaster_interior_walls():
    """5 cols x 2 rows (upper & lower), 100% opaque full 32x32, no floor strip."""
    tiles = {}
    for row_i in (0, 1):
        for ci in range(5):
            im = new_tile()
            draw_plaster_fill(im, top_shadow=(row_i == 0))
            if row_i == 0:
                draw_beam_h(im, 0, 4)
                draw_beam_h(im, 29, 3)  # Mid-wall rail flush to bottom of upper row
            else:
                # Lower wall: continues plaster cleanly all the way down to y=31 with wooden baseboard trim flush at bottom!
                if ci == 4:
                    # Wainscot wood trim variant
                    for x in range(T):
                        col = WOOD["deep"] if x % 6 == 0 else (WOOD["hi"] if x % 6 == 1 else WOOD["base"])
                        vline(im, x, 14, T, col)
                    draw_beam_h(im, 12, 3)
                else:
                    # Clean plaster to y=27 + wooden baseboard trim y=27..31 (flush to y=31, NO stone/brick floor!)
                    rect(im, 0, 27, T, T, TIMBER["base"])
                    hline(im, 0, T, 27, OUTLINE)
                    hline(im, 0, T, 28, TIMBER["hi"])
                    hline(im, 0, T, 31, TIMBER["deep"])
            if ci == 0:
                draw_post_v(im, 0, 5)
            elif ci == 2:
                draw_post_v(im, T - 5, 5)
            elif ci == 3:
                draw_post_v(im, 14, 4)
            elif ci == 4 and row_i == 0:
                for k in range(4, 29):
                    px(im, k, k, TIMBER["base"]); px(im, k - 1, k, TIMBER["dark"])
                    px(im, T - 1 - k, k, TIMBER["base"]); px(im, T - k, k, TIMBER["dark"])
            tiles[(ci, row_i)] = im
    return tiles


def make_inn_wainscot_walls():
    """Warm cream plaster upper wall + rich vertical oak wainscoting lower wall (flush to y=31!)."""
    tiles = {}
    for ci in range(5):
        # Upper row (0): warm sunlit plaster with wooden crown molding
        im0 = new_tile()
        draw_plaster_fill(im0, top_shadow=True)
        rect(im0, 0, 0, T, 5, WOOD["dark"])
        hline(im0, 0, T, 1, WOOD["hi"]); hline(im0, 0, T, 2, WOOD["base"]); hline(im0, 0, T, 4, OUTLINE)
        # Chair rail at bottom of upper row
        rect(im0, 0, 28, T, T, WOOD["dark"])
        hline(im0, 0, T, 28, OUTLINE); hline(im0, 0, T, 29, WOOD["hi"]); hline(im0, 0, T, 30, WOOD["base"])
        if ci == 0: draw_post_v(im0, 0, 5)
        elif ci == 2: draw_post_v(im0, T - 5, 5)
        elif ci == 3: draw_post_v(im0, 14, 4)
        elif ci == 4:
            # Decorative warm tapestry stripe/molding
            hline(im0, 0, T, 15, WOOD["mid"]); hline(im0, 0, T, 16, WOOD["hi"])
        tiles[(ci, 0)] = im0

        # Lower row (1): rich vertical wood-paneled wainscoting flush to y=31!
        im1 = new_tile()
        for x in range(T):
            sx = x % 8
            col = WOOD["deep"] if sx == 0 else (WOOD["hi"] if sx == 1 else (WOOD["base"] if sx < 6 else WOOD["mid"]))
            vline(im1, x, 0, T, col)
        # Recessed panel trim lines
        hline(im1, 0, T, 0, OUTLINE)
        hline(im1, 0, T, 4, WOOD["dark"]); hline(im1, 0, T, 5, WOOD["hi"])
        hline(im1, 0, T, 26, WOOD["dark"]); hline(im1, 0, T, 27, WOOD["hi"])
        rect(im1, 0, 28, T, T, WOOD["dark"])
        hline(im1, 0, T, 28, WOOD["hi"]); hline(im1, 0, T, 31, WOOD["deep"])
        if ci == 0: draw_post_v(im1, 0, 5)
        elif ci == 2: draw_post_v(im1, T - 5, 5)
        elif ci == 3: draw_post_v(im1, 14, 4)
        elif ci == 4:
            # Darker tavern wainscot trim
            hline(im1, 0, T, 14, OUTLINE); hline(im1, 0, T, 15, WOOD["hi"])
        tiles[(ci, 1)] = im1
    return tiles


def make_stone_interior_walls():
    """Dressed warm-grey stone masonry interior walls (flush to y=31, NO floor strip!)."""
    tiles = {}
    for row_i in (0, 1):
        for ci in range(5):
            im = new_tile()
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
                    if row_i == 0 and y < 4:
                        col = STONE["dark"] if y >= 2 else STONE["deep"]
                    if row_i == 1 and ci == 4:
                        # Darker soot/hearth stone variant for forge walls
                        col = STONE["dark"] if col == STONE["mid"] else (STONE["mid"] if col == STONE["base"] else col)
                    px(im, x, y, col)
            if row_i == 0:
                hline(im, 0, T, 4, OUTLINE); hline(im, 0, T, 5, STONE["hi"]); hline(im, 0, T, 6, STONE["dark"])
            if ci == 0:
                for qy in range(0, T, 8):
                    qw = 7 if (qy // 8) % 2 == 0 else 5
                    rect(im, 0, qy, qw, qy + 8, OUTLINE); rect(im, 1, qy + 1, qw - 1, qy + 7, STONE["hi"])
            elif ci == 2:
                for qy in range(0, T, 8):
                    qw = 7 if (qy // 8) % 2 == 0 else 5
                    rect(im, T - qw, qy, T, qy + 8, OUTLINE); rect(im, T - qw + 1, qy + 1, T - 1, qy + 7, STONE["mid"])
            elif ci == 3:
                rect(im, 12, 0, 20, T, OUTLINE); rect(im, 13, 0, 19, T, STONE["hi"]); vline(im, 18, 0, T, STONE["mid"])
            elif ci == 4 and row_i == 0:
                for x in range(T):
                    dy = int(10 - 10 * math.sin(math.pi * x / 31.0))
                    rect(im, x, 0, x + 1, dy + 4, STONE["hi"]); px(im, x, dy + 4, OUTLINE)
            tiles[(ci, row_i)] = im
    return tiles


# ==============================================================================
# 5. DOORS, WINDOWS, EXIT MARKERS & STAIRCASES (Rows 6-9)
# ==============================================================================

def make_interior_door(kind="wood_closed"):
    """32x64 interior door overlay."""
    im = Image.new("RGBA", (T, T * 2), TRANSP)
    if "wood" in kind:
        rect(im, 3, 12, 29, 64, OUTLINE)
        rect(im, 4, 13, 28, 64, TIMBER["base"])
        hline(im, 4, 28, 13, TIMBER["hi"]); vline(im, 4, 13, 64, TIMBER["hi"])
        rect(im, 6, 15, 26, 64, OUTLINE)
        if kind == "wood_open":
            rect(im, 7, 16, 25, 64, VOID_BG)
            rect(im, 7, 56, 25, 64, (58, 44, 52, 255))
        else:
            for x in range(7, 25):
                vline(im, x, 16, 64, WOOD["deep"] if (x - 7) % 6 == 0 else (WOOD["hi"] if (x - 7) % 6 == 1 else WOOD["base"]))
            box_outline(im, 9, 20, 23, 36, WOOD["dark"])
            box_outline(im, 9, 41, 23, 58, WOOD["dark"])
            rect(im, 20, 38, 24, 42, OUTLINE); rect(im, 21, 39, 23, 41, GOLD["hi"])
    else:
        # Stone archway
        for y in range(10, 64):
            for x in range(2, 30):
                if y < 24:
                    d = math.hypot(x - 15.5, y - 24.0)
                    if d > 14.0: continue
                    if d > 12.6: px(im, x, y, OUTLINE)
                    elif d > 9.0: px(im, x, y, STONE["hi"] if (x + y) % 5 != 0 else STONE["dark"])
                    elif d > 8.0: px(im, x, y, OUTLINE)
                    else: px(im, x, y, VOID_BG if kind == "stone_open" else WOOD["dark"])
                else:
                    if x in (2, 29): px(im, x, y, OUTLINE)
                    elif x < 7 or x > 24: px(im, x, y, STONE["hi"] if y % 6 != 0 else STONE["deep"])
                    elif x in (7, 24): px(im, x, y, OUTLINE)
                    else:
                        if kind == "stone_open":
                            px(im, x, y, VOID_BG if y < 56 else (62, 60, 76, 255))
                        else:
                            px(im, x, y, WOOD["mid"] if x % 4 != 0 else WOOD["deep"])
        if kind == "stone_closed":
            rect(im, 8, 28, 24, 31, IRON["dark"]); hline(im, 8, 24, 29, IRON["hi"])
            rect(im, 8, 48, 24, 51, IRON["dark"]); hline(im, 8, 24, 49, IRON["hi"])
    return im


def make_interior_window(kind="curtain_red"):
    im = new_tile()
    if kind == "stone_arch":
        for y in range(3, 28):
            for x in range(5, 27):
                if y < 13:
                    d = math.hypot(x - 15.5, y - 13.0)
                    if d > 10.5: continue
                    if d > 9.2: px(im, x, y, OUTLINE)
                    elif d > 6.8: px(im, x, y, STONE["hi"])
                    elif d > 5.8: px(im, x, y, OUTLINE)
                    else: px(im, x, y, DAYLIGHT["hi"] if x < 16 else DAYLIGHT["base"])
                else:
                    if x in (5, 26): px(im, x, y, OUTLINE)
                    elif x < 8 or x > 23: px(im, x, y, STONE["hi"] if y % 5 != 0 else STONE["mid"])
                    elif x in (8, 23): px(im, x, y, OUTLINE)
                    else: px(im, x, y, DAYLIGHT["base"] if y < 22 else DAYLIGHT["mid"])
        vline(im, 16, 7, 26, IRON["dark"]); hline(im, 9, 23, 17, IRON["dark"])
        rect(im, 4, 26, 28, 30, OUTLINE); rect(im, 5, 27, 27, 29, STONE["hi"])
        return im

    if kind in ("wide_L", "wide_R"):
        x0 = 2 if kind == "wide_L" else 0
        x1 = 30 if kind == "wide_R" else 32
        rect(im, x0, 4, x1, 28, OUTLINE)
        rect(im, x0 + (1 if kind == "wide_L" else 0), 5, x1 - (1 if kind == "wide_R" else 0), 27, TIMBER["base"])
        ix0 = 5 if kind == "wide_L" else 0
        ix1 = 27 if kind == "wide_R" else 32
        rect(im, ix0, 7, ix1, 25, DAYLIGHT["base"])
        rect(im, ix0, 7, ix1, 14, DAYLIGHT["hi"])
        for mx in range(8, 28, 8): vline(im, mx, 7, 25, TIMBER["dark"])
        hline(im, ix0, ix1, 16, TIMBER["dark"])
        rect(im, x0, 25, x1, 29, OUTLINE); hline(im, x0 + 1, x1 - 1, 26, WOOD["hi"])
        return im

    # Standard framed daylight window
    rect(im, 4, 4, 28, 27, OUTLINE)
    rect(im, 5, 5, 27, 26, TIMBER["base"])
    rect(im, 6, 6, 26, 25, OUTLINE)
    rect(im, 7, 7, 25, 24, DAYLIGHT["base"])
    rect(im, 7, 7, 16, 15, DAYLIGHT["hi"])
    vline(im, 16, 7, 24, TIMBER["dark"]); hline(im, 7, 25, 15, TIMBER["dark"])
    # Optional curtains
    if "curtain" in kind:
        cpal = RED_CLOTH if "red" in kind else TEAL_CLOTH
        # Curtain rod
        rect(im, 2, 2, 30, 5, OUTLINE); hline(im, 3, 29, 3, GOLD["hi"])
        for side in (0, 1):
            for y in range(5, 26):
                w = 5 if y < 14 else (3 if y < 19 else 5)
                cx0 = 4 if side == 0 else (28 - w)
                rect(im, cx0, y, cx0 + w, y + 1, cpal["base"])
                px(im, cx0, y, OUTLINE); px(im, cx0 + w - 1, y, OUTLINE)
                if w >= 4: px(im, cx0 + 1, y, cpal["hi"])
    rect(im, 3, 25, 29, 29, OUTLINE); hline(im, 4, 28, 26, WOOD["hi"]); hline(im, 4, 28, 27, WOOD["base"])
    return im


def make_stairs_block(pal, direction="up", w_tiles=2):
    """64x64 (2x2) or 32x64 (1x2) interior staircase UP or DOWN."""
    W = w_tiles * T
    H = 2 * T
    im = Image.new("RGBA", (W, H), TRANSP)
    # Side banisters (4px wide each)
    rx0, rx1 = 4, W - 4

    if direction == "up":
        # Ascending steps (bottom to top, 8 steps of 8px)
        for s in range(8):
            y0 = s * 8
            # Top of staircase slightly brighter (leading to upper floor!)
            rect(im, rx0, y0, rx1, y0 + 8, pal["base"])
            hline(im, rx0, rx1, y0, OUTLINE)
            hline(im, rx0, rx1, y0 + 1, pal["hi"])
            hline(im, rx0, rx1, y0 + 6, pal["mid"])
            hline(im, rx0, rx1, y0 + 7, pal["dark"])
        # Side wooden/stone banisters
        rect(im, 0, 0, 5, H, OUTLINE); rect(im, 1, 1, 4, H - 1, pal["hi"]); vline(im, 3, 1, H - 1, pal["mid"])
        rect(im, W - 5, 0, W, H, OUTLINE); rect(im, W - 4, 1, W - 1, H - 1, pal["hi"]); vline(im, W - 2, 1, H - 1, pal["mid"])
        # Newel post caps at bottom
        rect(im, 0, H - 8, 6, H, OUTLINE); rect(im, 1, H - 7, 5, H - 1, pal["hi"])
        rect(im, W - 6, H - 8, W, H, OUTLINE); rect(im, W - 5, H - 7, W - 1, H - 1, pal["hi"])
    else:
        # Descending stairwell: dark pit opening at top/back, steps descending into shadow!
        rect(im, 0, 0, W, H, OUTLINE)
        rect(im, 4, 4, W - 4, H - 2, VOID_BG)
        # 6 descending steps getting darker toward the top/bottom
        for s in range(6):
            y0 = 12 + s * 8
            shade = pal["dark"] if s < 2 else (pal["mid"] if s < 4 else pal["base"])
            hi_c = pal["mid"] if s < 2 else pal["hi"]
            rect(im, rx0, y0, rx1, min(H - 2, y0 + 8), shade)
            hline(im, rx0, rx1, y0, OUTLINE)
            hline(im, rx0, rx1, y0 + 1, hi_c)
        # Surrounding railing frame on top, left, right
        rect(im, 0, 0, W, 5, OUTLINE); hline(im, 1, W - 1, 1, pal["hi"]); hline(im, 1, W - 1, 2, pal["base"])
        rect(im, 0, 0, 5, H, OUTLINE); rect(im, 1, 1, 4, H - 1, pal["hi"])
        rect(im, W - 5, 0, W, H, OUTLINE); rect(im, W - 4, 1, W - 1, H - 1, pal["hi"])
    return im


def make_side_stairs(pal):
    """64x64 sideways ascending stairs (left to right)."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    # 8 vertical steps across 64px width
    for s in range(8):
        x0 = s * 8
        y_top = max(4, 24 - s * 2)
        rect(im, x0, y_top, x0 + 8, 60, pal["base"])
        vline(im, x0, y_top, 60, OUTLINE)
        vline(im, x0 + 1, y_top, 60, pal["hi"])
        vline(im, x0 + 7, y_top, 60, pal["dark"])
        hline(im, x0, x0 + 8, y_top, OUTLINE)
        hline(im, x0 + 1, x0 + 7, y_top + 1, pal["hi"])
    # Bottom stringer beam
    rect(im, 0, 56, 64, 63, OUTLINE)
    hline(im, 1, 63, 57, pal["hi"]); rect(im, 1, 58, 63, 62, pal["mid"])
    return im


def build_structure_sheet():
    cols, rows = 16, 10
    sheet = Image.new("RGBA", (cols * T, rows * T), TRANSP)

    # Row 0: Seamless indoor floors
    for i in range(3): paste_tile_opaque(sheet, make_plank_floor(OAK, i), i, 0)
    for i in range(3): paste_tile_opaque(sheet, make_plank_floor(WALNUT, i), 3 + i, 0)
    for i in range(3): paste_tile_opaque(sheet, make_flagstone_floor(i), 6 + i, 0)
    paste_tile_opaque(sheet, make_checker_floor(TILE_CREAM, TILE_TERRA), 9, 0)
    paste_tile_opaque(sheet, make_checker_floor(TILE_CREAM, TILE_SAGE), 10, 0)
    paste_tile_opaque(sheet, make_checker_floor(TILE_CREAM, TILE_TAN), 11, 0)

    # Cols 12..15 Row 0: Floor dividers & exit doormats
    dh = new_tile()
    rect(dh, 0, 12, T, 20, OUTLINE); hline(dh, 0, T, 13, WOOD["hi"]); rect(dh, 0, 14, T, 19, WOOD["base"])
    paste_tile(sheet, dh, 12, 0)

    dv = new_tile()
    rect(dv, 12, 0, 20, T, OUTLINE); vline(dv, 13, 0, T, WOOD["hi"]); rect(dv, 14, 0, 19, T, WOOD["base"])
    paste_tile(sheet, dv, 13, 0)

    dm = new_tile()
    rect(dm, 3, 8, 29, 26, OUTLINE); rect(dm, 4, 9, 28, 25, OAK["mid"])
    box_outline(dm, 6, 11, 26, 23, OAK["hi"])
    for y in range(13, 22, 2): hline(dm, 8, 24, y, OAK["dark"])
    paste_tile(sheet, dm, 14, 0)

    em = new_tile()
    rect(em, 2, 6, 30, 28, OUTLINE); rect(em, 3, 7, 29, 27, RED_CLOTH["base"])
    box_outline(em, 5, 9, 27, 25, GOLD["hi"])
    # Subtle downward exit chevron
    for k in range(5):
        hline(em, 11 + k, 21 - k, 15 + k, GOLD["hi"])
    paste_tile(sheet, em, 15, 0)

    # Rows 1-3: Modular 3x3 Rugs (Crimson/Gold & Teal/Cream)
    for (dc, dr), t in make_rug_3x3(RED_CLOTH, GOLD).items():
        paste_tile(sheet, t, dc, 1 + dr)
    for (dc, dr), t in make_rug_3x3(TEAL_CLOTH, CREAM_CLOTH).items():
        paste_tile(sheet, t, 3 + dc, 1 + dr)

    # Wide doormat (64x32 at cols 6..7, row 1)
    wdm = Image.new("RGBA", (64, 32), TRANSP)
    rect(wdm, 4, 8, 60, 26, OUTLINE); rect(wdm, 5, 9, 59, 25, OAK["mid"])
    box_outline(wdm, 7, 11, 57, 23, OAK["hi"])
    for y in range(13, 22, 2): hline(wdm, 9, 55, y, OAK["dark"])
    sheet.paste(wdm, (6 * T, 1 * T), wdm)

    # Runner rug horizontal ends (cols 6..7, row 2) & vertical ends (cols 6..7, row 3)
    for ci, side in enumerate(["L", "R"]):
        rn = new_tile()
        x0 = 4 if side == "L" else 0
        x1 = 28 if side == "R" else 32
        rect(rn, x0, 6, x1, 26, OUTLINE); rect(rn, x0 + (1 if side == "L" else 0), 7, x1 - (1 if side == "R" else 0), 25, RED_CLOTH["base"])
        hline(rn, x0 + (2 if side == "L" else 0), x1 - (2 if side == "R" else 0), 9, GOLD["hi"])
        hline(rn, x0 + (2 if side == "L" else 0), x1 - (2 if side == "R" else 0), 22, GOLD["hi"])
        paste_tile(sheet, rn, 6 + ci, 2)
    for ci, side in enumerate(["T", "B"]):
        rn = new_tile()
        y0 = 4 if side == "T" else 0
        y1 = 28 if side == "B" else 32
        rect(rn, 6, y0, 26, y1, OUTLINE); rect(rn, 7, y0 + (1 if side == "T" else 0), 25, y1 - (1 if side == "B" else 0), TEAL_CLOTH["base"])
        vline(rn, 9, y0 + (2 if side == "T" else 0), y1 - (2 if side == "B" else 0), CREAM_CLOTH["hi"])
        vline(rn, 22, y0 + (2 if side == "T" else 0), y1 - (2 if side == "B" else 0), CREAM_CLOTH["hi"])
        paste_tile(sheet, rn, 6 + ci, 3)

    # Rows 1-3, cols 8..15: Wall-Top Caps / Void Framing (Timber & Stone)
    for (dc, dr), t in make_wall_cap_3x3(TIMBER).items():
        paste_tile_opaque(sheet, t, 8 + dc, 1 + dr)
    for (dc, dr), t in make_wall_cap_3x3(STONE).items():
        paste_tile_opaque(sheet, t, 11 + dc, 1 + dr)

    # Inner wall-cap corners (cols 14..15, rows 1..2) + Bottom exit endcaps (cols 14..15, row 3)
    for dr, yc in enumerate([0, 22]):
        for dc, xc in enumerate([0, 22]):
            ic = new_tile(bg=VOID_BG)
            rect(ic, xc, yc, xc + 10, yc + 10, OUTLINE)
            rect(ic, xc + 1, yc + 1, xc + 9, yc + 9, TIMBER["base"])
            hline(ic, xc + 1, xc + 9, yc + 1, TIMBER["hi"])
            paste_tile_opaque(sheet, ic, 14 + dc, 1 + dr)
    for ci, side in enumerate(["L", "R"]):
        ec = new_tile(bg=VOID_BG)
        x0, x1 = (0, 10) if side == "L" else (22, 32)
        rect(ec, x0, 0, x1, 10, OUTLINE); rect(ec, x0 + 1, 1, x1 - 1, 9, TIMBER["base"]); hline(ec, x0 + 1, x1 - 1, 1, TIMBER["hi"])
        paste_tile_opaque(sheet, ec, 14 + ci, 3)

    # Rows 4-5: 3 Complete Modular Interior Wall Kits (100% Opaque Full 32x32, NO Floor Strips!)
    for (ci, ri), t in make_plaster_interior_walls().items():
        paste_tile_opaque(sheet, t, ci, 4 + ri)
    for (ci, ri), t in make_inn_wainscot_walls().items():
        paste_tile_opaque(sheet, t, 5 + ci, 4 + ri)
    for (ci, ri), t in make_stone_interior_walls().items():
        paste_tile_opaque(sheet, t, 10 + ci, 4 + ri)

    # Col 15, rows 4..5: Interior support column (32x64)
    col_im = Image.new("RGBA", (32, 64), TRANSP)
    rect(col_im, 8, 0, 24, 64, OUTLINE); rect(col_im, 9, 0, 23, 64, WOOD["base"]); vline(col_im, 10, 0, 64, WOOD["hi"]); vline(col_im, 21, 0, 64, WOOD["dark"])
    rect(col_im, 6, 0, 26, 8, OUTLINE); rect(col_im, 7, 1, 25, 7, WOOD["hi"])
    rect(col_im, 6, 56, 26, 64, OUTLINE); rect(col_im, 7, 57, 25, 63, STONE["hi"])
    sheet.paste(col_im, (15 * T, 4 * T), col_im)

    # Rows 6-7: Interior Doors (cols 0..5) & Windows / Exit Thresholds (cols 6..15)
    for i, dk in enumerate(["wood_closed", "wood_open", "stone_open", "stone_closed"]):
        d = make_interior_door(dk)
        sheet.paste(d, (i * T, 6 * T), d)

    # Grand Double Inn Interior Door (64x64 at cols 4..5, rows 6..7)
    dd = Image.new("RGBA", (64, 64), TRANSP)
    rect(dd, 4, 8, 60, 64, OUTLINE); rect(dd, 5, 9, 59, 64, TIMBER["base"]); hline(dd, 5, 59, 9, TIMBER["hi"])
    rect(dd, 9, 13, 55, 64, OUTLINE)
    for x in range(10, 54):
        if x in (31, 32): vline(dd, x, 14, 64, OUTLINE)
        else: vline(dd, x, 14, 64, WOOD["deep"] if (x - 10) % 5 == 0 else (WOOD["hi"] if (x - 10) % 5 == 1 else WOOD["base"]))
    for px0, px1 in [(13, 28), (36, 51)]:
        box_outline(dd, px0, 18, px1, 36, WOOD["dark"]); box_outline(dd, px0, 41, px1, 59, WOOD["dark"])
    rect(dd, 27, 37, 30, 42, GOLD["hi"]); rect(dd, 34, 37, 37, 42, GOLD["hi"])
    sheet.paste(dd, (4 * T, 6 * T), dd)

    # Row 6, cols 6..11: Interior Daylight Windows
    for i, wk in enumerate(["curtain_red", "curtain_teal", "tavern", "wide_L", "wide_R", "stone_arch"]):
        paste_tile(sheet, make_interior_window(wk), 6 + i, 6)

    # Row 7, cols 6..11: Bottom-wall exit doorway markers & trapdoors
    for i, base_c in enumerate([OAK["hi"], WALNUT["hi"], FLAGSTONE["hi"], RED_CLOTH["base"], TEAL_CLOTH["base"]]):
        ex = new_tile()
        rect(ex, 4, 10, 28, 30, OUTLINE); rect(ex, 5, 11, 27, 29, base_c)
        box_outline(ex, 7, 13, 25, 27, GOLD["hi"] if i >= 3 else OUTLINE)
        for k in range(4): hline(ex, 12 + k, 20 - k, 18 + k, GOLD["hi"] if i >= 3 else WOOD["deep"])
        paste_tile(sheet, ex, 6 + i, 7)

    # Closed trapdoor (11,7), Open trapdoor with ladder (12,6), Wall ladder (12,7)
    td = new_tile()
    rect(td, 4, 4, 28, 28, OUTLINE); rect(td, 5, 5, 27, 27, WOOD["base"])
    for y in range(9, 27, 5): hline(td, 5, 27, y, WOOD["deep"])
    rect(td, 14, 14, 18, 18, IRON["hi"])
    paste_tile(sheet, td, 11, 7)

    tdo = new_tile()
    rect(tdo, 4, 4, 28, 28, OUTLINE); rect(tdo, 6, 6, 26, 26, VOID_BG)
    vline(tdo, 10, 6, 26, WOOD["hi"]); vline(tdo, 21, 6, 26, WOOD["hi"])
    for y in range(9, 25, 5): hline(tdo, 10, 22, y, WOOD["base"])
    paste_tile(sheet, tdo, 12, 6)

    lad = new_tile()
    rect(lad, 8, 0, 12, T, OUTLINE); vline(lad, 9, 0, T, WOOD["hi"]); vline(lad, 10, 0, T, WOOD["base"])
    rect(lad, 20, 0, 24, T, OUTLINE); vline(lad, 21, 0, T, WOOD["hi"]); vline(lad, 22, 0, T, WOOD["base"])
    for y in range(3, T, 7):
        rect(lad, 11, y, 21, y + 3, OUTLINE); hline(lad, 11, 21, y + 1, WOOD["hi"])
    paste_tile(sheet, lad, 12, 7)

    # Overhead room-divider beam (cols 13..15, row 6) & Decorative trim (cols 13..15, row 7)
    for i, kind in enumerate(["L", "M", "R"]):
        bm = new_tile()
        rect(bm, 0, 0, T, 10, OUTLINE); hline(bm, 0, T, 1, TIMBER["hi"]); rect(bm, 0, 2, T, 9, TIMBER["base"])
        if kind == "L": rect(bm, 0, 10, 8, 24, OUTLINE); rect(bm, 1, 10, 7, 23, TIMBER["base"])
        if kind == "R": rect(bm, 24, 10, T, 24, OUTLINE); rect(bm, 25, 10, 31, 23, TIMBER["base"])
        paste_tile(sheet, bm, 13 + i, 6)

    # Floor baseboard shadow trim overlays (dithered hard-alpha! Top, Left, Corner)
    for i, kind in enumerate(["T", "L", "TL"]):
        sh = new_tile()
        for y in range(T):
            for x in range(T):
                if (x + y) % 2 == 0:
                    if (kind in ("T", "TL") and y < 5) or (kind in ("L", "TL") and x < 5):
                        px(sh, x, y, (34, 28, 44, 255))
        paste_tile(sheet, sh, 13 + i, 7)

    # Rows 8-9: Modular Staircases (Wood & Stone, UP & DOWN, 2-wide & 1-wide & Sideways)
    for (c, pal, d, wt) in [
        (0, OAK, "up", 2), (2, OAK, "down", 2),
        (4, STONE, "up", 2), (6, STONE, "down", 2),
        (8, OAK, "up", 1), (9, OAK, "down", 1),
        (10, STONE, "up", 1), (11, STONE, "down", 1),
    ]:
        st = make_stairs_block(pal, d, wt)
        sheet.paste(st, (c * T, 8 * T), st)

    sw = make_side_stairs(OAK); sheet.paste(sw, (12 * T, 8 * T), sw)
    ss = make_side_stairs(STONE); sheet.paste(ss, (14 * T, 8 * T), ss)

    sheet = enforce_hard_alpha(sheet)
    out_path = "/workspace/qualia_out/tilesets/fantasy_indoors/final/indoor_structure.png"
    sheet.save(out_path)
    print("Saved", out_path, sheet.size)

    bg = Image.new("RGBA", sheet.size, (34, 38, 48, 255))
    bg.paste(sheet, (0, 0), sheet)
    bg.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("/tmp/test_indoor_structure_2x.png")

if __name__ == "__main__":
    build_structure_sheet()
