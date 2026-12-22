"""Generate final/indoor_shop_workshop.png (512x160, 16x5 tiles of 32x32)."""
import math
from PIL import Image
from indoor_palette import (
    T, OUTLINE, VOID_BG, TRANSP,
    OAK, WALNUT, WOOD, TIMBER, STONE, PLASTER,
    RED_CLOTH, TEAL_CLOTH, BLUE_CLOTH, PURPLE_CLOTH, CREAM_CLOTH,
    GOLD, IRON, FIRE, GLASS, LEAF, CRYSTAL_V, CRYSTAL_T, CRYSTAL_A,
    h2, new_tile, px, rect, hline, vline, box_outline, fill_ellipse,
    add_outline, enforce_hard_alpha, paste_tile, dither_shadow_ellipse
)

# ==============================================================================
# 1. STOCKED SHELVES, WEAPON/ARMOR RACKS & GEMSMITH FORGE LANDMARKS (Rows 0-1)
# ==============================================================================

def make_potion_shelf():
    """64x64 stocked alchemy/potion shop shelf with glowing flasks."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    s = Image.new("RGBA", (64, 64), TRANSP)
    rect(s, 3, 4, 61, 62, WOOD["base"]); hline(s, 3, 61, 5, WOOD["hi"]); hline(s, 3, 61, 61, WOOD["dark"])
    pcols = [CRYSTAL_V["hi"], CRYSTAL_T["hi"], RED_CLOTH["hi"], GOLD["hi"], LEAF["hi"], BLUE_CLOTH["hi"]]
    for si, sy in enumerate([9, 24, 39]):
        rect(s, 6, sy, 58, sy + 12, WOOD["deep"])
        rect(s, 6, sy + 12, 58, sy + 14, WOOD["hi"])
        for bi, bx in enumerate(range(9, 53, 8)):
            col = pcols[(si * 2 + bi) % len(pcols)]
            rect(s, bx + 1, sy + 2, bx + 4, sy + 5, CREAM_CLOTH["hi"])  # Cork & neck
            rect(s, bx, sy + 5, bx + 5, sy + 12, col)                   # Flask body
            px(s, bx + 1, sy + 6, (255, 255, 255, 255))                 # Specular glint
    # Bottom wooden storage drawer
    rect(s, 7, 54, 57, 60, WOOD["mid"]); box_outline(s, 7, 54, 57, 60, WOOD["dark"]); rect(s, 29, 56, 35, 58, GOLD["hi"])
    s = add_outline(s, OUTLINE); im.paste(s, (0, 0), s)
    return im

def make_goods_shelf(w_tiles=2):
    """64x64 or 32x64 general goods, scrolls & supply shop shelf."""
    W = w_tiles * T
    im = Image.new("RGBA", (W, 64), TRANSP)
    s = Image.new("RGBA", (W, 64), TRANSP)
    rect(s, 3, 4, W - 3, 62, WOOD["base"]); hline(s, 3, W - 3, 5, WOOD["hi"])
    for si, sy in enumerate([9, 24, 39]):
        rect(s, 6, sy, W - 6, sy + 12, WOOD["deep"])
        rect(s, 6, sy + 12, W - 6, sy + 14, WOOD["hi"])
        if si == 0:
            # Rolled scrolls & satchels
            for bx in range(8, W - 12, 10):
                rect(s, bx, sy + 4, bx + 8, sy + 11, CREAM_CLOTH["hi"]); hline(s, bx, bx + 8, sy + 7, RED_CLOTH["base"])
        elif si == 1:
            # Supply boxes & brass lanterns
            for bi, bx in enumerate(range(8, W - 12, 11)):
                if bi % 2 == 0:
                    rect(s, bx, sy + 3, bx + 9, sy + 11, OAK["base"]); box_outline(s, bx, sy + 3, bx + 9, sy + 11, OAK["hi"])
                else:
                    rect(s, bx + 1, sy + 3, bx + 7, sy + 11, GOLD["base"]); rect(s, bx + 2, sy + 5, bx + 6, sy + 9, FIRE["yellow"])
        else:
            # Coin pouches & folded goods
            for bi, bx in enumerate(range(8, W - 12, 10)):
                col = [PURPLE_CLOTH["hi"], TEAL_CLOTH["hi"], RED_CLOTH["hi"], GOLD["base"]][bi % 4]
                rect(s, bx, sy + 5, bx + 8, sy + 11, col)
    rect(s, 7, 54, W - 7, 60, WOOD["mid"]); box_outline(s, 7, 54, W - 7, 60, WOOD["dark"])
    s = add_outline(s, OUTLINE); im.paste(s, (0, 0), s)
    return im

def make_weapon_rack():
    im = Image.new("RGBA", (32, 64), TRANSP)
    w = Image.new("RGBA", (32, 64), TRANSP)
    # Wooden A-frame rack
    rect(w, 4, 14, 8, 60, WOOD["base"]); rect(w, 24, 14, 28, 60, WOOD["base"])
    rect(w, 4, 22, 28, 26, WOOD["hi"]); rect(w, 4, 52, 28, 57, WOOD["hi"])
    # Sword 1 (left)
    vline(w, 11, 10, 44, IRON["hi"]); vline(w, 12, 10, 44, IRON["base"])
    hline(w, 9, 15, 44, GOLD["hi"]); vline(w, 11, 45, 52, WOOD["dark"])
    # Spear (center)
    vline(w, 16, 6, 52, WOOD["hi"]); rect(w, 15, 5, 18, 12, IRON["hi"])
    # Battle axe / Sword 2 (right)
    vline(w, 21, 12, 52, WOOD["dark"]); rect(w, 18, 12, 24, 20, IRON["hi"]); vline(w, 21, 12, 20, IRON["dark"])
    w = add_outline(w, OUTLINE); im.paste(w, (0, 0), w)
    return im

def make_armor_stand():
    im = Image.new("RGBA", (32, 64), TRANSP)
    a = Image.new("RGBA", (32, 64), TRANSP)
    # Wooden stand pole & base
    rect(a, 14, 12, 18, 58, WOOD["base"]); rect(a, 8, 56, 24, 61, WOOD["hi"])
    # Steel helm
    fill_ellipse(a, 16, 12, 6, 6, IRON["base"]); fill_ellipse(a, 15, 10, 4, 3, IRON["hi"]); hline(a, 12, 20, 14, VOID_BG)
    # Steel breastplate & pauldrons
    rect(a, 7, 20, 25, 28, IRON["hi"]); rect(a, 10, 20, 22, 42, IRON["base"]); vline(a, 12, 21, 40, IRON["hi"])
    rect(a, 10, 38, 22, 42, GOLD["base"])  # Belt trim
    rect(a, 11, 42, 21, 49, RED_CLOTH["base"])  # Tunic skirt
    a = add_outline(a, OUTLINE); im.paste(a, (0, 0), a)
    return im

def make_fabric_rack():
    im = Image.new("RGBA", (32, 64), TRANSP)
    f = Image.new("RGBA", (32, 64), TRANSP)
    rect(f, 4, 6, 8, 60, WOOD["base"]); rect(f, 24, 6, 28, 60, WOOD["base"])
    for sy, pal in [(10, RED_CLOTH), (24, TEAL_CLOTH), (38, PURPLE_CLOTH), (50, GOLD)]:
        rect(f, 7, sy, 25, sy + 9, pal["base"]); hline(f, 7, 25, sy + 1, pal["hi"]); hline(f, 7, 25, sy + 8, pal["dark"])
    f = add_outline(f, OUTLINE); im.paste(f, (0, 0), f)
    return im

def make_crystal_furnace():
    """64x64 dressed stone Gemsmith crystal-forge furnace with radiant violet-amber hearth."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    f = Image.new("RGBA", (64, 64), TRANSP)
    # Tapered stone chimney hood (y=0..24)
    for y in range(0, 24):
        hw = 16 + y * 10 // 24
        for x in range(32 - hw, 32 + hw):
            col = STONE["deep"] if (y % 6 == 0 or (x + (y // 6) * 5) % 10 == 0) else (STONE["hi"] if y % 6 == 1 else STONE["base"])
            px(f, x, y, col)
    # Iron hood trim band
    rect(f, 5, 22, 59, 27, IRON["dark"]); hline(f, 5, 59, 23, IRON["hi"])
    # Heavy stone furnace body (y=27..62)
    for y in range(27, 62):
        ri = (y - 27) // 7
        for x in range(5, 59):
            bx = (x + ri * 6) % 12
            col = STONE["deep"] if ((y - 27) % 7 == 0 or bx == 0) else (STONE["mid"] if (x // 12 + ri) % 2 == 0 else STONE["base"])
            px(f, x, y, col)
    # Arched crystal-forge hearth opening (x=15..49, y=34..58)
    for y in range(33, 59):
        for x in range(15, 49):
            if y < 44 and math.hypot(x - 31.5, y - 44.0) > 16.5: continue
            px(f, x, y, VOID_BG)
    # Glowing violet-amber crystal crucible fire inside!
    fill_ellipse(f, 32, 50, 13, 6, CRYSTAL_V["dark"])
    fill_ellipse(f, 32, 49, 10, 6, CRYSTAL_V["base"])
    fill_ellipse(f, 32, 50, 7, 5, FIRE["orange"])
    fill_ellipse(f, 32, 51, 4, 3, FIRE["yellow"])
    px(f, 32, 51, FIRE["white"])
    # Small glowing crystal accents inlaid on stone pillars
    rect(f, 8, 36, 12, 44, CRYSTAL_V["hi"]); rect(f, 52, 36, 56, 44, CRYSTAL_T["hi"])
    rect(f, 4, 58, 60, 63, STONE["hi"]); hline(f, 4, 60, 62, STONE["dark"])
    f = add_outline(f, OUTLINE); im.paste(f, (0, 0), f)
    return im

def make_jeweler_workbench():
    """64x64 jeweler's crystal-cutting & polishing workbench with loupe, wheel & gems."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    w = Image.new("RGBA", (64, 64), TRANSP)
    # Back pegboard tool rack (x=6..58, y=6..26)
    rect(w, 6, 6, 58, 26, WOOD["dark"]); box_outline(w, 6, 6, 58, 26, WOOD["hi"])
    # Hanging jeweler's pliers, tiny hammers, brass calipers
    for tx in (12, 20, 28):
        vline(w, tx, 10, 22, IRON["hi"]); rect(w, tx - 1, 9, tx + 2, 13, IRON["base"])
    # Small crystal jars on pegboard shelf
    rect(w, 36, 18, 55, 21, WOOD["hi"])
    for jx, jc in [(38, CRYSTAL_V["hi"]), (44, CRYSTAL_T["hi"]), (50, CRYSTAL_A["hi"])]:
        rect(w, jx, 11, jx + 4, 18, jc)
    # Heavy workbench table (x=4..60, y=26..60)
    rect(w, 6, 36, 11, 60, WOOD["dark"]); rect(w, 53, 36, 58, 60, WOOD["dark"])
    rect(w, 10, 48, 54, 52, WOOD["mid"])  # Lower shelf
    rect(w, 4, 26, 60, 38, OAK["base"]); hline(w, 4, 60, 27, OAK["hi"]); hline(w, 4, 60, 37, WOOD["dark"])
    # Polishing wheel (left), velvet gem cushion (center), faceted Qualia crystals (right)
    fill_ellipse(w, 15, 29, 5, 5, STONE["hi"]); fill_ellipse(w, 15, 29, 2, 2, IRON["dark"])
    rect(w, 25, 28, 41, 35, PURPLE_CLOTH["dark"]); rect(w, 26, 29, 40, 34, PURPLE_CLOTH["base"])
    rect(w, 28, 30, 31, 33, CRYSTAL_V["hi"]); rect(w, 33, 30, 36, 33, CRYSTAL_T["hi"]); rect(w, 37, 30, 39, 32, GOLD["hi"])
    # Brass jeweler's lamp/loupe arm on right
    rect(w, 48, 22, 54, 34, CRYSTAL_V["base"]); rect(w, 49, 23, 52, 30, CRYSTAL_V["hi"])
    rect(w, 44, 27, 48, 34, CRYSTAL_T["hi"])
    w = add_outline(w, OUTLINE); im.paste(w, (0, 0), w)
    return im

def make_crystal_pedestal(cpal):
    """32x64 stone display pedestal topped with a glowing Qualia crystal spire."""
    im = Image.new("RGBA", (32, 64), TRANSP)
    dither_shadow_ellipse(im, 16, 59, 10, 3)
    p = Image.new("RGBA", (32, 64), TRANSP)
    # Stone pedestal (y=32..59)
    rect(p, 6, 52, 26, 59, STONE["mid"]); hline(p, 6, 26, 53, STONE["hi"])
    rect(p, 9, 36, 23, 52, STONE["base"]); vline(p, 10, 36, 52, STONE["hi"]); vline(p, 21, 36, 52, STONE["dark"])
    rect(p, 6, 31, 26, 36, STONE["hi"]); hline(p, 6, 26, 35, STONE["dark"])
    rect(p, 9, 29, 23, 32, PURPLE_CLOTH["base"])  # Velvet cushion
    # Faceted glowing crystal spire (y=6..30)
    for y in range(6, 30):
        hw = min(6, (y - 6) // 2 + 1) if y < 18 else max(3, 6 - (y - 18) // 3)
        for dx in range(-hw, hw + 1):
            col = cpal["hi"] if dx < -1 else (cpal["base"] if dx <= 2 else cpal["mid"])
            if y == 11 and dx == -1: col = (255, 255, 255, 255)
            px(p, 16 + dx, y, col)
    p = add_outline(p, OUTLINE); im.paste(p, (0, 0), p)
    return im

def make_crystal_brazier():
    im = Image.new("RGBA", (32, 64), TRANSP)
    dither_shadow_ellipse(im, 16, 59, 8, 3)
    b = Image.new("RGBA", (32, 64), TRANSP)
    rect(b, 13, 24, 19, 58, IRON["dark"]); vline(b, 14, 24, 58, IRON["hi"])
    rect(b, 9, 54, 23, 59, IRON["base"])
    rect(b, 8, 16, 24, 25, IRON["base"]); hline(b, 8, 24, 17, IRON["hi"])
    fill_ellipse(b, 16, 13, 6, 6, FIRE["orange"]); fill_ellipse(b, 16, 13, 4, 4, FIRE["yellow"]); px(b, 16, 12, FIRE["white"])
    b = add_outline(b, OUTLINE); im.paste(b, (0, 0), b)
    return im


# ==============================================================================
# 2. MODULAR SHOP GLASS DISPLAY CASES (Row 2)
# ==============================================================================

def make_display_case(kind):
    im = new_tile()
    c = new_tile()
    def hcase(x0, x1):
        # Wooden base + gleaming glass display top with colorful goods inside!
        rect(c, x0, 5, x1, 18, WOOD["base"]); rect(c, x0 + (2 if x0 > 0 else 0), 7, x1 - (2 if x1 < 32 else 0), 17, GLASS["base"])
        # Diagonal glass glint & tiny trinkets inside
        for gx in range(x0 + 4, x1 - 4, 9):
            rect(c, gx, 11, gx + 4, 15, [CRYSTAL_V["hi"], CRYSTAL_T["hi"], GOLD["hi"], RED_CLOTH["hi"]][(gx // 9) % 4])
            px(c, gx + 1, 8, GLASS["hi"]); px(c, gx, 9, GLASS["hi"])
        rect(c, x0, 18, x1, 29, WOOD["mid"]); hline(c, x0, x1, 18, WOOD["hi"]); hline(c, x0, x1, 28, WOOD["dark"])

    def vcase(y0, y1):
        rect(c, 7, y0, 25, y1, WOOD["base"])
        rect(c, 9, y0 + (2 if y0 > 0 else 0), 23, y1 - (2 if y1 < 32 else 0), GLASS["base"])
        for gy in range(y0 + 5, y1 - 5, 10):
            rect(c, 13, gy, 19, gy + 4, [GOLD["hi"], CRYSTAL_T["hi"], CRYSTAL_V["hi"]][(gy // 10) % 3])
            px(c, 11, gy - 1, GLASS["hi"])

    if kind == "HL": hcase(3, 32)
    elif kind == "HM": hcase(0, 32)
    elif kind == "HR": hcase(0, 29)
    elif kind == "TL": hcase(7, 32); vcase(5, 32)
    elif kind == "TR": hcase(0, 25); vcase(5, 32)
    elif kind == "BL": hcase(7, 32); vcase(0, 29)
    elif kind == "BR": hcase(0, 25); vcase(0, 29)
    elif kind == "VT": vcase(5, 32)
    elif kind == "VM": vcase(0, 32)
    elif kind == "VB": vcase(0, 29)
    elif kind == "scales":
        # Brass merchant scales & ledger
        rect(c, 14, 7, 18, 24, GOLD["base"]); rect(c, 10, 23, 22, 26, GOLD["dark"])
        hline(c, 6, 26, 10, GOLD["hi"])
        fill_ellipse(c, 8, 17, 4, 2, GOLD["hi"]); vline(c, 8, 11, 17, GOLD["base"])
        fill_ellipse(c, 24, 17, 4, 2, GOLD["hi"]); vline(c, 24, 11, 17, GOLD["base"])
    elif kind == "coin_chest":
        rect(c, 5, 13, 27, 28, WOOD["base"]); box_outline(c, 5, 13, 27, 28, IRON["dark"])
        rect(c, 5, 5, 27, 13, WOOD["mid"]); box_outline(c, 5, 5, 27, 13, WOOD["hi"])
        fill_ellipse(c, 16, 14, 9, 4, GOLD["base"]); fill_ellipse(c, 15, 13, 6, 2, GOLD["hi"])
    elif kind == "lockbox":
        rect(c, 7, 11, 25, 24, IRON["base"]); hline(c, 7, 25, 12, IRON["hi"]); rect(c, 14, 16, 18, 20, GOLD["hi"])
    elif kind == "gem_cushion":
        rect(c, 6, 11, 26, 23, PURPLE_CLOTH["base"]); box_outline(c, 6, 11, 26, 23, GOLD["hi"])
        rect(c, 10, 14, 14, 19, CRYSTAL_V["hi"]); rect(c, 17, 14, 21, 19, CRYSTAL_T["hi"])

    c = add_outline(c, OUTLINE); im.paste(c, (0, 0), c)
    return im


def build_shop_workshop_sheet():
    cols, rows = 16, 5
    sheet = Image.new("RGBA", (cols * T, rows * T), TRANSP)

    # Rows 0-1: Large shelves, racks & Gemsmith crystal-forge landmarks
    for c, im in [
        (0, make_potion_shelf()),
        (2, make_goods_shelf(2)),
        (4, make_goods_shelf(1)),
        (5, make_weapon_rack()),
        (6, make_armor_stand()),
        (7, make_fabric_rack()),
        (8, make_crystal_furnace()),
        (10, make_jeweler_workbench()),
        (12, make_crystal_pedestal(CRYSTAL_V)),
        (13, make_crystal_pedestal(CRYSTAL_T)),
        (14, make_crystal_pedestal(CRYSTAL_A)),
        (15, make_crystal_brazier()),
    ]:
        sheet.paste(im, (c * T, 0), im)

    # Row 2: Modular Glass Display Cases & Merchant Props + Produce Bin (64x32 at 14..15)
    dkinds = ["HL", "HM", "HR", "TL", "TR", "BL", "BR", "VT", "VM", "VB",
              "scales", "coin_chest", "lockbox", "gem_cushion"]
    for i, dk in enumerate(dkinds):
        paste_tile(sheet, make_display_case(dk), i, 2)

    pb = Image.new("RGBA", (64, 32), TRANSP)
    rect(pb, 4, 10, 60, 29, WOOD["base"]); hline(pb, 4, 60, 11, WOOD["hi"])
    for bx, col in [(8, RED_CLOTH["hi"]), (21, GOLD["hi"]), (34, LEAF["hi"]), (47, OAK["hi"])]:
        rect(pb, bx, 12, bx + 11, 22, WOOD["deep"])
        for ax in range(bx + 1, bx + 9, 4):
            rect(pb, ax, 13, ax + 3, 17, col); rect(pb, ax, 18, ax + 3, 21, col)
    pb = add_outline(pb, OUTLINE); sheet.paste(pb, (14 * T, 2 * T), pb)

    # Row 3: Forge & General Workshop Equipment
    # Anvil (0,3)
    anv = new_tile()
    rect(anv, 8, 22, 24, 28, IRON["dark"]); rect(anv, 11, 16, 21, 23, IRON["base"])
    rect(anv, 5, 10, 25, 17, IRON["base"]); hline(anv, 5, 25, 11, IRON["hi"]); rect(anv, 25, 11, 29, 14, IRON["hi"])
    anv = add_outline(anv, OUTLINE); paste_tile(sheet, anv, 0, 3)

    # Quenching Trough (1,3)
    qt = new_tile()
    rect(qt, 4, 10, 28, 27, WOOD["base"]); rect(qt, 6, 12, 26, 20, (74, 162, 214, 255)); hline(qt, 8, 22, 14, (196, 240, 255, 255))
    qt = add_outline(qt, OUTLINE); paste_tile(sheet, qt, 1, 3)

    # Bellows (2,3)
    bl = new_tile()
    fill_ellipse(bl, 13, 18, 8, 7, WOOD["base"]); fill_ellipse(bl, 13, 17, 6, 5, RED_CLOTH["dark"]); rect(bl, 20, 16, 28, 20, IRON["hi"])
    bl = add_outline(bl, OUTLINE); paste_tile(sheet, bl, 2, 3)

    # Raw Crystal Specimen Crate (3,3)
    cc = new_tile()
    rect(cc, 5, 12, 27, 28, WOOD["base"]); box_outline(cc, 5, 12, 27, 28, WOOD["hi"])
    rect(cc, 8, 7, 13, 15, CRYSTAL_V["hi"]); rect(cc, 14, 9, 19, 15, CRYSTAL_T["hi"]); rect(cc, 20, 8, 24, 15, CRYSTAL_A["hi"])
    cc = add_outline(cc, OUTLINE); paste_tile(sheet, cc, 3, 3)

    # Mineral & Crystal Sorting Bins (64x32 at cols 4..5, row 3)
    mb = Image.new("RGBA", (64, 32), TRANSP)
    rect(mb, 4, 10, 60, 29, WOOD["base"]); hline(mb, 4, 60, 11, WOOD["hi"])
    for bx, cp in [(7, CRYSTAL_V), (25, CRYSTAL_T), (43, CRYSTAL_A)]:
        rect(mb, bx, 12, bx + 14, 23, STONE["deep"])
        rect(mb, bx + 2, 14, bx + 7, 21, cp["hi"]); rect(mb, bx + 7, 15, bx + 12, 21, cp["base"])
    mb = add_outline(mb, OUTLINE); sheet.paste(mb, (4 * T, 3 * T), mb)

    # Wall-Mounted Tool Rack (64x32 at cols 6..7, row 3)
    tr = Image.new("RGBA", (64, 32), TRANSP)
    rect(tr, 4, 6, 60, 24, WOOD["base"]); box_outline(tr, 4, 6, 60, 24, WOOD["hi"])
    # Hammer, tongs, saw, calipers
    rect(tr, 10, 9, 17, 13, IRON["hi"]); vline(tr, 13, 13, 22, OAK["hi"])
    vline(tr, 24, 9, 22, IRON["hi"]); vline(tr, 27, 9, 22, IRON["hi"]); hline(tr, 23, 29, 15, IRON["base"])
    rect(tr, 35, 10, 46, 15, IRON["hi"]); rect(tr, 45, 10, 49, 17, WOOD["dark"])
    fill_ellipse(tr, 54, 15, 3, 5, GOLD["hi"])
    tr = add_outline(tr, OUTLINE); sheet.paste(tr, (6 * T, 3 * T), tr)

    # Drafting / Blueprint Desk (64x32 at cols 8..9, row 3)
    dd = Image.new("RGBA", (64, 32), TRANSP)
    rect(dd, 6, 20, 11, 29, WOOD["dark"]); rect(dd, 53, 20, 58, 29, WOOD["dark"])
    rect(dd, 4, 6, 60, 22, OAK["base"]); hline(dd, 4, 60, 7, OAK["hi"])
    rect(dd, 10, 8, 44, 19, BLUE_CLOTH["base"]); box_outline(dd, 12, 10, 42, 17, CREAM_CLOTH["hi"]); hline(dd, 14, 36, 13, CREAM_CLOTH["hi"])
    rect(dd, 48, 10, 55, 17, GOLD["hi"])  # Brass compass/ruler
    dd = add_outline(dd, OUTLINE); sheet.paste(dd, (8 * T, 3 * T), dd)

    # Craftsman Worktable (64x32 at cols 10..11, row 3)
    cw = Image.new("RGBA", (64, 32), TRANSP)
    rect(cw, 6, 20, 11, 29, WOOD["dark"]); rect(cw, 53, 20, 58, 29, WOOD["dark"])
    rect(cw, 4, 6, 60, 22, WOOD["base"]); hline(cw, 4, 60, 7, WOOD["hi"])
    rect(cw, 8, 10, 32, 16, OAK["hi"])  # Plank being worked
    rect(cw, 38, 10, 46, 15, IRON["hi"]); rect(cw, 50, 9, 56, 18, IRON["base"])  # Vise & plane
    cw = add_outline(cw, OUTLINE); sheet.paste(cw, (10 * T, 3 * T), cw)

    # Alchemy / Enchanting Table (64x32 at cols 12..13, row 3)
    at = Image.new("RGBA", (64, 32), TRANSP)
    rect(at, 6, 20, 11, 29, WOOD["dark"]); rect(at, 53, 20, 58, 29, WOOD["dark"])
    rect(at, 4, 7, 60, 22, WALNUT["base"]); hline(at, 4, 60, 8, WALNUT["hi"])
    rect(at, 12, 4, 22, 15, CRYSTAL_T["hi"]); fill_ellipse(at, 17, 13, 5, 4, CRYSTAL_T["base"])  # Alembic
    rect(at, 28, 10, 42, 18, PURPLE_CLOTH["hi"]); hline(at, 30, 40, 14, GOLD["hi"])              # Grimoire
    rect(at, 47, 8, 51, 16, CRYSTAL_V["hi"]); rect(at, 52, 10, 56, 16, RED_CLOTH["hi"])
    at = add_outline(at, OUTLINE); sheet.paste(at, (12 * T, 3 * T), at)

    # Stacked Metal Ingots (14,3) & Workshop Wall Lantern (15,3)
    ing = new_tile()
    for ix, iy, col in [(6, 19, IRON["hi"]), (15, 19, IRON["base"]), (10, 13, GOLD["hi"]), (18, 13, GOLD["base"])]:
        rect(ing, ix, iy, ix + 10, iy + 6, col)
    ing = add_outline(ing, OUTLINE); paste_tile(sheet, ing, 14, 3)

    wl = new_tile()
    rect(wl, 13, 5, 19, 10, IRON["base"]); rect(wl, 11, 10, 21, 22, IRON["dark"]); rect(wl, 13, 12, 19, 20, FIRE["yellow"])
    wl = add_outline(wl, OUTLINE); paste_tile(sheet, wl, 15, 3)

    # Row 4: Lumber, Supply Clusters, Crates, Sacks, Stool, Banners, Grinding Wheel
    # Stacked Lumber (64x32 at cols 0..1, row 4)
    lm = Image.new("RGBA", (64, 32), TRANSP)
    for ry in (22, 16, 10):
        rect(lm, 6, ry, 58, ry + 6, OAK["base"]); hline(lm, 6, 58, ry + 1, OAK["hi"]); hline(lm, 6, 58, ry + 5, WOOD["dark"])
    lm = add_outline(lm, OUTLINE); sheet.paste(lm, (0 * T, 4 * T), lm)

    # Crates & Barrels Cluster (64x32 at cols 2..3, row 4)
    cb = Image.new("RGBA", (64, 32), TRANSP)
    rect(cb, 5, 11, 25, 29, WOOD["base"]); box_outline(cb, 5, 11, 25, 29, WOOD["hi"])
    rect(cb, 21, 6, 39, 22, OAK["base"]); box_outline(cb, 21, 6, 39, 22, OAK["hi"])
    fill_ellipse(cb, 49, 19, 8, 9, WOOD["base"]); hline(cb, 42, 56, 15, IRON["dark"]); hline(cb, 42, 56, 23, IRON["dark"])
    cb = add_outline(cb, OUTLINE); sheet.paste(cb, (2 * T, 4 * T), cb)

    # Single props cols 4..15, row 4
    singles = [
        lambda o: (rect(o, 6, 8, 26, 28, WOOD["base"]), box_outline(o, 6, 8, 26, 28, WOOD["hi"]), box_outline(o, 9, 11, 23, 25, WOOD["dark"])),
        lambda o: (rect(o, 6, 11, 26, 28, WOOD["base"]), rect(o, 10, 7, 15, 14, CRYSTAL_V["hi"]), rect(o, 17, 9, 22, 14, CRYSTAL_T["hi"])),
        lambda o: (fill_ellipse(o, 16, 20, 9, 8, CREAM_CLOTH["base"]), fill_ellipse(o, 14, 18, 6, 5, CREAM_CLOTH["hi"]), rect(o, 13, 9, 19, 13, CREAM_CLOTH["base"])),
        lambda o: (fill_ellipse(o, 11, 19, 7, 7, CREAM_CLOTH["base"]), fill_ellipse(o, 21, 21, 7, 6, CREAM_CLOTH["hi"])),
        lambda o: (rect(o, 9, 13, 23, 27, IRON["base"]), fill_ellipse(o, 16, 13, 7, 3, VOID_BG), rect(o, 12, 11, 20, 14, STONE["dark"])),
        lambda o: (rect(o, 10, 18, 13, 29, WOOD["dark"]), rect(o, 19, 18, 22, 29, WOOD["dark"]), fill_ellipse(o, 16, 15, 7, 4, PURPLE_CLOTH["base"])),
        lambda o: (rect(o, 7, 4, 25, 7, GOLD["hi"]), rect(o, 9, 7, 23, 27, TEAL_CLOTH["base"]), rect(o, 13, 12, 19, 20, CRYSTAL_T["hi"])),
        lambda o: (rect(o, 7, 4, 25, 7, GOLD["hi"]), rect(o, 9, 7, 23, 27, PURPLE_CLOTH["base"]), rect(o, 13, 12, 19, 20, CRYSTAL_V["hi"])),
        lambda o: (rect(o, 7, 6, 25, 26, BLUE_CLOTH["base"]), box_outline(o, 9, 8, 23, 24, CREAM_CLOTH["hi"]), hline(o, 11, 21, 14, CREAM_CLOTH["hi"])),
        lambda o: (rect(o, 6, 6, 26, 26, WOOD["base"]), rect(o, 8, 8, 24, 24, PURPLE_CLOTH["dark"]), rect(o, 10, 11, 14, 15, CRYSTAL_V["hi"]), rect(o, 17, 11, 21, 15, CRYSTAL_T["hi"]), rect(o, 13, 17, 18, 21, CRYSTAL_A["hi"])),
        lambda o: (rect(o, 8, 18, 24, 28, WOOD["base"]), fill_ellipse(o, 16, 14, 8, 8, STONE["base"]), fill_ellipse(o, 15, 13, 5, 5, STONE["hi"]), fill_ellipse(o, 16, 14, 2, 2, IRON["dark"])),
        lambda o: (vline(o, 11, 4, 22, WOOD["hi"]), rect(o, 8, 20, 15, 29, GOLD["base"]), rect(o, 18, 20, 27, 28, IRON["hi"])),
    ]
    for i, fn in enumerate(singles):
        o = new_tile()
        fn(o)
        o = add_outline(o, OUTLINE)
        paste_tile(sheet, o, 4 + i, 4)

    sheet = enforce_hard_alpha(sheet)
    out_path = "/workspace/qualia_out/tilesets/fantasy_indoors/final/indoor_shop_workshop.png"
    sheet.save(out_path)
    print("Saved", out_path, sheet.size)
    bg = Image.new("RGBA", sheet.size, (34, 38, 48, 255))
    bg.paste(sheet, (0, 0), sheet)
    bg.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("/tmp/test_indoor_shop_workshop_2x.png")

if __name__ == "__main__":
    build_shop_workshop_sheet()
