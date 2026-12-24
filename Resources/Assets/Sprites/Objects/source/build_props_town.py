"""Generate final/town_props.png (512x256, 16x8 tiles of 32x32)."""
import math
from PIL import Image
from palette import (
    T, OUTLINE, TRANSP,
    LEAF, PINE, WOOD, TIMBER, STONE, COBBLE, WATER, ROOF_RED, ROOF_BLUE,
    WINDOW_LIT, WINDOW_DARK, GOLD, IRON, CRYSTAL_V, CRYSTAL_T,
    RED_CLOTH, TEAL_CLOTH, PURPLE_CLOTH, CREAM_CLOTH, GRASS,
    h2, new_tile, px, rect, hline, vline, box_outline, fill_ellipse,
    add_outline, enforce_hard_alpha, paste_tile, dither_shadow_ellipse
)

# ==============================================================================
# 1. LARGE MULTI-TILE TREES & LANDMARKS
# ==============================================================================

def make_broadleaf_tree():
    """64x96 (2x3 tiles) lush Magi-Nation-style broadleaf town tree."""
    im = Image.new("RGBA", (64, 96), TRANSP)
    # Crisp dithered ground shadow at base
    dither_shadow_ellipse(im, 32, 86, 22, 7)

    # Sturdy bark trunk & flared roots (x=24..40, y=54..87)
    trunk = Image.new("RGBA", (64, 96), TRANSP)
    for y in range(52, 87):
        w = 7 + (max(0, y - 75) * 6 // 12)
        for x in range(32 - w, 32 + w):
            if x < 32 - w + 3:
                col = WOOD["hi"] if (y // 4) % 2 == 0 else WOOD["base"]
            elif x < 32 + 2:
                col = WOOD["base"] if (x + y) % 5 != 0 else WOOD["mid"]
            else:
                col = WOOD["dark"] if x < 32 + w - 2 else WOOD["deep"]
            px(trunk, x, y, col)
    # Root notch at bottom center
    px(trunk, 31, 86, TRANSP); px(trunk, 32, 86, TRANSP)
    trunk = add_outline(trunk, OUTLINE)
    im.paste(trunk, (0, 0), trunk)

    # Layered leafy canopy (y=4..66) built from structured foliage clusters
    canopy = Image.new("RGBA", (64, 96), TRANSP)
    # Base deep shadow lobes
    lobes_back = [(32, 42, 26, 22), (18, 44, 15, 14), (46, 44, 15, 14), (32, 26, 22, 18)]
    for cx, cy, rx, ry in lobes_back:
        fill_ellipse(canopy, cx, cy, rx, ry, LEAF["deep"])
    # Dark underside clusters
    lobes_dark = [(32, 40, 24, 19), (17, 41, 13, 12), (47, 41, 13, 12), (32, 24, 20, 16)]
    for cx, cy, rx, ry in lobes_dark:
        fill_ellipse(canopy, cx, cy, rx, ry, LEAF["dark"])
    # Mid-tone foliage pillows
    lobes_mid = [
        (32, 33, 21, 16), (17, 37, 12, 10), (46, 36, 12, 10),
        (24, 22, 14, 12), (40, 23, 13, 11), (32, 46, 14, 8),
    ]
    for cx, cy, rx, ry in lobes_mid:
        fill_ellipse(canopy, cx, cy, rx, ry, LEAF["mid"])
    # Bright base foliage tufts
    lobes_base = [
        (23, 20, 11, 9), (39, 21, 10, 8), (16, 34, 9, 7),
        (32, 30, 13, 9), (46, 33, 9, 7), (26, 41, 9, 6), (40, 41, 8, 5),
    ]
    for cx, cy, rx, ry in lobes_base:
        fill_ellipse(canopy, cx, cy, rx, ry, LEAF["base"])
    # Sunlit top-left highlight leaf caps
    lobes_hi = [
        (21, 16, 8, 5), (35, 16, 7, 5), (14, 31, 6, 4),
        (29, 26, 8, 5), (43, 29, 6, 4), (24, 38, 5, 3),
    ]
    for cx, cy, rx, ry in lobes_hi:
        fill_ellipse(canopy, cx, cy, rx, ry, LEAF["hi"])

    # Subtle leaf-notch texture specks on upper clusters
    for (lx, ly) in [(18, 22), (28, 18), (38, 24), (22, 33), (36, 35), (46, 36), (30, 44)]:
        px(canopy, lx, ly, LEAF["dark"])
        px(canopy, lx + 1, ly, LEAF["dark"])
        px(canopy, lx, ly - 1, LEAF["hi"])

    canopy = add_outline(canopy, OUTLINE)
    im.paste(canopy, (0, 0), canopy)
    return im


def make_evergreen_tree():
    """64x96 (2x3 tiles) tiered cypress/pine town tree."""
    im = Image.new("RGBA", (64, 96), TRANSP)
    dither_shadow_ellipse(im, 32, 87, 18, 6)

    # Trunk
    trunk = Image.new("RGBA", (64, 96), TRANSP)
    rect(trunk, 27, 66, 37, 87, WOOD["dark"])
    rect(trunk, 28, 66, 33, 87, WOOD["base"])
    vline(trunk, 28, 66, 86, WOOD["hi"])
    trunk = add_outline(trunk, OUTLINE)
    im.paste(trunk, (0, 0), trunk)

    # 4 tiered pine bough cones (bottom to top)
    tree = Image.new("RGBA", (64, 96), TRANSP)
    tiers = [
        (46, 72, 24),  # y_top, y_bot, half_w_bot
        (30, 56, 20),
        (16, 40, 15),
        (5,  24, 10),
    ]
    for yt, yb, hwb in tiers:
        h = yb - yt
        for y in range(yt, yb):
            frac = (y - yt) / max(1, h - 1)
            hw = int(2 + frac * (hwb - 2))
            # Jagged bough skirt at bottom of tier
            for dx in range(-hw, hw + 1):
                if y >= yb - 4 and abs(dx) % 5 == 2 and y == yb - 1:
                    continue
                x = 32 + dx
                if y >= yb - 3:
                    col = PINE["deep"]
                elif dx < -hw // 3 and y < yb - 5:
                    col = PINE["hi"] if (x + y) % 3 != 0 else PINE["base"]
                elif dx < hw // 4:
                    col = PINE["base"] if (x + y) % 4 != 0 else PINE["mid"]
                else:
                    col = PINE["dark"] if dx > hw // 2 else PINE["mid"]
                px(tree, x, y, col)
    tree = add_outline(tree, OUTLINE)
    im.paste(tree, (0, 0), tree)
    return im


def make_fountain():
    """64x64 (2x2 tiles) sculpted stone town fountain with rippling water & spout."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    dither_shadow_ellipse(im, 32, 54, 28, 9)

    body = Image.new("RGBA", (64, 64), TRANSP)
    # Outer stone basin base (3/4 cylinder)
    fill_ellipse(body, 32, 46, 26, 13, STONE["deep"])
    rect(body, 6, 36, 58, 46, STONE["mid"])
    fill_ellipse(body, 32, 45, 25, 12, STONE["dark"])
    # Vertical stone ribs on basin exterior
    for x in range(10, 56, 8):
        vline(body, x, 38, 52, STONE["deep"])
        vline(body, x + 1, 38, 52, STONE["hi"])
    # Upper stone rim
    fill_ellipse(body, 32, 35, 26, 13, STONE["hi"])
    fill_ellipse(body, 32, 36, 22, 10, STONE["dark"])
    # Water pool inside basin
    fill_ellipse(body, 32, 36, 20, 9, WATER["base"])
    fill_ellipse(body, 32, 37, 17, 7, WATER["mid"])
    # Ripples
    for rx, ry in [(12, 4), (7, 2)]:
        for ang in range(0, 360, 18):
            a = math.radians(ang)
            px(body, int(32 + rx * math.cos(a)), int(37 + ry * math.sin(a)), WATER["foam"])

    # Central stone pillar & upper tier bowl
    rect(body, 28, 18, 36, 38, STONE["base"])
    vline(body, 29, 18, 38, STONE["hi"])
    vline(body, 35, 18, 38, STONE["dark"])
    fill_ellipse(body, 32, 22, 10, 5, STONE["hi"])
    fill_ellipse(body, 32, 22, 8, 3, WATER["base"])
    # Finial spout
    rect(body, 30, 10, 34, 21, STONE["hi"])
    vline(body, 33, 10, 21, STONE["dark"])
    # Sparkling arching water jets!
    for side in (-1, 1):
        for t in range(1, 14):
            wx = 32 + side * t
            wy = int(10 - 3 * math.sin(t * 0.25) + (t * t) * 0.16)
            if wy < 38:
                px(body, wx, wy, WATER["foam"] if t % 2 == 0 else WATER["hi"])
                px(body, wx, wy + 1, WATER["hi"])
    # Splash at top
    px(body, 31, 8, WATER["foam"]); px(body, 32, 7, WATER["foam"]); px(body, 33, 8, WATER["foam"])

    body = add_outline(body, OUTLINE)
    im.paste(body, (0, 0), body)
    return im


def make_wishing_well():
    """64x64 (2x2 tiles) stone wishing well with shingled wooden roof & bucket."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    dither_shadow_ellipse(im, 32, 55, 22, 8)

    well = Image.new("RGBA", (64, 64), TRANSP)
    # Circular stone wall base
    fill_ellipse(well, 32, 50, 19, 9, STONE["dark"])
    rect(well, 13, 35, 51, 50, STONE["mid"])
    for y in range(36, 50, 5):
        hline(well, 14, 50, y, STONE["deep"])
        for x in range(16 + (y % 2) * 4, 50, 8):
            vline(well, x, y, min(50, y + 5), STONE["deep"])
            vline(well, x + 1, y + 1, min(49, y + 4), STONE["hi"])
    fill_ellipse(well, 32, 35, 19, 8, STONE["hi"])
    fill_ellipse(well, 32, 35, 14, 5, WATER["deep"])
    fill_ellipse(well, 32, 36, 11, 3, WATER["base"])

    # Side wooden roof posts
    for px0 in (14, 46):
        rect(well, px0, 18, px0 + 4, 38, WOOD["base"])
        vline(well, px0, 18, 38, WOOD["hi"])
        vline(well, px0 + 3, 18, 38, WOOD["dark"])

    # Crossbar & rope + wooden bucket
    rect(well, 16, 26, 48, 29, WOOD["mid"])
    vline(well, 32, 26, 36, CREAM_CLOTH["base"])
    rect(well, 29, 32, 35, 37, WOOD["hi"])
    hline(well, 29, 35, 33, IRON["dark"])

    # Pitched terracotta shingled mini roof (y=4..22)
    for y in range(4, 22):
        hw = min(24, (y - 4) * 20 // 16 + 7)
        for dx in range(-hw, hw + 1):
            col = ROOF_RED["hi"] if y % 4 == 1 else (ROOF_RED["base"] if y % 4 == 2 else ROOF_RED["mid"])
            if y % 4 == 0:
                col = ROOF_RED["dark"]
            px(well, 32 + dx, y, col)
    hline(well, 8, 56, 21, TIMBER["dark"])
    hline(well, 8, 56, 20, TIMBER["hi"])

    well = add_outline(well, OUTLINE)
    im.paste(well, (0, 0), well)
    return im


def make_market_stall(cloth_pal=RED_CLOTH, goods="produce"):
    """96x64 (3x2 tiles) covered wooden market stall with striped canopy & goods."""
    im = Image.new("RGBA", (96, 64), TRANSP)
    dither_shadow_ellipse(im, 48, 58, 43, 6)

    stall = Image.new("RGBA", (96, 64), TRANSP)
    # Back support posts
    for px0 in (8, 84):
        rect(stall, px0, 22, px0 + 4, 56, WOOD["dark"])
        vline(stall, px0, 22, 56, WOOD["base"])

    # Wooden counter body (x=7..89, y=36..58)
    rect(stall, 7, 36, 89, 58, WOOD["base"])
    for x in range(8, 88, 6):
        vline(stall, x, 38, 58, WOOD["deep"])
        vline(stall, x + 1, 38, 57, WOOD["hi"])
    # Counter top shelf (y=34..39)
    rect(stall, 5, 34, 91, 39, WOOD["hi"])
    hline(stall, 5, 91, 38, WOOD["dark"])

    # Goods displayed on counter (y=26..35)
    if goods == "produce":
        # Basket of red apples (x=14..32)
        rect(stall, 14, 30, 32, 36, WOOD["mid"])
        for ax, ay in [(17, 29), (21, 28), (25, 29), (28, 30), (19, 31), (24, 31)]:
            rect(stall, ax, ay, ax + 3, ay + 3, RED_CLOTH["hi"])
            px(stall, ax, ay, (255, 196, 178, 255))
        # Basket of golden oranges/bread (x=38..56)
        rect(stall, 38, 30, 56, 36, WOOD["mid"])
        for ox, oy in [(41, 29), (45, 28), (49, 29), (52, 30), (43, 31), (48, 31)]:
            rect(stall, ox, oy, ox + 3, oy + 3, GOLD["base"])
            px(stall, ox, oy, GOLD["hi"])
        # Potions & folded cloth bolts (x=62..82)
        for bx, col in [(64, CRYSTAL_T["base"]), (70, CRYSTAL_V["base"]), (76, RED_CLOTH["hi"])]:
            rect(stall, bx, 27, bx + 4, 35, col)
            px(stall, bx + 1, 26, CREAM_CLOTH["hi"])
            px(stall, bx + 1, 29, (255, 255, 255, 255))
    else:
        # Merchant goods: rolled silk bolts, brass lantern, potion jars
        for rx, col in [(14, PURPLE_CLOTH["hi"]), (24, TEAL_CLOTH["hi"]), (34, GOLD["base"])]:
            rect(stall, rx, 27, rx + 8, 35, col)
            hline(stall, rx, rx + 8, 28, CREAM_CLOTH["hi"])
        # Gem chest (x=48..64)
        rect(stall, 48, 28, 64, 36, WOOD["dark"])
        rect(stall, 49, 29, 63, 35, GOLD["base"])
        px(stall, 55, 31, CRYSTAL_V["hi"]); px(stall, 58, 31, CRYSTAL_T["hi"])
        # Potion flasks (x=70..84)
        for bx, col in [(70, CRYSTAL_V["hi"]), (76, CRYSTAL_T["hi"])]:
            rect(stall, bx, 28, bx + 4, 35, col)

    # Front support poles
    for px0 in (6, 86):
        rect(stall, px0, 18, px0 + 4, 58, WOOD["base"])
        vline(stall, px0, 18, 58, WOOD["hi"])

    # Sloped striped canopy (x=4..92, y=6..24)
    for y in range(6, 24):
        for x in range(4, 92):
            stripe = ((x // 6) % 2 == 0)
            p = cloth_pal if stripe else CREAM_CLOTH
            col = p["hi"] if y < 10 else (p["base"] if y < 19 else p["dark"])
            px(stall, x, y, col)
    # Scalloped valance
    for x in range(4, 92):
        sc = 26 if (x % 6) in (1, 2, 3, 4) else 24
        p = cloth_pal if ((x // 6) % 2 == 0) else CREAM_CLOTH
        for y in range(23, sc):
            px(stall, x, y, p["dark"])

    stall = add_outline(stall, OUTLINE)
    im.paste(stall, (0, 0), stall)
    return im


def make_crystal_workbench():
    """64x64 (2x2 tiles) Gemsmith crystal workbench + glowing violet/teal crystal cluster!"""
    im = Image.new("RGBA", (64, 64), TRANSP)
    dither_shadow_ellipse(im, 32, 56, 26, 7)

    obj = Image.new("RGBA", (64, 64), TRANSP)
    # Heavy timber workbench (x=6..42, y=28..56)
    rect(obj, 8, 36, 13, 56, WOOD["dark"]); vline(obj, 9, 36, 56, WOOD["base"])
    rect(obj, 35, 36, 40, 56, WOOD["dark"]); vline(obj, 36, 36, 56, WOOD["base"])
    rect(obj, 12, 46, 36, 50, WOOD["mid"])  # Lower shelf
    rect(obj, 6, 28, 42, 37, WOOD["base"])
    rect(obj, 5, 26, 43, 31, WOOD["hi"])
    hline(obj, 6, 42, 31, WOOD["dark"])

    # Jeweler's mini anvil on left of bench
    rect(obj, 10, 21, 21, 26, IRON["base"])
    rect(obj, 8, 22, 23, 24, IRON["hi"])
    rect(obj, 13, 25, 18, 27, IRON["dark"])

    # Velvet gem tray on right of bench
    rect(obj, 25, 22, 39, 28, PURPLE_CLOTH["dark"])
    rect(obj, 26, 23, 38, 27, PURPLE_CLOTH["base"])
    rect(obj, 28, 24, 30, 26, CRYSTAL_V["hi"])
    rect(obj, 32, 24, 34, 26, CRYSTAL_T["hi"])
    rect(obj, 35, 24, 37, 26, GOLD["hi"])

    # Tall glowing Qualia crystal cluster sprouting beside bench (x=40..60, y=10..56)
    # Rocky base
    fill_ellipse(obj, 49, 51, 10, 6, STONE["dark"])
    fill_ellipse(obj, 48, 49, 8, 4, STONE["base"])
    # Main violet crystal spire
    for y in range(12, 50):
        hw = min(6, (y - 12) // 3 + 1) if y < 28 else 6
        for dx in range(-hw, hw + 1):
            col = CRYSTAL_V["hi"] if dx < -1 else (CRYSTAL_V["base"] if dx <= 2 else CRYSTAL_V["mid"])
            if y < 18 and dx == 0: col = (255, 240, 255, 255)
            px(obj, 49 + dx, y, col)
    # Side teal crystal spire (right)
    for y in range(24, 51):
        hw = min(4, (y - 24) // 3 + 1) if y < 34 else 4
        for dx in range(-hw, hw + 1):
            col = CRYSTAL_T["hi"] if dx < 0 else (CRYSTAL_T["base"] if dx <= 1 else CRYSTAL_T["mid"])
            px(obj, 55 + dx, y, col)
    # Smaller front violet shard (left)
    for y in range(32, 52):
        hw = min(3, (y - 32) // 3 + 1) if y < 40 else 3
        for dx in range(-hw, hw + 1):
            col = CRYSTAL_V["hi"] if dx < 0 else CRYSTAL_V["base"]
            px(obj, 42 + dx, y, col)

    obj = add_outline(obj, OUTLINE)
    im.paste(obj, (0, 0), obj)
    return im


def make_notice_board():
    """64x64 (2x2 tiles) town wooden notice board with shingled roof & pinned quests."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    dither_shadow_ellipse(im, 32, 57, 24, 5)

    nb = Image.new("RGBA", (64, 64), TRANSP)
    # Support legs
    for lx in (12, 48):
        rect(nb, lx, 16, lx + 4, 57, WOOD["dark"])
        vline(nb, lx, 16, 57, WOOD["hi"])
    # Cork/plank board (x=10..54, y=18..44)
    rect(nb, 10, 18, 54, 44, TIMBER["base"])
    rect(nb, 12, 20, 52, 42, WOOD["mid"])
    # Pinned parchment quest notices!
    notices = [(15, 22, 10, 11), (27, 23, 11, 13), (40, 22, 9, 10), (16, 34, 9, 7), (41, 33, 9, 8)]
    for nx, ny, nw, nh in notices:
        rect(nb, nx, ny, nx + nw, ny + nh, CREAM_CLOTH["hi"])
        hline(nb, nx + 1, nx + nw - 1, ny + 3, WOOD["dark"])
        hline(nb, nx + 1, nx + nw - 2, ny + 5, WOOD["mid"])
        if nh > 8:
            hline(nb, nx + 1, nx + nw - 2, ny + 7, WOOD["mid"])
        px(nb, nx + nw // 2, ny + 1, RED_CLOTH["hi"])  # Red pin/wax seal!

    # Mini pitched wooden/slate roof over board (y=6..18)
    for y in range(6, 18):
        hw = min(28, (y - 6) * 18 // 10 + 14)
        for dx in range(-hw, hw + 1):
            col = ROOF_BLUE["hi"] if y % 3 == 0 else (ROOF_BLUE["base"] if y % 3 == 1 else ROOF_BLUE["mid"])
            px(nb, 32 + dx, y, col)
    hline(nb, 4, 60, 17, TIMBER["dark"])

    nb = add_outline(nb, OUTLINE)
    im.paste(nb, (0, 0), nb)
    return im


def make_crystal_monument():
    """64x64 (2x2 tiles) town courtyard stone pedestal with Qualia crystal obelisk."""
    im = Image.new("RGBA", (64, 64), TRANSP)
    dither_shadow_ellipse(im, 32, 56, 20, 6)

    mon = Image.new("RGBA", (64, 64), TRANSP)
    # Stepped stone plinth
    rect(mon, 14, 48, 50, 56, STONE["mid"]); hline(mon, 14, 50, 48, STONE["hi"])
    rect(mon, 18, 40, 46, 48, STONE["base"]); hline(mon, 18, 46, 40, STONE["hi"])
    rect(mon, 22, 30, 42, 40, STONE["hi"]); vline(mon, 40, 30, 40, STONE["dark"])
    # Glowing crystal obelisk mounted on pedestal
    for y in range(6, 30):
        hw = min(7, (y - 6) // 2 + 1) if y < 18 else max(3, 7 - (y - 18) // 3)
        for dx in range(-hw, hw + 1):
            col = CRYSTAL_T["hi"] if dx < -1 else (CRYSTAL_T["base"] if dx <= 2 else CRYSTAL_T["mid"])
            px(mon, 32 + dx, y, col)
    mon = add_outline(mon, OUTLINE)
    im.paste(mon, (0, 0), mon)
    return im


def make_lamp_post(lit=True):
    """32x64 (1x2 tiles) wrought-iron street lamp post."""
    im = Image.new("RGBA", (32, 64), TRANSP)
    dither_shadow_ellipse(im, 16, 59, 7, 3)

    lp = Image.new("RGBA", (32, 64), TRANSP)
    # Base plinth
    rect(lp, 11, 52, 21, 59, IRON["dark"])
    rect(lp, 12, 53, 18, 58, IRON["base"])
    rect(lp, 13, 47, 19, 53, IRON["base"])
    # Pole
    rect(lp, 14, 18, 18, 48, IRON["dark"])
    vline(lp, 15, 18, 48, IRON["hi"])
    # Decorative iron scroll crossbar
    rect(lp, 10, 22, 22, 24, IRON["base"])
    # Lantern housing
    rect(lp, 10, 8, 22, 11, IRON["dark"]); hline(lp, 11, 21, 9, IRON["hi"])
    rect(lp, 13, 5, 19, 8, IRON["base"])
    rect(lp, 11, 11, 21, 20, IRON["dark"])
    if lit:
        rect(lp, 12, 12, 20, 19, WINDOW_LIT["base"])
        rect(lp, 13, 12, 18, 17, WINDOW_LIT["hi"])
    else:
        rect(lp, 12, 12, 20, 19, WINDOW_DARK["base"])
        rect(lp, 13, 12, 16, 15, WINDOW_DARK["hi"])
    lp = add_outline(lp, OUTLINE)
    im.paste(lp, (0, 0), lp)
    return im


# ==============================================================================
# 2. MODULAR FENCES, STONE WALLS & HEDGES (32x32)
# ==============================================================================

def make_wood_fence(kind):
    im = new_tile()
    f = new_tile()
    def post(x, y0=8, y1=28):
        rect(f, x, y0, x + 6, y1, WOOD["base"])
        vline(f, x, y0, y1, WOOD["hi"])
        vline(f, x + 5, y0, y1, WOOD["dark"])
        hline(f, x, x + 6, y0, WOOD["hi"])

    def hrail(x0, x1):
        rect(f, x0, 13, x1, 17, WOOD["base"]); hline(f, x0, x1, 13, WOOD["hi"])
        rect(f, x0, 21, x1, 25, WOOD["base"]); hline(f, x0, x1, 21, WOOD["hi"])

    def vrail(y0, y1):
        rect(f, 13, y0, 19, y1, WOOD["base"]); vline(f, 14, y0, y1, WOOD["hi"])

    if kind == "post":
        post(13, 8, 28)
    elif kind == "HL":
        hrail(13, 32); post(10, 8, 28)
    elif kind == "HM":
        hrail(0, 32); post(13, 9, 28)
    elif kind == "HR":
        hrail(0, 19); post(16, 8, 28)
    elif kind == "VT":
        vrail(10, 32); post(13, 8, 18)
    elif kind == "VM":
        vrail(0, 32); post(13, 10, 22)
    elif kind == "VB":
        vrail(0, 24); post(13, 12, 28)
    elif kind == "TL":
        hrail(14, 32); vrail(14, 32); post(13, 8, 28)
    elif kind == "TR":
        hrail(0, 18); vrail(14, 32); post(13, 8, 28)
    elif kind == "BL":
        hrail(14, 32); vrail(0, 24); post(13, 8, 28)
    elif kind == "BR":
        hrail(0, 18); vrail(0, 24); post(13, 8, 28)
    elif kind == "gate_closed":
        hrail(2, 30)
        for px0 in (4, 10, 18, 24):
            rect(f, px0, 10, px0 + 4, 27, WOOD["hi"])
        rect(f, 14, 16, 18, 19, IRON["dark"])
    elif kind == "gate_open":
        post(2, 8, 28); post(24, 8, 28)
    f = add_outline(f, OUTLINE)
    im.paste(f, (0, 0), f)
    return im


def make_stone_wall_prop(kind):
    im = new_tile()
    w = new_tile()
    def wall_h(x0, x1):
        rect(w, x0, 11, x1, 27, STONE["base"])
        hline(w, x0, x1, 11, STONE["hi"]); hline(w, x0, x1, 12, STONE["hi"])
        hline(w, x0, x1, 19, STONE["deep"])
        hline(w, x0, x1, 26, STONE["dark"])
        for bx in range(x0 + 6, x1, 8):
            vline(w, bx, 13, 19, STONE["deep"])
            vline(w, (bx + 4) % 32 if x0 == 0 else min(x1 - 1, bx + 4), 19, 26, STONE["deep"])

    def wall_v(y0, y1):
        rect(w, 10, y0, 22, y1, STONE["base"])
        vline(w, 10, y0, y1, STONE["hi"]); vline(w, 21, y0, y1, STONE["dark"])
        for by in range(y0 + 6, y1, 8):
            hline(w, 10, 22, by, STONE["deep"])

    def pillar():
        rect(w, 9, 6, 23, 28, STONE["base"])
        rect(w, 8, 5, 24, 10, STONE["hi"])
        vline(w, 22, 10, 28, STONE["dark"])

    if kind == "pillar":
        pillar()
    elif kind == "HL":
        wall_h(10, 32); pillar()
    elif kind == "HM":
        wall_h(0, 32)
    elif kind == "HR":
        wall_h(0, 22); pillar()
    elif kind == "VT":
        wall_v(10, 32); pillar()
    elif kind == "VM":
        wall_v(0, 32)
    elif kind == "VB":
        wall_v(0, 24); pillar()
    elif kind == "TL":
        wall_h(12, 32); wall_v(12, 32); pillar()
    elif kind == "TR":
        wall_h(0, 20); wall_v(12, 32); pillar()
    elif kind == "BL":
        wall_h(12, 32); wall_v(0, 22); pillar()
    elif kind == "BR":
        wall_h(0, 20); wall_v(0, 22); pillar()
    elif kind == "mossy":
        wall_h(0, 32)
        for mx, my in [(6, 12), (18, 11), (24, 16)]:
            rect(w, mx, my, mx + 5, my + 4, LEAF["base"])
            hline(w, mx, mx + 4, my, LEAF["hi"])
    elif kind == "lantern":
        pillar()
        rect(w, 12, 0, 20, 6, WINDOW_LIT["base"])
        rect(w, 13, 1, 18, 4, WINDOW_LIT["hi"])

    w = add_outline(w, OUTLINE)
    im.paste(w, (0, 0), w)
    return im


def make_hedge(kind):
    im = new_tile()
    h = new_tile()
    def hbox(x0, y0, x1, y1):
        rect(h, x0, y0, x1, y1, LEAF["base"])
        rect(h, x0, y0, x1, y0 + 5, LEAF["hi"])
        rect(h, x0, y1 - 5, x1, y1, LEAF["dark"])
        for y in range(y0 + 1, y1 - 1):
            for x in range(x0 + 1, x1 - 1):
                r = h2(x, y, 55)
                if r > 0.85: px(h, x, y, LEAF["hi"])
                elif r < 0.15: px(h, x, y, LEAF["mid"])

    if kind == "single":
        fill_ellipse(h, 16, 17, 12, 11, LEAF["dark"])
        fill_ellipse(h, 16, 15, 11, 9, LEAF["base"])
        fill_ellipse(h, 14, 12, 8, 6, LEAF["hi"])
    elif kind == "HL": hbox(6, 7, 32, 27)
    elif kind == "HM": hbox(0, 7, 32, 27)
    elif kind == "HR": hbox(0, 7, 26, 27)
    elif kind == "VT": hbox(6, 6, 26, 32)
    elif kind == "VM": hbox(6, 0, 26, 32)
    elif kind == "VB": hbox(6, 0, 26, 27)
    elif kind == "TL": hbox(6, 7, 32, 27); hbox(6, 7, 26, 32)
    elif kind == "TR": hbox(0, 7, 26, 27); hbox(6, 7, 26, 32)
    elif kind == "BL": hbox(6, 7, 32, 27); hbox(6, 0, 26, 27)
    elif kind == "BR": hbox(0, 7, 26, 27); hbox(6, 0, 26, 27)
    h = add_outline(h, OUTLINE)
    im.paste(h, (0, 0), h)
    return im


# ==============================================================================
# 3. SMALL & MEDIUM TOWN PROPS
# ==============================================================================

def make_small_prop(kind):
    im = new_tile()
    o = new_tile()
    if kind == "signpost":
        rect(o, 14, 14, 18, 29, WOOD["dark"]); vline(o, 15, 14, 29, WOOD["hi"])
        rect(o, 6, 6, 26, 17, WOOD["base"]); box_outline(o, 6, 6, 26, 17, WOOD["hi"])
        hline(o, 9, 23, 10, WOOD["deep"]); hline(o, 9, 20, 13, WOOD["deep"])
    elif kind == "barrel":
        fill_ellipse(o, 16, 18, 8, 10, WOOD["base"])
        vline(o, 12, 9, 27, WOOD["hi"]); vline(o, 20, 9, 27, WOOD["dark"])
        hline(o, 9, 23, 13, IRON["dark"]); hline(o, 9, 23, 22, IRON["dark"])
        fill_ellipse(o, 16, 10, 7, 3, WOOD["hi"])
    elif kind == "barrels2":
        for cx, cy in [(11, 16), (21, 20)]:
            fill_ellipse(o, cx, cy, 6, 8, WOOD["base"])
            hline(o, cx - 5, cx + 6, cy - 3, IRON["dark"]); hline(o, cx - 5, cx + 6, cy + 3, IRON["dark"])
            fill_ellipse(o, cx, cy - 6, 5, 2, WOOD["hi"])
    elif kind == "crate":
        rect(o, 6, 8, 26, 28, WOOD["base"])
        box_outline(o, 6, 8, 26, 28, WOOD["hi"])
        box_outline(o, 9, 11, 23, 25, WOOD["dark"])
        for k in range(10, 22): px(o, k, k + 2, WOOD["hi"]); px(o, k, k + 3, WOOD["dark"])
    elif kind == "crate_apples":
        rect(o, 5, 11, 27, 28, WOOD["base"])
        box_outline(o, 5, 11, 27, 28, WOOD["hi"])
        for ax, ay in [(8, 9), (13, 8), (18, 9), (21, 10), (11, 12), (16, 12)]:
            rect(o, ax, ay, ax + 4, ay + 4, RED_CLOTH["hi"])
            px(o, ax + 1, ay + 1, (255, 205, 190, 255))
    elif kind == "sack":
        fill_ellipse(o, 16, 21, 9, 8, CREAM_CLOTH["base"])
        fill_ellipse(o, 14, 19, 6, 5, CREAM_CLOTH["hi"])
        rect(o, 13, 10, 19, 14, CREAM_CLOTH["base"])
        hline(o, 12, 20, 13, WOOD["dark"])
    elif kind == "boulder":
        fill_ellipse(o, 16, 20, 10, 7, STONE["dark"])
        fill_ellipse(o, 15, 18, 9, 6, STONE["base"])
        fill_ellipse(o, 13, 16, 6, 3, STONE["hi"])
    elif kind == "moss_rock":
        fill_ellipse(o, 16, 20, 10, 7, STONE["dark"])
        fill_ellipse(o, 15, 18, 9, 6, STONE["base"])
        fill_ellipse(o, 13, 15, 6, 3, LEAF["base"])
        fill_ellipse(o, 12, 14, 4, 2, LEAF["hi"])
    elif kind == "bush":
        fill_ellipse(o, 16, 20, 11, 8, LEAF["dark"])
        fill_ellipse(o, 16, 18, 10, 7, LEAF["base"])
        fill_ellipse(o, 13, 15, 6, 4, LEAF["hi"])
    elif kind == "flower_bush":
        fill_ellipse(o, 16, 20, 11, 8, LEAF["dark"])
        fill_ellipse(o, 16, 18, 10, 7, LEAF["base"])
        fill_ellipse(o, 13, 15, 6, 4, LEAF["hi"])
        for fx, fy, fc in [(11, 16, (248, 110, 126, 255)), (18, 14, (255, 224, 92, 255)), (21, 19, (248, 110, 126, 255)), (14, 21, (255, 250, 230, 255))]:
            rect(o, fx, fy, fx + 2, fy + 2, fc)
    elif kind == "stump":
        rect(o, 9, 16, 23, 27, WOOD["dark"])
        rect(o, 10, 16, 19, 27, WOOD["base"])
        fill_ellipse(o, 16, 16, 7, 4, WOOD["hi"])
        fill_ellipse(o, 16, 16, 4, 2, WOOD["mid"])
    elif kind == "wild_crystal":
        fill_ellipse(o, 16, 26, 8, 3, STONE["dark"])
        for y in range(7, 26):
            hw = min(4, (y - 7) // 3 + 1) if y < 18 else 4
            for dx in range(-hw, hw + 1):
                px(o, 16 + dx, y, CRYSTAL_V["hi"] if dx < 0 else CRYSTAL_V["base"])
        for y in range(14, 26):
            hw = min(3, (y - 14) // 3 + 1) if y < 20 else 3
            for dx in range(-hw, hw + 1):
                px(o, 21 + dx, y, CRYSTAL_T["hi"] if dx < 0 else CRYSTAL_T["base"])
    o = add_outline(o, OUTLINE)
    im.paste(o, (0, 0), o)
    return im


def build_props_sheet():
    cols, rows = 16, 8
    sheet = Image.new("RGBA", (cols * T, rows * T), TRANSP)

    # Rows 0-2: Large trees & landmarks
    t1 = make_broadleaf_tree(); sheet.paste(t1, (0 * T, 0 * T), t1)
    t2 = make_evergreen_tree(); sheet.paste(t2, (2 * T, 0 * T), t2)
    fn = make_fountain();       sheet.paste(fn, (4 * T, 0 * T), fn)
    wl = make_wishing_well();   sheet.paste(wl, (6 * T, 0 * T), wl)
    ms = make_market_stall(RED_CLOTH, "produce"); sheet.paste(ms, (8 * T, 0 * T), ms)
    cw = make_crystal_workbench(); sheet.paste(cw, (11 * T, 0 * T), cw)
    nb = make_notice_board();   sheet.paste(nb, (13 * T, 0 * T), nb)
    lp = make_lamp_post(True);  sheet.paste(lp, (15 * T, 0 * T), lp)

    # Row 2, cols 4..15: 12 small 32x32 props
    smalls = ["signpost", "barrel", "barrels2", "crate", "crate_apples", "sack",
              "boulder", "moss_rock", "bush", "flower_bush", "stump", "wild_crystal"]
    for i, sk in enumerate(smalls):
        paste_tile(sheet, make_small_prop(sk), 4 + i, 2)

    # Row 3: Wooden Picket/Rail Fence (13 tiles)
    fence_kinds = ["post", "HL", "HM", "HR", "VT", "VM", "VB", "TL", "TR", "BL", "BR", "gate_closed", "gate_open"]
    for i, fk in enumerate(fence_kinds):
        paste_tile(sheet, make_wood_fence(fk), i, 3)

    # Row 4: Low Town Stone Wall (13 tiles)
    wall_kinds = ["pillar", "HL", "HM", "HR", "VT", "VM", "VB", "TL", "TR", "BL", "BR", "mossy", "lantern"]
    for i, wk in enumerate(wall_kinds):
        paste_tile(sheet, make_stone_wall_prop(wk), i, 4)

    # Row 5: Trimmed Hedge (11 tiles) + Flowerbeds (1 + 2 tiles) + Wooden Bench (2 tiles)
    hedge_kinds = ["single", "HL", "HM", "HR", "VT", "VM", "VB", "TL", "TR", "BL", "BR"]
    for i, hk in enumerate(hedge_kinds):
        paste_tile(sheet, make_hedge(hk), i, 5)

    # Single flowerbed (col 11, row 5)
    fb1 = new_tile()
    rect(fb1, 4, 12, 28, 27, WOOD["base"]); box_outline(fb1, 4, 12, 28, 27, WOOD["hi"])
    rect(fb1, 6, 14, 26, 25, (92, 62, 42, 255))
    for fx, fy, fc in [(9, 16, RED_CLOTH["hi"]), (15, 15, GOLD["hi"]), (21, 16, CRYSTAL_T["hi"]), (12, 20, GOLD["hi"]), (19, 20, RED_CLOTH["hi"])]:
        rect(fb1, fx - 1, fy + 1, fx + 3, fy + 3, LEAF["base"])
        rect(fb1, fx, fy, fx + 2, fy + 2, fc)
    fb1 = add_outline(fb1, OUTLINE)
    paste_tile(sheet, fb1, 11, 5)

    # Wide flowerbed (64x32 at cols 12..13, row 5)
    fb2 = Image.new("RGBA", (64, 32), TRANSP)
    rect(fb2, 4, 11, 60, 27, STONE["base"]); box_outline(fb2, 4, 11, 60, 27, STONE["hi"])
    rect(fb2, 6, 13, 58, 25, (92, 62, 42, 255))
    for i, fx in enumerate(range(9, 55, 6)):
        fc = [RED_CLOTH["hi"], GOLD["hi"], (132, 188, 252, 255), CRYSTAL_V["hi"]][i % 4]
        rect(fb2, fx - 1, 16, fx + 4, 22, LEAF["base"])
        rect(fb2, fx, 14 + (i % 2) * 2, fx + 3, 17 + (i % 2) * 2, fc)
    fb2 = add_outline(fb2, OUTLINE)
    sheet.paste(fb2, (12 * T, 5 * T), fb2)

    # Wooden Bench (64x32 at cols 14..15, row 5)
    bn = Image.new("RGBA", (64, 32), TRANSP)
    rect(bn, 8, 21, 13, 29, WOOD["dark"]); rect(bn, 51, 21, 56, 29, WOOD["dark"])
    rect(bn, 6, 8, 58, 16, WOOD["base"]); hline(bn, 6, 58, 8, WOOD["hi"]); hline(bn, 6, 58, 12, WOOD["deep"])
    rect(bn, 5, 17, 59, 23, WOOD["hi"]); hline(bn, 5, 59, 20, WOOD["base"]); hline(bn, 5, 59, 22, WOOD["dark"])
    bn = add_outline(bn, OUTLINE)
    sheet.paste(bn, (14 * T, 5 * T), bn)

    # Rows 6-7: Extra multi-tile town features
    # Large boulder formation (64x32 at cols 0..1, row 6)
    bf = Image.new("RGBA", (64, 32), TRANSP)
    fill_ellipse(bf, 22, 20, 16, 10, STONE["dark"]); fill_ellipse(bf, 20, 18, 14, 8, STONE["base"]); fill_ellipse(bf, 17, 15, 9, 4, STONE["hi"])
    fill_ellipse(bf, 44, 22, 13, 8, STONE["dark"]); fill_ellipse(bf, 43, 20, 11, 6, STONE["mid"]); fill_ellipse(bf, 40, 18, 7, 3, STONE["hi"])
    bf = add_outline(bf, OUTLINE)
    sheet.paste(bf, (0 * T, 6 * T), bf)

    # Wooden handcart (64x32 at cols 2..3, row 6)
    ct = Image.new("RGBA", (64, 32), TRANSP)
    rect(ct, 6, 17, 20, 20, WOOD["hi"])  # Handles
    rect(ct, 18, 8, 54, 23, WOOD["base"]); box_outline(ct, 18, 8, 54, 23, WOOD["hi"])
    rect(ct, 21, 10, 35, 18, CREAM_CLOTH["base"])  # Sack in cart
    rect(ct, 38, 11, 50, 19, WOOD["mid"])          # Crate in cart
    fill_ellipse(ct, 36, 24, 7, 7, WOOD["dark"]); fill_ellipse(ct, 36, 24, 5, 5, WOOD["hi"]); fill_ellipse(ct, 36, 24, 2, 2, IRON["dark"])
    ct = add_outline(ct, OUTLINE)
    sheet.paste(ct, (2 * T, 6 * T), ct)

    # Stacked crates & barrels cluster (64x32 at cols 4..5, row 6)
    cc = Image.new("RGBA", (64, 32), TRANSP)
    rect(cc, 6, 12, 26, 29, WOOD["base"]); box_outline(cc, 6, 12, 26, 29, WOOD["hi"])
    rect(cc, 22, 6, 40, 22, WOOD["mid"]); box_outline(cc, 22, 6, 40, 22, WOOD["hi"])
    fill_ellipse(cc, 48, 20, 8, 9, WOOD["base"]); hline(cc, 41, 55, 16, IRON["dark"]); hline(cc, 41, 55, 24, IRON["dark"])
    fill_ellipse(cc, 48, 12, 7, 3, WOOD["hi"])
    cc = add_outline(cc, OUTLINE)
    sheet.paste(cc, (4 * T, 6 * T), cc)

    # Stone courtyard bench (64x32 at cols 6..7, row 6)
    sb = Image.new("RGBA", (64, 32), TRANSP)
    rect(sb, 10, 18, 18, 28, STONE["dark"]); rect(sb, 46, 18, 54, 28, STONE["dark"])
    rect(sb, 6, 12, 58, 20, STONE["hi"]); hline(sb, 6, 58, 18, STONE["mid"]); hline(sb, 6, 58, 19, STONE["dark"])
    sb = add_outline(sb, OUTLINE)
    sheet.paste(sb, (6 * T, 6 * T), sb)

    # Alternate Teal/Gold Market Stall (96x64 at cols 8..10, rows 6..7)
    ms2 = make_market_stall(TEAL_CLOTH, "merchant")
    sheet.paste(ms2, (8 * T, 6 * T), ms2)

    # Crystal Monument Pedestal (64x64 at cols 11..12, rows 6..7)
    cm = make_crystal_monument()
    sheet.paste(cm, (11 * T, 6 * T), cm)

    # Tall Banner Pole (32x64 at col 13, rows 6..7)
    bp = Image.new("RGBA", (32, 64), TRANSP)
    dither_shadow_ellipse(bp, 16, 59, 6, 2)
    bpo = Image.new("RGBA", (32, 64), TRANSP)
    rect(bpo, 14, 6, 18, 59, WOOD["base"]); vline(bpo, 15, 6, 59, WOOD["hi"])
    rect(bpo, 12, 4, 20, 8, GOLD["hi"])
    rect(bpo, 18, 9, 29, 34, TEAL_CLOTH["base"]); hline(bpo, 18, 29, 10, TEAL_CLOTH["hi"])
    rect(bpo, 21, 16, 26, 22, GOLD["hi"])
    bpo = add_outline(bpo, OUTLINE)
    bp.paste(bpo, (0, 0), bpo)
    sheet.paste(bp, (13 * T, 6 * T), bp)

    # Unlit Daytime Lamp Post (32x64 at col 14, rows 6..7)
    lp2 = make_lamp_post(False)
    sheet.paste(lp2, (14 * T, 6 * T), lp2)

    # Tall Directional Signpost (32x64 at col 15, rows 6..7)
    ts = Image.new("RGBA", (32, 64), TRANSP)
    dither_shadow_ellipse(ts, 16, 59, 6, 2)
    tso = Image.new("RGBA", (32, 64), TRANSP)
    rect(tso, 14, 10, 18, 59, WOOD["dark"]); vline(tso, 15, 10, 59, WOOD["hi"])
    rect(tso, 5, 14, 25, 21, WOOD["hi"]); px(tso, 4, 17, WOOD["hi"])  # Left arrow
    rect(tso, 7, 24, 27, 31, WOOD["base"]); px(tso, 28, 27, WOOD["base"])  # Right arrow
    tso = add_outline(tso, OUTLINE)
    ts.paste(tso, (0, 0), tso)
    sheet.paste(ts, (15 * T, 6 * T), ts)

    sheet = enforce_hard_alpha(sheet)
    out_path = "/workspace/qualia_out/tilesets/fantasy_town/final/town_props.png"
    sheet.save(out_path)
    print("Saved", out_path, sheet.size)

    bg = Image.new("RGBA", sheet.size, (34, 38, 48, 255))
    bg.paste(sheet, (0, 0), sheet)
    bg.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("/tmp/test_props_2x.png")

if __name__ == "__main__":
    build_props_sheet()
