"""Generate final/indoor_home_inn.png (512x192, 16x6 tiles of 32x32)."""
import math
from PIL import Image
from indoor_palette import (
    T, OUTLINE, VOID_BG, TRANSP,
    OAK, WALNUT, WOOD, TIMBER, STONE, PLASTER,
    RED_CLOTH, TEAL_CLOTH, BLUE_CLOTH, PURPLE_CLOTH, CREAM_CLOTH,
    GOLD, IRON, FIRE, LEAF, CRYSTAL_T, CRYSTAL_V,
    h2, new_tile, px, rect, hline, vline, box_outline, fill_ellipse,
    add_outline, enforce_hard_alpha, paste_tile, dither_shadow_rect, dither_shadow_ellipse
)

# ==============================================================================
# 1. BEDS, HEARTH, KITCHEN, BOOKSHELVES, WARDROBE & CLOCK (Rows 0-1)
# ==============================================================================

def make_single_bed(quilt_pal):
    """32x64 cozy single bed with timber headboard, pillow & folded quilt."""
    im = Image.new("RGBA", (32, 64), TRANSP)
    dither_shadow_rect(im, 4, 58, 28, 63)
    b = Image.new("RGBA", (32, 64), TRANSP)
    # Headboard posts & panel (y=4..16)
    rect(b, 3, 4, 29, 17, WOOD["base"]); hline(b, 3, 29, 5, WOOD["hi"]); box_outline(b, 6, 7, 26, 15, WOOD["dark"])
    rect(b, 3, 2, 7, 17, WOOD["hi"]); rect(b, 25, 2, 29, 17, WOOD["hi"])
    # Bed frame sides & mattress (y=16..59)
    rect(b, 4, 16, 28, 59, WOOD["mid"])
    rect(b, 6, 16, 26, 56, CREAM_CLOTH["base"])
    # Pillow (y=17..26)
    rect(b, 7, 17, 25, 26, CREAM_CLOTH["hi"])
    hline(b, 8, 24, 25, CREAM_CLOTH["dark"])
    # Folded white top sheet lip (y=26..30)
    rect(b, 6, 26, 26, 30, CREAM_CLOTH["hi"]); hline(b, 6, 26, 29, CREAM_CLOTH["dark"])
    # Quilted blanket (y=30..56)
    rect(b, 6, 30, 26, 56, quilt_pal["base"])
    rect(b, 6, 30, 14, 54, quilt_pal["hi"])
    for y in range(34, 55, 6): hline(b, 6, 26, y, quilt_pal["mid"])
    hline(b, 6, 26, 55, quilt_pal["dark"])
    # Footboard (y=55..60)
    rect(b, 3, 55, 29, 60, WOOD["base"]); hline(b, 3, 29, 55, WOOD["hi"]); hline(b, 3, 29, 59, WOOD["dark"])
    b = add_outline(b, OUTLINE)
    im.paste(b, (0, 0), b)
    return im

def make_double_bed():
    """64x64 grand double bed with twin pillows & crimson/gold quilt."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    dither_shadow_rect(im, 5, 58, 59, 63)
    b = Image.new("RGBA", (64, 64), TRANSP)
    # Carved wooden headboard
    rect(b, 4, 4, 60, 18, WOOD["base"]); hline(b, 4, 60, 5, WOOD["hi"])
    box_outline(b, 8, 8, 56, 15, WOOD["dark"])
    rect(b, 4, 2, 9, 18, WOOD["hi"]); rect(b, 55, 2, 60, 18, WOOD["hi"])
    # Mattress & frame
    rect(b, 5, 17, 59, 59, WOOD["mid"])
    rect(b, 7, 17, 57, 56, CREAM_CLOTH["base"])
    # Twin pillows
    for px0 in (9, 34):
        rect(b, px0, 18, px0 + 21, 27, CREAM_CLOTH["hi"])
        hline(b, px0 + 1, px0 + 20, 26, CREAM_CLOTH["dark"])
    # Sheet fold + crimson quilt with gold trim stripe
    rect(b, 7, 27, 57, 31, CREAM_CLOTH["hi"]); hline(b, 7, 57, 30, CREAM_CLOTH["dark"])
    rect(b, 7, 31, 57, 56, RED_CLOTH["base"])
    rect(b, 7, 31, 26, 54, RED_CLOTH["hi"])
    hline(b, 7, 57, 33, GOLD["hi"]); hline(b, 7, 57, 52, GOLD["hi"])
    for y in range(38, 52, 6): hline(b, 7, 57, y, RED_CLOTH["mid"])
    # Footboard
    rect(b, 4, 55, 60, 60, WOOD["base"]); hline(b, 4, 60, 55, WOOD["hi"]); hline(b, 4, 60, 59, WOOD["dark"])
    b = add_outline(b, OUTLINE)
    im.paste(b, (0, 0), b)
    return im

def make_fireplace():
    """64x64 stone fireplace with glowing fire, logs, and wooden mantle."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    f = Image.new("RGBA", (64, 64), TRANSP)
    # Chimney breast (upper half x=10..54, y=0..28)
    for y in range(0, 28):
        ri = y // 7
        for x in range(10, 54):
            bx = (x + ri * 6) % 12
            col = STONE["deep"] if (y % 7 == 0 or bx == 0) else (STONE["hi"] if y % 7 == 1 else (STONE["base"] if (x // 12 + ri) % 2 == 0 else STONE["mid"]))
            px(f, x, y, col)
    # Wooden mantle shelf (x=4..60, y=24..31)
    rect(f, 4, 24, 60, 31, WOOD["base"]); hline(f, 4, 60, 24, WOOD["hi"]); hline(f, 4, 60, 30, WOOD["dark"])
    # Little candle & vase on mantle!
    rect(f, 10, 18, 14, 24, CREAM_CLOTH["hi"]); px(f, 12, 16, FIRE["yellow"]); px(f, 12, 17, FIRE["orange"])
    rect(f, 50, 17, 55, 24, TEAL_CLOTH["base"]); hline(f, 50, 55, 18, TEAL_CLOTH["hi"])
    # Lower stone surround (x=6..58, y=31..62)
    for y in range(31, 62):
        ri = (y - 31) // 7
        for x in range(6, 58):
            bx = (x + ri * 6) % 12
            col = STONE["deep"] if ((y - 31) % 7 == 0 or bx == 0) else (STONE["base"] if (x // 12 + ri) % 2 == 0 else STONE["mid"])
            px(f, x, y, col)
    # Hearth opening (x=17..47, y=37..59)
    rect(f, 16, 36, 48, 60, OUTLINE)
    rect(f, 17, 37, 47, 59, VOID_BG)
    # Firewood logs
    rect(f, 21, 52, 43, 57, WOOD["dark"]); hline(f, 22, 42, 53, WOOD["base"])
    # Glowing layered flames!
    fill_ellipse(f, 32, 49, 10, 6, FIRE["red"])
    fill_ellipse(f, 32, 48, 8, 6, FIRE["orange"])
    fill_ellipse(f, 31, 49, 5, 5, FIRE["yellow"])
    fill_ellipse(f, 32, 50, 3, 3, FIRE["white"])
    px(f, 27, 41, FIRE["yellow"]); px(f, 36, 42, FIRE["orange"]); px(f, 31, 40, FIRE["yellow"])
    # Hearth stone slab at bottom
    rect(f, 4, 58, 60, 63, STONE["hi"]); hline(f, 4, 60, 62, STONE["dark"])
    f = add_outline(f, OUTLINE)
    im.paste(f, (0, 0), f)
    return im

def make_kitchen_hearth():
    """64x64 kitchen stove/hearth with bubbling iron cauldron & hanging pot."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    k = Image.new("RGBA", (64, 64), TRANSP)
    # Stone stove hood & wall backing
    rect(k, 6, 4, 58, 22, STONE["mid"]); hline(k, 6, 58, 5, STONE["hi"]); hline(k, 6, 58, 21, STONE["dark"])
    # Iron pot rack bar + hanging ladle
    rect(k, 10, 22, 54, 25, IRON["dark"]); hline(k, 10, 54, 23, IRON["hi"])
    vline(k, 46, 25, 34, IRON["hi"]); fill_ellipse(k, 46, 35, 3, 2, IRON["base"])
    # Lower brick/stone stove base (x=6..58, y=34..62)
    rect(k, 6, 34, 58, 62, STONE["base"]); hline(k, 6, 58, 35, STONE["hi"])
    for y in range(42, 62, 6): hline(k, 6, 58, y, STONE["deep"])
    # Firebox glow on left
    rect(k, 12, 46, 32, 59, VOID_BG)
    fill_ellipse(k, 22, 54, 7, 4, FIRE["orange"]); fill_ellipse(k, 22, 55, 4, 2, FIRE["yellow"])
    # Bubbling iron cauldron on top-left of stove!
    fill_ellipse(k, 22, 34, 9, 8, IRON["dark"])
    fill_ellipse(k, 21, 33, 7, 6, IRON["base"])
    fill_ellipse(k, 22, 29, 7, 3, LEAF["hi"])  # Green herbal stew!
    px(k, 20, 28, (255, 255, 220, 255)); px(k, 24, 29, (255, 255, 220, 255))
    # Steam wisps
    px(k, 19, 23, CREAM_CLOTH["hi"]); px(k, 23, 20, CREAM_CLOTH["hi"]); px(k, 21, 17, CREAM_CLOTH["hi"])
    # Wooden cutting block & bread on right side of stove
    rect(k, 38, 34, 54, 42, WOOD["hi"]); box_outline(k, 38, 34, 54, 42, WOOD["dark"])
    fill_ellipse(k, 46, 37, 5, 3, OAK["hi"])
    k = add_outline(k, OUTLINE)
    im.paste(k, (0, 0), k)
    return im

def make_cupboard():
    """64x64 wooden kitchen cupboard / pantry stocked with dishes & jars."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    c = Image.new("RGBA", (64, 64), TRANSP)
    rect(c, 4, 4, 60, 62, WOOD["base"]); hline(c, 4, 60, 5, WOOD["hi"]); hline(c, 4, 60, 61, WOOD["dark"])
    # Upper open dish shelves (y=9..36)
    rect(c, 7, 9, 57, 36, WOOD["deep"])
    for sy in (18, 27):
        rect(c, 7, sy, 57, sy + 2, WOOD["hi"])
    # Plates, jars, and spice bottles
    for px0 in (11, 20, 29):
        fill_ellipse(c, px0 + 3, 14, 4, 3, CREAM_CLOTH["hi"])
    for jx, jc in [(40, TEAL_CLOTH["hi"]), (46, RED_CLOTH["hi"]), (51, GOLD["hi"])]:
        rect(c, jx, 11, jx + 4, 18, jc)
    for jx, jc in [(10, OAK["hi"]), (17, OAK["hi"]), (26, CREAM_CLOTH["hi"]), (35, TEAL_CLOTH["base"]), (44, RED_CLOTH["base"]), (51, GOLD["base"])]:
        rect(c, jx, 21, jx + 5, 27, jc)
    for px0 in (12, 24, 36, 48):
        rect(c, px0, 30, px0 + 7, 35, WOOD["hi"])
    # Lower cabinet doors (y=39..59)
    for dx0 in (8, 33):
        rect(c, dx0, 40, dx0 + 23, 58, WOOD["mid"]); box_outline(c, dx0, 40, dx0 + 23, 58, WOOD["dark"])
        rect(c, dx0 + 2, 42, dx0 + 21, 56, WOOD["base"])
    rect(c, 28, 47, 30, 51, GOLD["hi"]); rect(c, 34, 47, 36, 51, GOLD["hi"])
    c = add_outline(c, OUTLINE)
    im.paste(c, (0, 0), c)
    return im

def make_bookshelf(w_tiles=2):
    """32x64 or 64x64 tall wooden bookshelf packed with colorful leather books."""
    W = w_tiles * T
    im = Image.new("RGBA", (W, 64), TRANSP)
    b = Image.new("RGBA", (W, 64), TRANSP)
    rect(b, 3, 4, W - 3, 62, WOOD["base"]); hline(b, 3, W - 3, 5, WOOD["hi"]); hline(b, 3, W - 3, 61, WOOD["dark"])
    book_cols = [RED_CLOTH["base"], TEAL_CLOTH["base"], BLUE_CLOTH["base"], PURPLE_CLOTH["base"], GOLD["base"], LEAF["base"], CREAM_CLOTH["base"]]
    for si, sy in enumerate([9, 22, 35, 48]):
        rect(b, 6, sy, W - 6, sy + 10, WOOD["deep"])
        rect(b, 6, sy + 10, W - 6, sy + 12, WOOD["hi"])
        x = 7
        bi = si * 3
        while x < W - 9:
            bw = 3 if (bi % 3 != 0) else 4
            bh = 8 if (bi % 2 == 0) else 9
            col = book_cols[bi % len(book_cols)]
            rect(b, x, sy + 10 - bh, min(W - 6, x + bw), sy + 10, col)
            px(b, x + 1, sy + 11 - bh, GOLD["hi"])  # Spine band
            x += bw + 1
            bi += 1
    b = add_outline(b, OUTLINE)
    im.paste(b, (0, 0), b)
    return im

def make_wardrobe():
    im = Image.new("RGBA", (32, 64), TRANSP)
    w = Image.new("RGBA", (32, 64), TRANSP)
    rect(w, 4, 4, 28, 62, WOOD["base"]); hline(w, 4, 28, 5, WOOD["hi"]); hline(w, 4, 28, 61, WOOD["dark"])
    rect(w, 6, 9, 15, 48, WOOD["mid"]); box_outline(w, 6, 9, 15, 48, WOOD["dark"])
    rect(w, 17, 9, 26, 48, WOOD["mid"]); box_outline(w, 17, 9, 26, 48, WOOD["dark"])
    px(w, 14, 28, GOLD["hi"]); px(w, 17, 28, GOLD["hi"])
    rect(w, 6, 50, 26, 59, WOOD["mid"]); box_outline(w, 6, 50, 26, 59, WOOD["dark"])
    rect(w, 14, 53, 18, 55, GOLD["hi"])
    w = add_outline(w, OUTLINE)
    im.paste(w, (0, 0), w)
    return im

def make_grandfather_clock():
    im = Image.new("RGBA", (32, 64), TRANSP)
    c = Image.new("RGBA", (32, 64), TRANSP)
    rect(c, 7, 4, 25, 24, WOOD["base"]); hline(c, 7, 25, 5, WOOD["hi"])
    rect(c, 9, 24, 23, 52, WOOD["mid"]); vline(c, 10, 24, 52, WOOD["hi"])
    rect(c, 6, 52, 26, 62, WOOD["base"]); hline(c, 6, 26, 53, WOOD["hi"])
    # Clock dial
    fill_ellipse(c, 16, 14, 6, 6, CREAM_CLOTH["hi"])
    box_outline(c, 10, 8, 22, 20, GOLD["base"])
    vline(c, 16, 10, 15, OUTLINE); hline(c, 16, 20, 14, OUTLINE)
    # Pendulum window
    rect(c, 12, 28, 20, 48, WOOD["deep"])
    vline(c, 16, 29, 43, GOLD["base"]); fill_ellipse(c, 16, 44, 3, 3, GOLD["hi"])
    c = add_outline(c, OUTLINE)
    im.paste(c, (0, 0), c)
    return im

def make_tall_plant():
    im = Image.new("RGBA", (32, 64), TRANSP)
    dither_shadow_ellipse(im, 16, 59, 9, 3)
    p = Image.new("RGBA", (32, 64), TRANSP)
    # Terracotta pot
    rect(p, 9, 44, 23, 59, (186, 94, 64, 255)); rect(p, 7, 42, 25, 46, (214, 118, 82, 255))
    vline(p, 10, 46, 59, (214, 118, 82, 255)); vline(p, 21, 46, 59, (136, 60, 44, 255))
    # Lush indoor leafy fronds
    for cx, cy, rx, ry, col in [
        (16, 30, 11, 12, LEAF["dark"]), (16, 28, 10, 10, LEAF["base"]),
        (10, 26, 6, 5, LEAF["hi"]), (21, 24, 6, 5, LEAF["base"]),
        (16, 18, 7, 6, LEAF["hi"]), (15, 34, 7, 5, LEAF["mid"])
    ]:
        fill_ellipse(p, cx, cy, rx, ry, col)
    p = add_outline(p, OUTLINE)
    im.paste(p, (0, 0), p)
    return im


# ==============================================================================
# 2. MODULAR INN / TAVERN BAR & RECEPTION COUNTER (Row 2)
# ==============================================================================

def make_counter_tile(kind):
    im = new_tile()
    c = new_tile()
    def hbar(x0, x1):
        # Polished oak countertop (y=6..15) + paneled front (y=15..29)
        rect(c, x0, 6, x1, 15, OAK["hi"]); hline(c, x0, x1, 14, OAK["dark"])
        rect(c, x0, 15, x1, 29, WOOD["base"]); hline(c, x0, x1, 28, WOOD["dark"])
        for px0 in range(x0 + 4, x1 - 2, 8):
            box_outline(c, px0, 17, min(x1 - 1, px0 + 6), 26, WOOD["dark"])

    def vbar(y0, y1):
        rect(c, 8, y0, 24, y1, OAK["hi"]); vline(c, 22, y0, y1, OAK["dark"]); vline(c, 23, y0, y1, WOOD["dark"])
        rect(c, 10, y0, 22, y1, OAK["base"])

    if kind == "HL": hbar(3, 32)
    elif kind == "HM": hbar(0, 32)
    elif kind == "HR": hbar(0, 29)
    elif kind == "TL": hbar(8, 32); vbar(6, 32)
    elif kind == "TR": hbar(0, 24); vbar(6, 32)
    elif kind == "BL": hbar(8, 32); vbar(0, 29)
    elif kind == "BR": hbar(0, 24); vbar(0, 29)
    elif kind == "VT": vbar(6, 32)
    elif kind == "VM": vbar(0, 32)
    elif kind == "VB": vbar(0, 29)
    elif kind == "flap_closed":
        rect(c, 0, 8, 32, 15, OAK["base"]); hline(c, 0, 32, 8, OAK["hi"]); vline(c, 2, 8, 15, IRON["hi"]); vline(c, 29, 8, 15, IRON["hi"])
    elif kind == "flap_open":
        rect(c, 0, 6, 6, 29, WOOD["base"]); rect(c, 26, 6, 32, 29, WOOD["base"])
    elif kind == "sink":
        hbar(2, 30)
        rect(c, 7, 8, 25, 14, STONE["deep"]); rect(c, 8, 9, 24, 13, (96, 178, 222, 255))
        rect(c, 15, 4, 18, 9, IRON["hi"])  # Faucet
    elif kind == "prep":
        hbar(2, 30)
        rect(c, 6, 7, 20, 14, CREAM_CLOTH["base"]); hline(c, 22, 28, 10, IRON["hi"]); rect(c, 26, 9, 29, 12, WOOD["dark"])
    elif kind == "ledger":
        # Open reception guestbook + brass service bell overlay!
        rect(c, 5, 10, 19, 22, RED_CLOTH["base"]); rect(c, 6, 11, 18, 21, CREAM_CLOTH["hi"])
        vline(c, 12, 11, 21, WOOD["dark"]); hline(c, 7, 11, 14, WOOD["mid"]); hline(c, 13, 17, 14, WOOD["mid"])
        fill_ellipse(c, 24, 17, 4, 3, GOLD["base"]); px(c, 24, 13, GOLD["hi"]); px(c, 23, 16, GOLD["hi"])
    elif kind == "tap_rack":
        rect(c, 6, 6, 26, 24, WOOD["base"]); box_outline(c, 6, 6, 26, 24, WOOD["hi"])
        for mx in (9, 15, 21):
            rect(c, mx, 11, mx + 4, 19, GOLD["base"]); hline(c, mx, mx + 4, 10, CREAM_CLOTH["hi"])

    c = add_outline(c, OUTLINE)
    im.paste(c, (0, 0), c)
    return im


# ==============================================================================
# 3. TABLES, CHAIRS, DECOR & TABLETOP OVERLAYS (Rows 3-5)
# ==============================================================================

def make_table(w_px, h_px, round_tbl=False):
    im = Image.new("RGBA", (w_px, h_px), TRANSP)
    t = Image.new("RGBA", (w_px, h_px), TRANSP)
    if round_tbl:
        rect(t, 13, 20, 19, 29, WOOD["dark"])
        fill_ellipse(t, 16, 15, 12, 9, WOOD["dark"])
        fill_ellipse(t, 16, 14, 12, 8, OAK["base"])
        fill_ellipse(t, 15, 12, 10, 6, OAK["hi"])
    else:
        # Legs
        rect(t, 5, h_px - 10, 10, h_px - 3, WOOD["dark"])
        rect(t, w_px - 10, h_px - 10, w_px - 5, h_px - 3, WOOD["dark"])
        # Tabletop
        rect(t, 3, 5, w_px - 3, h_px - 9, OAK["base"])
        hline(t, 3, w_px - 3, 6, OAK["hi"])
        for y in range(12, h_px - 10, 7): hline(t, 4, w_px - 4, y, OAK["mid"])
        rect(t, 3, h_px - 11, w_px - 3, h_px - 7, WOOD["mid"])
    t = add_outline(t, OUTLINE)
    im.paste(t, (0, 0), t)
    return im

def make_chair(facing="front"):
    im = new_tile()
    c = new_tile()
    if facing == "front":
        rect(c, 9, 5, 23, 17, WOOD["base"]); hline(c, 9, 23, 6, WOOD["hi"]); box_outline(c, 11, 8, 21, 15, WOOD["dark"])
        rect(c, 8, 16, 24, 24, OAK["hi"]); hline(c, 8, 24, 23, WOOD["dark"])
        rect(c, 9, 24, 12, 29, WOOD["dark"]); rect(c, 20, 24, 23, 29, WOOD["dark"])
    elif facing == "back":
        rect(c, 8, 6, 24, 24, WOOD["base"]); hline(c, 8, 24, 7, WOOD["hi"])
        for y in (12, 18): hline(c, 9, 23, y, WOOD["dark"])
        rect(c, 9, 24, 12, 29, WOOD["dark"]); rect(c, 20, 24, 23, 29, WOOD["dark"])
    elif facing == "right":
        rect(c, 8, 5, 13, 29, WOOD["base"]); vline(c, 9, 5, 29, WOOD["hi"])
        rect(c, 12, 17, 24, 23, OAK["hi"]); rect(c, 21, 23, 24, 29, WOOD["dark"])
    elif facing == "left":
        rect(c, 19, 5, 24, 29, WOOD["base"]); vline(c, 20, 5, 29, WOOD["hi"])
        rect(c, 8, 17, 20, 23, OAK["hi"]); rect(c, 8, 23, 11, 29, WOOD["dark"])
    elif facing == "stool":
        rect(c, 10, 18, 13, 29, WOOD["dark"]); rect(c, 19, 18, 22, 29, WOOD["dark"]); hline(c, 11, 21, 24, WOOD["mid"])
        fill_ellipse(c, 16, 15, 8, 5, OAK["hi"]); fill_ellipse(c, 16, 16, 7, 4, OAK["base"])
    elif facing == "armchair":
        rect(c, 5, 6, 27, 26, RED_CLOTH["base"]); rect(c, 7, 8, 25, 17, RED_CLOTH["hi"])
        rect(c, 4, 14, 9, 27, WOOD["base"]); rect(c, 23, 14, 28, 27, WOOD["base"])
        rect(c, 9, 17, 23, 25, RED_CLOTH["hi"]); hline(c, 9, 23, 24, RED_CLOTH["dark"])
        rect(c, 6, 27, 10, 30, WOOD["dark"]); rect(c, 22, 27, 26, 30, WOOD["dark"])
    c = add_outline(c, OUTLINE)
    im.paste(c, (0, 0), c)
    return im


def build_home_inn_sheet():
    cols, rows = 16, 6
    sheet = Image.new("RGBA", (cols * T, rows * T), TRANSP)

    # Rows 0-1: Beds, Hearth, Kitchen, Bookshelves, Wardrobe, Clock, Plant
    for c, im in [
        (0, make_single_bed(RED_CLOTH)),
        (1, make_single_bed(BLUE_CLOTH)),
        (2, make_double_bed()),
        (4, make_fireplace()),
        (6, make_kitchen_hearth()),
        (8, make_cupboard()),
        (10, make_bookshelf(1)),
        (11, make_bookshelf(2)),
        (13, make_wardrobe()),
        (14, make_grandfather_clock()),
        (15, make_tall_plant()),
    ]:
        sheet.paste(im, (c * T, 0), im)

    # Row 2: Modular Bar & Reception Counter (16 tiles)
    ckinds = ["HL", "HM", "HR", "TL", "TR", "BL", "BR", "VT", "VM", "VB",
              "flap_closed", "flap_open", "sink", "prep", "ledger", "tap_rack"]
    for i, ck in enumerate(ckinds):
        paste_tile(sheet, make_counter_tile(ck), i, 2)

    # Row 3: Tables, Chairs, Nightstand & Kegs
    wt = make_table(64, 32); sheet.paste(wt, (0 * T, 3 * T), wt)
    # Modular long banquet table L, M, R (cols 2..4)
    for i, side in enumerate(["L", "M", "R"]):
        mt = new_tile()
        x0 = 3 if side == "L" else 0
        x1 = 29 if side == "R" else 32
        rect(mt, x0, 5, x1, 22, OAK["base"]); hline(mt, x0, x1, 6, OAK["hi"]); hline(mt, x0, x1, 21, WOOD["dark"])
        if side == "L": rect(mt, 5, 22, 10, 29, WOOD["dark"])
        if side == "R": rect(mt, 22, 22, 27, 29, WOOD["dark"])
        mt = add_outline(mt, OUTLINE)
        paste_tile(sheet, mt, 2 + i, 3)

    paste_tile(sheet, make_table(32, 32, True), 5, 3)
    for i, fk in enumerate(["front", "back", "right", "left", "stool", "armchair"]):
        paste_tile(sheet, make_chair(fk), 6 + i, 3)

    # Nightstand with lit candle (col 12, row 3)
    ns = new_tile()
    rect(ns, 6, 11, 26, 29, WOOD["base"]); hline(ns, 6, 26, 12, WOOD["hi"]); box_outline(ns, 9, 16, 23, 25, WOOD["dark"]); px(ns, 16, 20, GOLD["hi"])
    rect(ns, 14, 6, 18, 12, CREAM_CLOTH["hi"]); px(ns, 16, 4, FIRE["yellow"]); px(ns, 16, 5, FIRE["orange"])
    ns = add_outline(ns, OUTLINE); paste_tile(sheet, ns, 12, 3)

    # Single Ale Barrel (col 13, row 3)
    ab = new_tile()
    fill_ellipse(ab, 16, 18, 8, 10, WOOD["base"]); hline(ab, 9, 23, 13, IRON["dark"]); hline(ab, 9, 23, 22, IRON["dark"]); fill_ellipse(ab, 16, 10, 7, 3, WOOD["hi"])
    ab = add_outline(ab, OUTLINE); paste_tile(sheet, ab, 13, 3)

    # Double Keg Rack on Timber Cradle (64x32 at cols 14..15, row 3)
    kr = Image.new("RGBA", (64, 32), TRANSP)
    rect(kr, 6, 20, 58, 29, WOOD["dark"]); hline(kr, 6, 58, 21, WOOD["base"])
    for kx in (18, 45):
        fill_ellipse(kr, kx, 14, 11, 9, WOOD["base"])
        vline(kr, kx - 5, 6, 22, IRON["dark"]); vline(kr, kx + 5, 6, 22, IRON["dark"])
        fill_ellipse(kr, kx, 11, 8, 4, WOOD["hi"])
        rect(kr, kx - 1, 18, kx + 2, 22, GOLD["base"])  # Brass spigot!
    kr = add_outline(kr, OUTLINE); sheet.paste(kr, (14 * T, 3 * T), kr)

    # Rows 4-5: Large 64x64 Table, Sofa, Chest, Wall Decor & Tabletop Overlays
    lt = make_table(64, 64); sheet.paste(lt, (0 * T, 4 * T), lt)

    # Cozy Crimson Sofa (64x32 at cols 2..3, row 4)
    sf = Image.new("RGBA", (64, 32), TRANSP)
    rect(sf, 5, 6, 59, 26, RED_CLOTH["base"]); rect(sf, 8, 8, 56, 16, RED_CLOTH["hi"])
    rect(sf, 4, 13, 10, 27, WOOD["base"]); rect(sf, 54, 13, 60, 27, WOOD["base"])
    rect(sf, 10, 17, 54, 25, RED_CLOTH["hi"]); vline(sf, 32, 17, 25, RED_CLOTH["dark"])
    sf = add_outline(sf, OUTLINE); sheet.paste(sf, (2 * T, 4 * T), sf)

    # Wooden Chest (col 2, row 5) & Washstand (col 3, row 5)
    ch = new_tile()
    rect(ch, 5, 10, 27, 28, WOOD["base"]); hline(ch, 5, 27, 11, WOOD["hi"]); hline(ch, 5, 27, 18, IRON["dark"]); rect(ch, 14, 16, 18, 21, GOLD["hi"])
    ch = add_outline(ch, OUTLINE); paste_tile(sheet, ch, 2, 5)

    ws = new_tile()
    rect(ws, 6, 14, 26, 29, WOOD["base"]); hline(ws, 6, 26, 15, WOOD["hi"])
    fill_ellipse(ws, 16, 13, 7, 3, CREAM_CLOTH["hi"]); rect(ws, 18, 6, 22, 13, CREAM_CLOTH["base"])
    ws = add_outline(ws, OUTLINE); paste_tile(sheet, ws, 3, 5)

    # Row 4, cols 4..15: Wall paintings, tapestry, sconce, chandelier, wall shelf, shield, small plant, coat rack, broom
    # Landscape Painting (64x32 at cols 4..5, row 4)
    pt = Image.new("RGBA", (64, 32), TRANSP)
    rect(pt, 5, 4, 59, 28, GOLD["base"]); box_outline(pt, 5, 4, 59, 28, GOLD["hi"])
    rect(pt, 8, 7, 56, 25, (140, 200, 240, 255))  # Sky
    rect(pt, 8, 17, 56, 25, LEAF["base"])          # Meadow
    fill_ellipse(pt, 22, 17, 10, 7, STONE["mid"]); fill_ellipse(pt, 38, 17, 12, 8, STONE["base"])  # Mountains
    fill_ellipse(pt, 48, 11, 3, 3, GOLD["hi"])     # Sun
    pt = add_outline(pt, OUTLINE); sheet.paste(pt, (4 * T, 4 * T), pt)

    # Small Portrait (col 6, row 4)
    pr = new_tile()
    rect(pr, 7, 5, 25, 27, GOLD["base"]); rect(pr, 10, 8, 22, 24, TEAL_CLOTH["dark"])
    fill_ellipse(pr, 16, 14, 4, 4, (242, 202, 168, 255)); rect(pr, 12, 18, 20, 24, RED_CLOTH["base"])
    pr = add_outline(pr, OUTLINE); paste_tile(sheet, pr, 6, 4)

    # Mounted Tapestry (64x32 at cols 7..8, row 4)
    tp = Image.new("RGBA", (64, 32), TRANSP)
    rect(tp, 4, 4, 60, 7, WOOD["hi"]); rect(tp, 7, 7, 57, 28, RED_CLOTH["base"])
    box_outline(tp, 9, 9, 55, 26, GOLD["hi"]); rect(tp, 27, 12, 37, 23, GOLD["base"]); rect(tp, 30, 15, 34, 20, CRYSTAL_T["hi"])
    tp = add_outline(tp, OUTLINE); sheet.paste(tp, (7 * T, 4 * T), tp)

    # Wall Sconce (col 9, row 4)
    sc = new_tile()
    rect(sc, 13, 14, 19, 24, IRON["base"]); rect(sc, 14, 9, 18, 16, CREAM_CLOTH["hi"])
    fill_ellipse(sc, 16, 7, 3, 3, FIRE["yellow"]); px(sc, 16, 7, FIRE["white"])
    sc = add_outline(sc, OUTLINE); paste_tile(sheet, sc, 9, 4)

    # Hanging Chandelier (col 10, row 4)
    chd = new_tile()
    vline(chd, 16, 0, 14, IRON["hi"]); rect(chd, 5, 14, 27, 18, GOLD["base"])
    for cx in (7, 16, 25):
        rect(chd, cx - 1, 10, cx + 2, 15, CREAM_CLOTH["hi"]); px(chd, cx, 8, FIRE["yellow"])
    chd = add_outline(chd, OUTLINE); paste_tile(sheet, chd, 10, 4)

    # Wall Shelf with Bottles (col 11, row 4)
    shf = new_tile()
    rect(shf, 4, 18, 28, 22, WOOD["hi"]); rect(shf, 6, 22, 9, 26, WOOD["dark"]); rect(shf, 23, 22, 26, 26, WOOD["dark"])
    for bx, bc in [(7, LEAF["hi"]), (13, RED_CLOTH["hi"]), (19, GOLD["hi"]), (23, TEAL_CLOTH["hi"])]:
        rect(shf, bx, 10, bx + 4, 18, bc)
    shf = add_outline(shf, OUTLINE); paste_tile(sheet, shf, 11, 4)

    # Tavern Shield (col 12, row 4)
    shd = new_tile()
    fill_ellipse(shd, 16, 16, 9, 10, BLUE_CLOTH["base"]); box_outline(shd, 11, 10, 21, 22, GOLD["hi"]); rect(shd, 15, 10, 17, 22, GOLD["hi"])
    shd = add_outline(shd, OUTLINE); paste_tile(sheet, shd, 12, 4)

    # Small Potted Flower (col 13, row 4)
    pf = new_tile()
    rect(pf, 11, 19, 21, 28, (186, 94, 64, 255)); fill_ellipse(pf, 16, 16, 7, 5, LEAF["base"])
    for fx, fy, fc in [(13, 13, RED_CLOTH["hi"]), (18, 12, GOLD["hi"]), (16, 16, RED_CLOTH["hi"])]: rect(pf, fx, fy, fx + 2, fy + 2, fc)
    pf = add_outline(pf, OUTLINE); paste_tile(sheet, pf, 13, 4)

    # Coat Rack (col 14, row 4) & Broom/Bucket (col 15, row 4)
    cr = new_tile()
    rect(cr, 14, 6, 18, 28, WOOD["base"]); rect(cr, 9, 26, 23, 29, WOOD["dark"])
    hline(cr, 9, 23, 10, WOOD["hi"]); fill_ellipse(cr, 11, 9, 4, 3, TEAL_CLOTH["base"])
    cr = add_outline(cr, OUTLINE); paste_tile(sheet, cr, 14, 4)

    br = new_tile()
    vline(br, 10, 4, 22, WOOD["hi"]); rect(br, 7, 20, 14, 29, GOLD["base"])
    rect(br, 17, 17, 27, 28, WOOD["mid"]); hline(br, 17, 27, 19, IRON["hi"])
    br = add_outline(br, OUTLINE); paste_tile(sheet, br, 15, 4)

    # Row 5, cols 4..15: Transparent Tabletop Overlays!
    overlays = [
        ("mugs",    lambda o: (rect(o, 7, 12, 13, 21, GOLD["base"]), hline(o, 7, 13, 11, CREAM_CLOTH["hi"]), rect(o, 17, 14, 23, 23, GOLD["base"]), hline(o, 17, 23, 13, CREAM_CLOTH["hi"]))),
        ("plate",   lambda o: (fill_ellipse(o, 14, 17, 7, 5, CREAM_CLOTH["hi"]), fill_ellipse(o, 14, 17, 4, 3, CREAM_CLOTH["dark"]), rect(o, 22, 11, 26, 18, GOLD["hi"]))),
        ("roast",   lambda o: (fill_ellipse(o, 16, 17, 10, 6, CREAM_CLOTH["hi"]), fill_ellipse(o, 16, 16, 7, 4, (196, 104, 48, 255)), px(o, 23, 15, CREAM_CLOTH["hi"]))),
        ("bread",   lambda o: (fill_ellipse(o, 12, 17, 6, 4, OAK["hi"]), rect(o, 19, 14, 26, 20, GOLD["hi"]))),
        ("candle",  lambda o: (rect(o, 12, 20, 20, 23, GOLD["base"]), rect(o, 14, 11, 18, 20, CREAM_CLOTH["hi"]), fill_ellipse(o, 16, 8, 2, 3, FIRE["yellow"]))),
        ("books",   lambda o: (rect(o, 7, 14, 21, 22, RED_CLOTH["base"]), rect(o, 9, 12, 23, 19, BLUE_CLOTH["base"]), hline(o, 9, 23, 18, CREAM_CLOTH["hi"]))),
        ("teapot",  lambda o: (fill_ellipse(o, 13, 17, 5, 5, TEAL_CLOTH["hi"]), rect(o, 20, 17, 25, 21, CREAM_CLOTH["hi"]))),
        ("fruit",   lambda o: (fill_ellipse(o, 16, 19, 8, 4, WOOD["base"]), rect(o, 11, 14, 14, 17, RED_CLOTH["hi"]), rect(o, 15, 13, 18, 16, GOLD["hi"]), rect(o, 18, 14, 21, 17, LEAF["hi"]))),
        ("cards",   lambda o: (rect(o, 8, 14, 14, 21, CREAM_CLOTH["hi"]), rect(o, 13, 12, 19, 19, CREAM_CLOTH["hi"]), px(o, 16, 15, RED_CLOTH["hi"]), rect(o, 21, 18, 24, 20, GOLD["hi"]))),
        ("vase",    lambda o: (rect(o, 13, 16, 19, 24, BLUE_CLOTH["hi"]), fill_ellipse(o, 16, 12, 5, 4, LEAF["base"]), rect(o, 14, 9, 17, 12, RED_CLOTH["hi"]), rect(o, 17, 11, 19, 13, GOLD["hi"]))),
        ("scroll",  lambda o: (rect(o, 7, 12, 21, 22, CREAM_CLOTH["hi"]), hline(o, 9, 19, 15, WOOD["mid"]), hline(o, 9, 17, 18, WOOD["mid"]), rect(o, 23, 16, 26, 21, IRON["dark"]))),
        ("lamp",    lambda o: (rect(o, 12, 19, 20, 23, IRON["base"]), rect(o, 13, 11, 19, 19, FIRE["yellow"]), rect(o, 12, 9, 20, 11, IRON["dark"]))),
    ]
    for i, (_, fn) in enumerate(overlays):
        ov = new_tile()
        fn(ov)
        ov = add_outline(ov, OUTLINE)
        paste_tile(sheet, ov, 4 + i, 5)

    sheet = enforce_hard_alpha(sheet)
    out_path = "/workspace/qualia_out/tilesets/fantasy_indoors/final/indoor_home_inn.png"
    sheet.save(out_path)
    print("Saved", out_path, sheet.size)
    bg = Image.new("RGBA", sheet.size, (34, 38, 48, 255))
    bg.paste(sheet, (0, 0), sheet)
    bg.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("/tmp/test_indoor_home_inn_2x.png")

if __name__ == "__main__":
    build_home_inn_sheet()
