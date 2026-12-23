"""Labeled 2x overview previews + sample outdoor wilderness mockup."""
import os
from PIL import Image, ImageDraw, ImageFont
from outdoor_palette import T

ROOT = "/workspace/qualia_out/tilesets/fantasy_outdoors"
FIN = os.path.join(ROOT, "final")
PREV = os.path.join(ROOT, "previews")
GRASS_S = Image.open(os.path.join(FIN, "outdoor_grass_fields.png")).convert("RGBA")
FOREST_S = Image.open(os.path.join(FIN, "outdoor_forest.png")).convert("RGBA")
WATER_S = Image.open(os.path.join(FIN, "outdoor_waterways.png")).convert("RGBA")

KINDS_13 = {"TL": (0, 0), "T": (1, 0), "TR": (2, 0), "iTL": (3, 0), "iTR": (4, 0),
            "L": (0, 1), "C": (1, 1), "R": (2, 1), "iBL": (3, 1), "iBR": (4, 1),
            "BL": (0, 2), "B": (1, 2), "BR": (2, 2)}

def tile(sheet, c, r, w=1, h=1):
    return sheet.crop((c * T, r * T, (c + w) * T, (r + h) * T))

def set_tile(sheet, c0, r0, kind):
    dc, dr = KINDS_13[kind]
    return tile(sheet, c0 + dc, r0 + dr)

def classify(mask, x, y):
    """Blob classification of cell (x,y) within boolean mask (feature = True)."""
    H, W = len(mask), len(mask[0])
    def m(xx, yy):
        if 0 <= xx < W and 0 <= yy < H:
            return mask[yy][xx]
        return False  # outside map counts as outside feature
    N, S, Wt, E = m(x, y - 1), m(x, y + 1), m(x - 1, y), m(x + 1, y)
    if not N and not Wt: return "TL"
    if not N and not E: return "TR"
    if not S and not Wt: return "BL"
    if not S and not E: return "BR"
    if not N: return "T"
    if not S: return "B"
    if not Wt: return "L"
    if not E: return "R"
    if not m(x - 1, y - 1): return "iTL"
    if not m(x + 1, y - 1): return "iTR"
    if not m(x - 1, y + 1): return "iBL"
    if not m(x + 1, y + 1): return "iBR"
    return "C"

def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

# ====================================================================== mockup
MW, MH = 22, 16

def build_mockup():
    canvas = Image.new("RGBA", (MW * T, MH * T), (0, 0, 0, 255))
    g0 = tile(GRASS_S, 0, 0)
    for y in range(MH):
        for x in range(MW):
            v = (x * 7 + y * 3) % 11
            t = tile(GRASS_S, 0 if v < 6 else (1 if v < 8 else (2 if v < 10 else 3)), 0)
            canvas.paste(t, (x * T, y * T))

    def put(img, x, y):
        canvas.paste(img, (x * T, y * T), img)

    # ---------------- forest mass (top-left) with winding clearing
    forest = [[False] * MW for _ in range(MH)]
    for y in range(0, 7):
        for x in range(0, 9):
            forest[y][x] = True
    # winding clearing: notches cut into the forest
    for (x, y) in [(4, 6), (4, 5), (5, 5), (5, 4), (6, 4), (8, 2), (8, 3), (7, 3)]:
        forest[y][x] = False
    # forest floor moss under canopy? canopy tiles are transparent outside; inside opaque
    for y in range(MH):
        for x in range(MW):
            if forest[y][x]:
                k = classify(forest, x, y)
                put(set_tile(FOREST_S, 0, 0, k), x, y)

    # pine woods small patch top-right corner area? skip (lake there)

    # forest landmarks in clearing / edges
    put(tile(FOREST_S, 12, 3), 6, 5)          # stump
    put(tile(FOREST_S, 14, 3), 7, 5)          # ferns
    put(tile(FOREST_S, 15, 3), 3, 6)          # red mushrooms near forest bottom
    put(tile(FOREST_S, 9, 5), 6, 6)           # signpost
    put(tile(FOREST_S, 3, 3, 2, 3), 9, 0)     # broadleaf tree
    put(tile(FOREST_S, 7, 3, 2, 3), 11, 0)    # birch
    put(tile(FOREST_S, 9, 3, 2, 1), 9, 4)     # fallen log H
    put(tile(FOREST_S, 10, 4), 11, 4)         # berry bush
    put(tile(FOREST_S, 9, 4), 9, 5)           # teal mushrooms

    # ---------------- grass lengths side by side (middle-left)
    # medium grass patch 3x3 at (0..2, 8..10)
    med = [[False] * MW for _ in range(MH)]
    for y in range(8, 11):
        for x in range(0, 3):
            med[y][x] = True
    for y in range(8, 11):
        for x in range(0, 3):
            put(set_tile(GRASS_S, 10, 1, classify(med, x, y)), x, y)
    # tall grass patch 3x3 at (4..6, 8..10) with a notch for inner corner
    tall = [[False] * MW for _ in range(MH)]
    for y in range(8, 11):
        for x in range(4, 7):
            tall[y][x] = True
    tall[8][4] = False
    for y in range(8, 11):
        for x in range(4, 7):
            if tall[y][x]:
                put(set_tile(GRASS_S, 0, 4, classify(tall, x, y)), x, y)

    # ---------------- wheat field & farmland (middle)
    wheat = [[False] * MW for _ in range(MH)]
    for y in range(7, 10):
        for x in range(9, 13):
            wheat[y][x] = True
    for y in range(7, 10):
        for x in range(9, 13):
            k = classify(wheat, x, y)
            if k in ("BL", "B", "BR"):
                put(tile(GRASS_S, 2 + {"BL": 0, "B": 1, "BR": 2}[k], 9), x, y)
            else:
                t = set_tile(GRASS_S, 5, 4, k)
                put(t, x, y)
    # tilled soil patch
    soil = [[False] * MW for _ in range(MH)]
    for y in range(7, 10):
        for x in range(14, 16):
            soil[y][x] = True
    for y in range(7, 10):
        for x in range(14, 16):
            put(set_tile(GRASS_S, 5, 1, classify(soil, x, y)), x, y)
    put(tile(GRASS_S, 14, 6), 14, 8)   # pumpkins on soil
    # scarecrow
    put(tile(GRASS_S, 15, 0, 1, 2), 13, 6)
    # hay bales
    put(tile(GRASS_S, 10, 6), 9, 10)
    put(tile(GRASS_S, 12, 6, 2, 1), 10, 10)
    # split-rail fence around farmland bottom: horizontal fence row 11 from x 9..15 with gate
    put(tile(GRASS_S, 1, 7), 9, 11)
    put(tile(GRASS_S, 2, 7), 10, 11)
    put(tile(GRASS_S, 11, 7), 11, 11)
    put(tile(GRASS_S, 12, 7), 12, 11)
    put(tile(GRASS_S, 2, 7), 13, 11)
    put(tile(GRASS_S, 3, 7), 14, 11)
    put(tile(GRASS_S, 13, 7, 2, 1), 13, 10)  # grain cart

    # ---------------- cliff waterfall + river + lake (right side)
    # cliff ledge across top right: rows 0 (top), nothing else; waterfall at cols 18
    for x in range(16, MW):
        side = "L" if x == 16 else "M"
        put(tile(FOREST_S, {"L": 0, "M": 1}[side], 6), x, 0)
    # waterfall 1-wide at col 18: crest row 0, fall row 1, basin row 2
    put(tile(WATER_S, 11, 0), 18, 0)
    put(tile(WATER_S, 12, 0), 18, 1)
    put(tile(WATER_S, 13, 0), 18, 2)

    # stream mask
    stream = [[False] * MW for _ in range(MH)]
    path = []
    for y in range(3, 6): path.append((18, y))      # down from basin
    for x in range(18, 21): path.append((x, 5))     # right
    for y in range(5, 8): path.append((20, y))      # down
    for x in range(20, 16, -1): path.append((x, 7)) # left
    path.append((17, 8))
    for (x, y) in path:
        stream[y][x] = True
    def s(x, y):
        return 0 <= x < MW and 0 <= y < MH and stream[y][x]
    for (x, y) in set(path):
        N, S, Wt, E = s(x, y - 1), s(x, y + 1), s(x - 1, y), s(x + 1, y)
        if (x, y) == (18, 3):
            k = 1  # vertical, continues from basin
        elif N and S:
            k = 1
        elif Wt and E:
            k = 0
        elif S and E: k = 5   # bendRB (opens south & east)
        elif S and Wt: k = 4  # bendLB (opens south & west)
        elif N and E: k = 3   # bendTR (opens north & east)
        elif N and Wt: k = 2  # bendLT (opens north & west)
        elif S or N: k = 1
        else: k = 0
        put(tile(WATER_S, k, 7), x, y)
    # bridge over vertical stream at (18,4): horizontal bridge 3 tiles
    for i in range(3):
        put(tile(WATER_S, i, 12), 17 + i, 4)

    # lake region rows 9..15, cols 14..21 (with shorelines)
    lake = [[False] * MW for _ in range(MH)]
    for y in range(10, MH):
        for x in range(15, MW):
            lake[y][x] = True
    # sandy beach on west/south-west: use sand shore for lake cells whose neighbour land is sand
    sand = [[False] * MW for _ in range(MH)]
    for y in range(12, MH):
        for x in range(13, 16):
            sand[y][x] = True
    for y in range(14, MH):
        for x in range(13, 19):
            sand[y][x] = True
    # grass-sand transitions
    for y in range(MH):
        for x in range(MW):
            if sand[y][x] and not lake[y][x]:
                k = classify(sand, x, y)
                canvas.paste(set_tile(WATER_S, 0, 4, k), (x * T, y * T))
    # lake tiles
    for y in range(MH):
        for x in range(MW):
            if not lake[y][x]:
                continue
            # neighbours outside lake
            def L(xx, yy):
                return 0 <= xx < MW and 0 <= yy < MH and lake[yy][xx]
            edge = not all([L(x, y - 1), L(x, y + 1), L(x - 1, y), L(x + 1, y), L(x - 1, y - 1), L(x + 1, y - 1), L(x - 1, y + 1), L(x + 1, y + 1)])
            if (x, y) == (17, 9) or (x, y) == (17, 8):
                pass
            if not edge:
                # deep interior
                canvas.paste(tile(WATER_S, 0, 0), (x * T, y * T))
                continue
            # choose shoreline type by adjacent land
            sandy = any(0 <= xx < MW and 0 <= yy < MH and sand[yy][xx] and not lake[yy][xx]
                        for xx, yy in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1), (x - 1, y - 1), (x + 1, y + 1), (x + 1, y - 1), (x - 1, y + 1)])
            k = classify(lake, x, y)
            if sandy:
                canvas.paste(set_tile(WATER_S, 11, 1, k), (x * T, y * T))
            else:
                canvas.paste(set_tile(WATER_S, 5, 1, k), (x * T, y * T))
    # deep water interior transition: mark deep cells
    deep = [[False] * MW for _ in range(MH)]
    for y in range(12, MH):
        for x in range(18, MW):
            deep[y][x] = True
    for y in range(MH):
        for x in range(MW):
            if deep[y][x]:
                canvas.paste(set_tile(WATER_S, 0, 1, classify(deep, x, y)), (x * T, y * T))
    # river mouth: stream ends at (17,8), lake starts row 9? lake top row is 10. Put mouth S at (17,9)
    put(tile(WATER_S, 15, 7), 17, 9)
    # stepping stones across stream at (20,6)
    put(tile(WATER_S, 6, 12), 20, 6)

    # lake props
    put(tile(WATER_S, 8, 12), 16, 10)   # reeds
    put(tile(WATER_S, 10, 12), 19, 11)  # lily
    put(tile(WATER_S, 11, 12), 20, 13)  # lotus
    # pier vertical from north shore? west shore: horizontal pier from sand at x 15.. into lake
    put(tile(WATER_S, 13, 6), 19, 9)
    put(tile(WATER_S, 14, 6), 19, 10)
    put(tile(WATER_S, 15, 6), 19, 11)
    put(tile(WATER_S, 14, 12, 2, 1), 17, 13)  # rowboat
    put(tile(WATER_S, 13, 12), 21, 11)  # river boulder
    put(tile(FOREST_S, 12, 4), 14, 12)  # mossy boulder on sand

    # ---------------- characters
    player = Image.open("/workspace/qualia_out/sprites/final/projector_sheet.png").convert("RGBA").crop((0, 0, 64, 64))
    villager = Image.open("/workspace/qualia_out/sprites/villager/final/villager_sheet.png").convert("RGBA").crop((0, 0, 64, 64))
    # player at tall grass edge: feet at tile (4, 11) bottom
    def place_char(spr, feet_x, feet_y):
        canvas.paste(spr, (feet_x - 32, feet_y - 58), spr)
    place_char(player, 4 * T + 16, 11 * T + 26)
    # tall grass overlay in front of player's legs
    ov = tile(GRASS_S, 10, 5)
    canvas.paste(ov, (4 * T, 11 * T - 6), ov)
    place_char(villager, 12 * T + 16, 11 * T + 4)
    return canvas

# ====================================================================== previews
def overview(sheet, labels, title, out):
    sc = 2
    pad_top = 40
    W, H = sheet.size
    im = Image.new("RGBA", (W * sc + 40, H * sc + pad_top + 20), (34, 30, 44, 255))
    d = ImageDraw.Draw(im)
    d.text((20, 8), title, fill=(240, 232, 210, 255), font=font(22))
    bg = Image.new("RGBA", sheet.size, (58, 52, 70, 255))
    # checker for transparency
    for y in range(0, H, 8):
        for x in range(0, W, 8):
            if (x // 8 + y // 8) % 2 == 0:
                bg.paste((70, 64, 84, 255), (x, y, x + 8, y + 8))
    bg.alpha_composite(sheet)
    im.paste(bg.resize((W * sc, H * sc), Image.NEAREST), (20, pad_top))
    f = font(13)
    for (c, r, text) in labels:
        x, y = 20 + c * T * sc, pad_top + r * T * sc
        tw = d.textlength(text, font=f)
        d.rectangle((x + 1, y + 1, x + tw + 5, y + 16), fill=(20, 16, 28, 255))
        d.text((x + 3, y + 1), text, fill=(255, 226, 140, 255), font=f)
    im.save(out)

def main():
    os.makedirs(PREV, exist_ok=True)
    overview(GRASS_S, [
        (0, 0, "Short meadow grass"), (4, 0, "Moss floor"), (7, 0, "Stubble"), (9, 0, "Tilled soil"), (15, 0, "Scarecrow"),
        (0, 1, "Moss<->Grass 13"), (5, 1, "Soil<->Grass 13"), (10, 1, "Medium grass 13"),
        (0, 4, "Tall grass 13"), (5, 4, "Wheat field 13"), (10, 4, "Centers"), (10, 5, "Tall overlay"),
        (10, 6, "Hay bales"), (14, 6, "Crops"), (0, 7, "Split-rail fence"), (13, 7, "Grain cart"), (0, 8, "Trough"),
        (2, 9, "Wheat stem/soil bottoms"),
    ], "Qualia Fantasy Outdoors - Grass, Fields & Farmland (32x32)", os.path.join(PREV, "outdoor_grass_fields_2x.png"))
    overview(FOREST_S, [
        (0, 0, "Broadleaf canopy 13"), (5, 0, "Alt"), (7, 0, "Pine canopy 13"), (12, 0, "Alt"),
        (0, 3, "Elder oak 3x3"), (3, 3, "Broadleaf"), (5, 3, "Pine"), (7, 3, "Birch"), (9, 3, "Logs / stumps / flora"),
        (0, 6, "Mossy forest cliff"),
    ], "Qualia Fantasy Outdoors - Dense Forest & Woodland (32x32)", os.path.join(PREV, "outdoor_forest_2x.png"))
    overview(WATER_S, [
        (0, 0, "Deep / Shallow / Sand"), (11, 0, "Waterfall 1w"),
        (0, 1, "Deep<->Shallow"), (5, 1, "Grass<->Lake"), (11, 1, "Sand<->Lake"),
        (0, 4, "Grass<->Sand"), (5, 4, "Rocky<->Lake"), (10, 4, "Waterfall 2-wide"),
        (0, 7, "1-tile stream"), (10, 6, "Pier H/V"),
        (0, 8, "2-wide river: H V bends"), (0, 10, "2-wide T / mouths / rapids"),
        (0, 12, "Bridge H/V, ford, reeds, lilies, boat"),
    ], "Qualia Fantasy Outdoors - Lakes, Rivers & Waterfalls (32x32)", os.path.join(PREV, "outdoor_waterways_2x.png"))
    m = build_mockup()
    m.save(os.path.join(PREV, "outdoor_mockup_1x.png"))
    m.resize((m.width * 2, m.height * 2), Image.NEAREST).save(os.path.join(PREV, "outdoor_mockup_2x.png"))
    print("ok")

if __name__ == "__main__":
    main()
