"""Standalone object sprites for Qualia: signs, chests & loot, containers."""
from objlib import *  # noqa


# =====================================================================
# SIGNS
# =====================================================================
def sign_wood():
    o = canvas(32, 32)
    # post
    rect(o, 14, 14, 18, 30, WOOD["base"]); vline(o, 14, 14, 30, WOOD["hi"]); vline(o, 17, 14, 30, WOOD["dark"])
    # board
    rect(o, 4, 5, 28, 18, WOOD["base"])
    hline(o, 4, 28, 5, WOOD["hi"]); vline(o, 4, 5, 18, WOOD["hi"])
    hline(o, 4, 28, 17, WOOD["dark"]); vline(o, 27, 5, 18, WOOD["dark"])
    hline(o, 5, 27, 11, WOOD["mid"])  # plank seam
    # carved text lines
    hline(o, 8, 24, 8, WOOD["deep"]); hline(o, 8, 21, 14, WOOD["deep"])
    # nails
    px(o, 6, 7, IRON["hi"]); px(o, 25, 7, IRON["hi"])
    return finish(o, (16, 29, 7, 2))


def sign_directional():
    o = canvas(32, 32)
    rect(o, 14, 4, 18, 30, WOOD["base"]); vline(o, 14, 4, 30, WOOD["hi"]); vline(o, 17, 4, 30, WOOD["dark"])
    hline(o, 14, 18, 4, WOOD["hi"])
    # right-pointing arrow board (upper)
    rect(o, 8, 6, 25, 13, WOOD["base"])
    poly(o, [(25, 6), (30, 9), (25, 12)], WOOD["base"])
    hline(o, 8, 25, 6, WOOD["hi"]); vline(o, 8, 6, 13, WOOD["hi"])
    hline(o, 8, 25, 12, WOOD["dark"])
    line(o, 25, 6, 29, 9, WOOD["hi"]); line(o, 25, 12, 29, 9, WOOD["dark"])
    hline(o, 11, 23, 9, WOOD["deep"])
    # left-pointing arrow board (lower)
    rect(o, 8, 15, 25, 22, WOOD["mid"])
    poly(o, [(8, 15), (2, 18), (8, 21)], WOOD["mid"])
    hline(o, 8, 25, 15, WOOD["base"]); vline(o, 24, 15, 22, WOOD["dark"])
    hline(o, 8, 25, 21, WOOD["dark"])
    line(o, 7, 15, 3, 18, WOOD["base"]); line(o, 7, 21, 3, 18, WOOD["dark"])
    hline(o, 10, 22, 18, WOOD["deep"])
    return finish(o, (16, 29, 6, 2))


def sign_stone_milepost():
    o = canvas(32, 32)
    # rounded-top stone marker
    rect(o, 10, 9, 22, 30, STONE["base"])
    ellipse(o, 16, 9, 6, 4, STONE["base"])
    # shading
    rect(o, 10, 9, 12, 30, STONE["hi"])
    rect(o, 20, 10, 22, 30, STONE["dark"])
    ellipse(o, 14, 8, 3, 2, STONE["hi"])
    rect(o, 10, 28, 22, 30, STONE["mid"])
    # carved arrow + marks
    hline(o, 13, 18, 15, STONE["deep"]); poly(o, [(18, 13), (20, 15), (18, 17)], STONE["deep"])
    hline(o, 13, 19, 20, STONE["dark"]); hline(o, 13, 17, 23, STONE["dark"])
    # moss at base
    px(o, 11, 27, LEAF["mid"]); px(o, 12, 28, LEAF["base"])
    return finish(o, (16, 29, 8, 2))


def notice_board():
    o = canvas(64, 64)
    for lx in (12, 48):
        rect(o, lx, 16, lx + 4, 60, WOOD["dark"]); vline(o, lx, 16, 60, WOOD["hi"])
    rect(o, 10, 18, 54, 46, TIMBER["base"])
    rect(o, 12, 20, 52, 44, WOOD["mid"])
    hline(o, 12, 52, 32, WOOD["dark"])  # plank seam
    notices = [(15, 22, 10, 9), (27, 22, 11, 9), (40, 22, 9, 9), (16, 34, 9, 8), (28, 34, 10, 8), (41, 34, 9, 8)]
    for nx, ny, nw, nh in notices:
        rect(o, nx, ny, nx + nw, ny + nh, CREAM_CLOTH["hi"])
        hline(o, nx, nx + nw, ny + nh - 1, CREAM_CLOTH["dark"])
        for k, yy in enumerate(range(ny + 3, ny + nh - 1, 2)):
            hline(o, nx + 1, nx + nw - 1 - (k % 2), yy, WOOD["mid"])
        px(o, nx + nw // 2, ny + 1, RED_CLOTH["hi"])
    # slate pitched roof
    for y in range(6, 18):
        hw = min(28, (y - 6) * 18 // 10 + 14)
        for dx in range(-hw, hw + 1):
            col = ROOF_BLUE["hi"] if y % 3 == 0 else (ROOF_BLUE["base"] if y % 3 == 1 else ROOF_BLUE["mid"])
            px(o, 32 + dx, y, col)
    hline(o, 4, 60, 17, TIMBER["dark"])
    return finish(o, (32, 59, 24, 4))


def mailbox():
    o = canvas(32, 32)
    # post
    rect(o, 14, 18, 18, 30, WOOD["dark"]); vline(o, 14, 18, 30, WOOD["base"])
    # box body
    rect(o, 6, 10, 25, 20, WOOD["base"])
    # rounded top
    ellipse(o, 15, 10, 9, 5, WOOD["base"])
    # shading
    for x in range(7, 25):
        if x > 21:
            vline(o, x, 8, 20, WOOD["dark"])
    hline(o, 6, 25, 19, WOOD["dark"])
    # front door face (left end) lighter with seam
    rect(o, 6, 11, 10, 19, WOOD["hi"])
    vline(o, 10, 8, 19, WOOD["mid"])
    px(o, 8, 15, IRON["dark"])
    # roof highlight
    hline(o, 11, 20, 6, WOOD["hi"])
    # red flag
    rect(o, 25, 8, 27, 17, IRON["dark"])
    rect(o, 26, 8, 31, 12, RED_CLOTH["base"]); hline(o, 26, 31, 8, RED_CLOTH["hi"])
    return finish(o, (16, 29, 7, 2))


# =====================================================================
# CHESTS & LOOT
# =====================================================================
CHEST_STYLES = {
    "wood": dict(body=WOOD, lid=WOOD, band=IRON, trim=IRON, lock=GOLD, gem=None, inside=(30, 20, 22, 255)),
    "ornate": dict(body=ROOF_BLUE, lid=ROOF_BLUE, band=GOLD, trim=GOLD, lock=GOLD, gem=RED_CLOTH, inside=(26, 18, 30, 255)),
    "crystal": dict(body=SILVER, lid=PURPLE_CLOTH, band=SILVER, trim=CRYSTAL_V, lock=CRYSTAL_V, gem=CRYSTAL_T, inside=(28, 18, 40, 255)),
}


def _chest_bands_closed(o, st):
    band = st["band"]
    for bx in (8, 22):
        rect(o, bx, 9, bx + 3, 27, band["base"])
        vline(o, bx, 9, 27, band["hi"]); vline(o, bx + 2, 9, 27, band["dark"])
    # lid rim band
    rect(o, 5, 16, 27, 18, st["trim"]["base"] if "base" in st["trim"] else st["trim"]["base"])


def chest(style, opened):
    st = CHEST_STYLES[style]
    body, lid, band = st["body"], st["lid"], st["band"]
    o = canvas(32, 32)
    if not opened:
        # domed lid
        rect(o, 5, 10, 27, 17, lid["base"])
        ellipse(o, 16, 10, 11, 5, lid["base"])
        ellipse(o, 14, 9, 8, 3, lid["hi"])
        for x in range(23, 27):
            vline(o, x, 8, 17, lid["mid"] if "mid" in lid else lid["dark"])
        # body
        rect(o, 5, 17, 27, 28, body["base"])
        vline(o, 5, 17, 28, body["hi"])
        for x in range(23, 27):
            vline(o, x, 17, 28, body["mid"] if "mid" in body else body["dark"])
        hline(o, 5, 27, 27, body["dark"] if "dark" in body else body["mid"])
        # bands
        for bx in (8, 22):
            rect(o, bx, 6, bx + 3, 27, band["base"] if "base" in band else band["base"])
            vline(o, bx, 6, 27, band["hi"]); vline(o, bx + 2, 6, 27, band["dark"] if "dark" in band else band["mid"])
        # lid/body seam trim
        rect(o, 5, 16, 27, 18, st["trim"]["dark"] if "dark" in st["trim"] else st["trim"]["mid"])
        hline(o, 5, 27, 16, st["trim"]["hi"])
        for bx in (8, 22):
            rect(o, bx, 16, bx + 3, 18, band["base"])
        # lock plate
        rect(o, 14, 14, 19, 21, st["lock"]["base"])
        hline(o, 14, 19, 14, st["lock"]["hi"])
        if st["gem"] is not None:
            g = st["gem"]
            rect(o, 15, 16, 18, 19, g["base"]); px(o, 15, 16, g["hi"])
        else:
            px(o, 16, 16, OUTLINE); px(o, 16, 17, OUTLINE); px(o, 16, 18, st["lock"]["dark"])
        # corner caps
        for cx in (5, 25):
            rect(o, cx, 25, cx + 2, 28, band["base"])
    else:
        # open lid standing up behind, showing its lit outer face
        rect(o, 5, 3, 27, 12, lid["base"])
        ellipse(o, 16, 4, 11, 3, lid["base"])
        ellipse(o, 14, 4, 8, 2, lid["hi"])
        hline(o, 7, 25, 6, lid["hi"])
        for x in range(23, 27):
            vline(o, x, 4, 12, lid["mid"] if "mid" in lid else lid["dark"])
        for bx in (8, 22):
            rect(o, bx, 2, bx + 3, 12, band["base"])
            vline(o, bx, 2, 12, band["hi"]); vline(o, bx + 2, 2, 12, band["dark"] if "dark" in band else band["mid"])
        hline(o, 5, 27, 11, st["trim"]["base"])
        # dark interior cavity with the lid's inner shadow at the top
        rect(o, 5, 12, 27, 18, st["inside"])
        hline(o, 6, 26, 12, (16, 10, 18, 255))
        # treasure glint inside
        for gx, gy, gc in [(9, 16, GOLD["dark"]), (10, 15, GOLD["base"]), (12, 16, GOLD["hi"]), (14, 15, GOLD["base"]),
                           (16, 16, GOLD["hi"]), (18, 15, GOLD["base"]), (20, 16, GOLD["hi"]), (22, 15, GOLD["dark"])]:
            px(o, gx, gy, gc)
        hline(o, 9, 22, 17, GOLD["dark"])
        if style == "crystal":
            px(o, 21, 14, CRYSTAL_V["hi"]); px(o, 11, 14, CRYSTAL_T["hi"])
        # front body
        rect(o, 5, 18, 27, 28, body["base"])
        vline(o, 5, 18, 28, body["hi"])
        for x in range(23, 27):
            vline(o, x, 18, 28, body["mid"] if "mid" in body else body["dark"])
        hline(o, 5, 27, 27, body["dark"] if "dark" in body else body["mid"])
        rect(o, 5, 17, 27, 19, st["trim"]["base"])
        hline(o, 5, 27, 17, st["trim"]["hi"])
        for bx in (8, 22):
            rect(o, bx, 17, bx + 3, 27, band["base"])
            vline(o, bx, 17, 27, band["hi"]); vline(o, bx + 2, 17, 27, band["dark"] if "dark" in band else band["mid"])
        # lock hasp hanging on front
        rect(o, 14, 18, 19, 22, st["lock"]["dark"])
        if st["gem"] is not None:
            px(o, 16, 20, st["gem"]["hi"])
        for cx in (5, 25):
            rect(o, cx, 25, cx + 2, 28, band["base"])
    return finish(o, (16, 27, 13, 3))


def loot_pouch():
    o = canvas(32, 32)
    ellipse(o, 16, 21, 9, 7, LEATHER["base"])
    ellipse(o, 13, 20, 5, 4, LEATHER["hi"])
    # right shade
    for y in range(15, 28):
        for x in range(21, 26):
            if o.getpixel((x, y))[3]:
                px(o, x, y, LEATHER["mid"])
    hline(o, 9, 24, 27, LEATHER["dark"])
    # gathered neck
    rect(o, 12, 11, 20, 16, LEATHER["base"]); vline(o, 12, 11, 16, LEATHER["hi"]); vline(o, 19, 11, 16, LEATHER["mid"])
    # flared top
    poly(o, [(10, 8), (22, 8), (20, 12), (12, 12)], LEATHER["hi"])
    hline(o, 10, 22, 8, LEATHER["base"])
    # cord tie
    rect(o, 11, 14, 21, 16, ROPE["base"]); hline(o, 11, 21, 14, ROPE["hi"])
    px(o, 21, 16, ROPE["dark"]); px(o, 22, 17, ROPE["base"])
    return finish(o, (16, 27, 10, 2))


def coin_bag():
    o = canvas(32, 32)
    # gold coins spilling at the mouth behind
    for cx, cy in [(12, 8), (16, 6), (20, 8)]:
        ellipse(o, cx, cy, 3, 2, GOLD["base"]); px(o, cx - 1, cy - 1, GOLD["hi"])
    ellipse(o, 16, 21, 10, 7, CREAM_CLOTH["base"])
    ellipse(o, 13, 20, 6, 4, CREAM_CLOTH["hi"])
    for y in range(15, 28):
        for x in range(22, 27):
            if o.getpixel((x, y))[3]:
                px(o, x, y, CREAM_CLOTH["dark"])
    hline(o, 9, 24, 27, CREAM_CLOTH["dark"])
    # neck
    rect(o, 11, 11, 21, 16, CREAM_CLOTH["base"]); vline(o, 11, 11, 16, CREAM_CLOTH["hi"])
    rect(o, 12, 9, 20, 11, CREAM_CLOTH["dark"])
    # red cord
    rect(o, 10, 14, 22, 16, RED_CLOTH["base"]); hline(o, 10, 22, 14, RED_CLOTH["hi"])
    # coin emblem
    ellipse(o, 16, 22, 3, 3, GOLD["base"]); px(o, 15, 21, GOLD["hi"]); px(o, 17, 23, GOLD["dark"])
    return finish(o, (16, 27, 11, 2))


def key_gold():
    o = canvas(32, 32)
    # diagonal golden key, bow top-left, teeth bottom-right
    # bow ring
    ellipse(o, 10, 10, 6, 6, GOLD["base"])
    ellipse(o, 10, 10, 3, 3, (0, 0, 0, 0))
    # ring highlight
    for x, y in [(7, 6), (6, 7), (6, 8), (8, 5), (9, 5)]:
        if o.getpixel((x, y))[3]:
            px(o, x, y, GOLD["hi"])
    for x, y in [(13, 14), (14, 13), (14, 12)]:
        if o.getpixel((x, y))[3]:
            px(o, x, y, GOLD["dark"])
    # shaft diagonal
    for k in range(0, 13):
        x, y = 13 + k, 13 + k
        px(o, x, y, GOLD["base"]); px(o, x + 1, y, GOLD["hi"]); px(o, x, y + 1, GOLD["dark"])
    # teeth
    for k, ln in [(8, 3), (11, 4)]:
        x, y = 13 + k, 13 + k
        for j in range(1, ln + 1):
            px(o, x - j, y + j, GOLD["base"])
        px(o, x - ln, y + ln, GOLD["dark"])
    return finish(o, None)


def potion(pal):
    o = canvas(32, 32)
    # cork
    rect(o, 14, 4, 18, 8, WOOD["hi"]); vline(o, 17, 4, 8, WOOD["base"]); hline(o, 14, 18, 4, ROPE["hi"])
    # neck
    rect(o, 13, 8, 19, 13, SILVER["base"])
    vline(o, 13, 8, 13, SILVER["hi"])
    # glass bulb
    ellipse(o, 16, 20, 9, 8, pal["mid"])
    ellipse(o, 16, 21, 8, 6, pal["base"])
    ellipse(o, 13, 19, 3, 3, pal["hi"])
    px(o, 12, 17, WHITE)
    # bottom shade
    for y in range(25, 29):
        for x in range(7, 26):
            if o.getpixel((x, y))[3]:
                px(o, x, y, pal["dark"])
    # liquid surface line
    hline(o, 10, 22, 16, pal["hi"])
    return finish(o, (16, 28, 9, 2))


# =====================================================================
# CONTAINERS
# =====================================================================
def pot_clay():
    o = canvas(32, 32)
    # body
    ellipse(o, 16, 19, 10, 9, CLAY["base"])
    ellipse(o, 13, 18, 5, 5, CLAY["hi"])
    for y in range(12, 29):
        for x in range(22, 27):
            if o.getpixel((x, y))[3]:
                px(o, x, y, CLAY["mid"])
    for y in range(25, 29):
        for x in range(6, 27):
            if o.getpixel((x, y))[3]:
                px(o, x, y, CLAY["dark"])
    # neck & rim
    rect(o, 11, 7, 21, 12, CLAY["base"]); vline(o, 12, 7, 12, CLAY["hi"]); vline(o, 19, 7, 12, CLAY["mid"])
    ellipse(o, 16, 7, 6, 2, CLAY["mid"])
    ellipse(o, 16, 7, 4, 1, CLAY["deep"])
    hline(o, 10, 22, 5, CLAY["hi"])
    rect(o, 10, 5, 22, 7, CLAY["hi"]); hline(o, 10, 22, 7, CLAY["mid"])
    # decorative band
    hline(o, 8, 25, 15, CLAY["dark"]); hline(o, 8, 25, 16, CLAY["hi"])
    return finish(o, (16, 27, 11, 2))


def pot_clay_broken():
    o = canvas(32, 32)
    shards = [
        [(5, 27), (7, 20), (10, 22), (12, 18), (13, 27)],
        [(14, 28), (15, 23), (19, 22), (21, 26), (20, 28)],
        [(22, 27), (23, 19), (26, 21), (28, 25), (27, 28)],
        [(9, 17), (11, 14), (14, 16), (12, 18)],
        [(18, 19), (20, 16), (22, 18)],
    ]
    for i, s in enumerate(shards):
        poly(o, s, CLAY["base"] if i % 2 == 0 else CLAY["mid"])
    # rim piece lying flat
    ellipse(o, 16, 20, 3, 1, CLAY["hi"])
    # highlights on shard edges
    for x, y in [(7, 21), (8, 22), (24, 20), (25, 21)]:
        if o.getpixel((x, y))[3]:
            px(o, x, y, CLAY["hi"])
    # small scattered bits
    px(o, 4, 29, CLAY["dark"]); px(o, 29, 29, CLAY["mid"]); px(o, 16, 29, CLAY["dark"])
    return finish(o, (16, 28, 13, 2))


def barrel_wood():
    o = canvas(32, 32)
    # barrel silhouette: bulging middle
    for y in range(6, 29):
        t = (y - 6) / 22
        bulge = int(round(2.5 * math.sin(math.pi * t)))
        x0, x1 = 7 - bulge, 25 + bulge
        for x in range(x0, x1):
            tt = (x - x0) / max(1, x1 - x0 - 1)
            if tt < 0.1: c = WOOD["mid"]
            elif tt < 0.35: c = WOOD["hi"]
            elif tt < 0.7: c = WOOD["base"]
            elif tt < 0.88: c = WOOD["mid"]
            else: c = WOOD["dark"]
            px(o, x, y, c)
    # stave lines
    for sx in (12, 16, 20):
        for y in range(7, 28):
            if o.getpixel((sx, y))[3] and o.getpixel((sx, y)) != WOOD["hi"]:
                px(o, sx, y, WOOD["mid"])
    # top lid
    ellipse(o, 16, 6, 9, 3, WOOD["hi"])
    ellipse(o, 16, 6, 7, 2, WOOD["base"])
    # iron hoops
    for hy in (10, 24):
        for x in range(3, 29):
            if o.getpixel((x, hy))[3]:
                px(o, x, hy, IRON["base"]); px(o, x, hy + 1, IRON["dark"])
                if x < 13 and x > 7:
                    px(o, x, hy, IRON["hi"])
    hline(o, 6, 26, 28, WOOD["deep"])
    return finish(o, (16, 28, 12, 2))


def barrel_wood_broken():
    o = canvas(32, 32)
    # collapsed staves
    staves = [
        [(4, 28), (6, 22), (15, 20), (16, 24), (6, 28)],
        [(9, 21), (12, 15), (20, 17), (18, 22)],
        [(17, 27), (19, 21), (28, 23), (27, 28)],
        [(21, 19), (24, 14), (27, 16), (25, 21)],
    ]
    for i, s in enumerate(staves):
        poly(o, s, WOOD["base"] if i % 2 == 0 else WOOD["mid"])
    # iron hoop ring lying on its side
    ellipse(o, 14, 26, 6, 2, IRON["base"])
    ellipse(o, 14, 26, 4, 1, (0, 0, 0, 0))
    for x, y in [(7, 23), (12, 16), (25, 15)]:
        if o.getpixel((x, y))[3]:
            px(o, x, y, WOOD["hi"])
    # lid piece
    ellipse(o, 24, 27, 3, 1, WOOD["hi"])
    return finish(o, (16, 28, 13, 2))


def crate_wood():
    o = canvas(32, 32)
    rect(o, 5, 7, 27, 28, WOOD["base"])
    # top face (3/4 view)
    rect(o, 5, 7, 27, 11, WOOD["hi"])
    hline(o, 5, 27, 11, WOOD["mid"])
    # frame
    box_outline(o, 5, 7, 27, 28, WOOD["dark"])
    hline(o, 6, 26, 8, WOOD["hi"])
    rect(o, 5, 7, 8, 28, WOOD["mid"]); vline(o, 6, 8, 27, WOOD["hi"])
    rect(o, 24, 7, 27, 28, WOOD["mid"]); vline(o, 26, 8, 27, WOOD["dark"])
    rect(o, 5, 25, 27, 28, WOOD["mid"])
    # diagonal brace
    for k in range(0, 15):
        px(o, 8 + k, 12 + k, WOOD["hi"]); px(o, 9 + k, 12 + k, WOOD["mid"])
    # plank seams
    hline(o, 8, 24, 18, WOOD["mid"])
    # nails
    for nx, ny in [(6, 9), (25, 9), (6, 26), (25, 26)]:
        px(o, nx, ny, IRON["dark"])
    return finish(o, (16, 28, 12, 2))


def crate_wood_broken():
    o = canvas(32, 32)
    # broken crate: collapsed side, planks askew
    poly(o, [(4, 28), (5, 20), (13, 18), (15, 27)], WOOD["base"])
    line(o, 6, 21, 13, 26, WOOD["dark"])
    poly(o, [(16, 28), (17, 22), (28, 20), (28, 27)], WOOD["mid"])
    line(o, 18, 25, 27, 23, WOOD["dark"])
    # plank leaning
    poly(o, [(10, 19), (12, 12), (22, 14), (20, 20)], WOOD["hi"])
    line(o, 12, 16, 20, 18, WOOD["mid"])
    # splinters
    px(o, 7, 17, WOOD["hi"]); px(o, 25, 17, WOOD["base"]); px(o, 3, 29, WOOD["dark"])
    # nails
    px(o, 6, 22, IRON["dark"]); px(o, 26, 22, IRON["dark"])
    return finish(o, (16, 28, 13, 2))


def grain_sack():
    o = canvas(32, 32)
    ellipse(o, 16, 20, 10, 8, CREAM_CLOTH["base"])
    ellipse(o, 13, 19, 6, 5, CREAM_CLOTH["hi"])
    for y in range(13, 29):
        for x in range(22, 27):
            if o.getpixel((x, y))[3]:
                px(o, x, y, CREAM_CLOTH["dark"])
    hline(o, 8, 24, 27, CREAM_CLOTH["dark"])
    # burlap weave specks
    for x, y in [(11, 23), (15, 25), (19, 22), (17, 18), (20, 25)]:
        if o.getpixel((x, y))[3]:
            px(o, x, y, ROPE["dark"])
    # tied neck with floppy ears
    rect(o, 12, 9, 20, 14, CREAM_CLOTH["base"]); vline(o, 12, 9, 14, CREAM_CLOTH["hi"])
    poly(o, [(12, 10), (8, 6), (11, 5), (14, 9)], CREAM_CLOTH["base"])
    poly(o, [(20, 10), (24, 6), (21, 5), (18, 9)], CREAM_CLOTH["dark"])
    rect(o, 11, 12, 21, 14, ROPE["base"]); hline(o, 11, 21, 12, ROPE["hi"])
    # wheat stamp
    vline(o, 16, 18, 24, GOLD["dark"])
    for k in range(3):
        px(o, 15, 19 + k * 2, GOLD["base"]); px(o, 17, 19 + k * 2, GOLD["base"])
    return finish(o, (16, 27, 11, 2))


def pushable_boulder():
    o = canvas(32, 32)
    ellipse(o, 16, 18, 12, 10, STONE["mid"])
    ellipse(o, 15, 17, 11, 9, STONE["base"])
    ellipse(o, 12, 13, 6, 4, STONE["hi"])
    # facets
    poly(o, [(19, 9), (26, 14), (25, 22), (20, 17)], STONE["mid"])
    poly(o, [(8, 22), (15, 25), (24, 24), (22, 27), (10, 27)], STONE["dark"])
    # crack
    line(o, 14, 15, 16, 19, STONE["dark"]); line(o, 16, 19, 15, 22, STONE["dark"])
    px(o, 11, 12, STONE["hi"]); px(o, 10, 13, WHITE)
    return finish(o, (16, 27, 13, 3))


def sign_project_style(kind, notice):
    """32x32 redraw of the project's 16x16 sign_1..sign_8 boards: a board on a short post.
    kind: 'metal' (sign_1/2), 'wood' (sign_3/4), 'slate' (sign_5/6), 'amber' (sign_7/8)."""
    o = canvas(32, 32)
    pals = {
        "metal": dict(base=SILVER["base"], hi=SILVER["hi"], dark=SILVER["mid"], frame=PURPLE_CLOTH),
        "wood": dict(base=WOOD["base"], hi=WOOD["hi"], dark=WOOD["dark"], frame=TIMBER),
        "slate": dict(base=IRON["base"], hi=IRON["hi"], dark=IRON["dark"], frame=WINDOW_DARK),
        "amber": dict(base=WOOD["base"], hi=WOOD["hi"], dark=WOOD["dark"], frame=None),
    }[kind]
    # post
    rect(o, 14, 22, 18, 30, WOOD["dark"]); vline(o, 14, 22, 30, WOOD["base"])
    if kind == "metal":
        rect(o, 14, 22, 18, 30, SILVER["mid"]); vline(o, 14, 22, 30, SILVER["base"])
    # board + frame
    rect(o, 4, 5, 28, 23, pals["base"])
    if kind == "amber":
        rect(o, 4, 5, 28, 9, GOLD["base"]); hline(o, 4, 28, 5, GOLD["hi"]); hline(o, 4, 28, 8, GOLD["dark"])
        box_outline(o, 4, 5, 28, 23, TIMBER["dark"])
    else:
        fr = pals["frame"]
        box_outline(o, 4, 5, 28, 23, fr["dark"] if "dark" in fr else fr["base"])
        hline(o, 5, 27, 6, fr["base"] if "base" in fr else fr["hi"])
    hline(o, 5, 27, 6 if kind != "amber" else 9, pals["hi"])
    vline(o, 26, 7, 22, pals["dark"])
    hline(o, 5, 27, 21, pals["dark"])
    if notice:
        rect(o, 8, 10 if kind != "amber" else 11, 24, 19, CREAM_CLOTH["hi"])
        hline(o, 8, 24, 18, CREAM_CLOTH["dark"])
        hline(o, 10, 22, 13 if kind != "amber" else 14, WOOD["mid"])
        hline(o, 10, 19, 16, WOOD["mid"])
        px(o, 16, 10 if kind != "amber" else 11, RED_CLOTH["base"])
    else:
        yy = 12 if kind != "amber" else 13
        hline(o, 9, 23, yy, pals["dark"]); hline(o, 9, 20, yy + 4, pals["dark"])
    if kind == "metal":
        px(o, 6, 7, SILVER["hi"]); px(o, 25, 20, SILVER["hi"])
    return finish(o, (16, 29, 6, 2))
