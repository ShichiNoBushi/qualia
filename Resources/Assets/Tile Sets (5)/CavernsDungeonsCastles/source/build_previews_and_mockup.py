"""Previews (2x labeled overviews) and the 4-zone sample mockup for the CDC tileset pack."""
import json
from PIL import Image, ImageDraw, ImageFont
from cdc_palette import *

BASE = "/workspace/qualia_out/tilesets/caverns_dungeons_castles"
FIN = BASE + "/final"
PRE = BASE + "/previews"
BG = (52, 48, 64, 255)

def load(n): return Image.open(FIN + "/" + n).convert("RGBA")
CAV = load("cavern_mine.png")
DUN = load("dungeon_castle.png")
ENT = load("outdoor_entrances.png")
GRASS0 = town_grass(0)
PLAYER = Image.open("/workspace/qualia_out/sprites/final/projector_sheet.png").convert("RGBA").crop((0, 0, 64, 64))

def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

class Sheet:
    def __init__(self, im): self.im = im
    def t(self, c, r, w=1, h=1): return self.im.crop((c * T, r * T, (c + w) * T, (r + h) * T))

C, D, E = Sheet(CAV), Sheet(DUN), Sheet(ENT)

def on_bg(im, bg=BG):
    b = Image.new("RGBA", im.size, bg); b.alpha_composite(im); return b

# ------------------------------------------------------------ labeled overviews
def overview(sheet_im, title, labels, out, scale=2):
    lab_h = 26
    big = on_bg(sheet_im).resize((sheet_im.width * scale, sheet_im.height * scale), Image.NEAREST)
    W = big.width + 40
    canvas = Image.new("RGBA", (W, big.height + 50 + lab_h + 40), (36, 33, 46, 255))
    d = ImageDraw.Draw(canvas)
    d.text((20, 12), title, fill=(240, 232, 214, 255), font=font(22))
    canvas.paste(big, (20, 46))
    # grid
    step = T * scale
    for x in range(0, big.width + 1, step):
        d.line([(20 + x, 46), (20 + x, 46 + big.height)], fill=(255, 255, 255, 28))
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for x in range(0, big.width + 1, step):
        od.line([(20 + x, 46), (20 + x, 46 + big.height)], fill=(255, 255, 255, 30))
    for y in range(0, big.height + 1, step):
        od.line([(20, 46 + y), (20 + big.width, 46 + y)], fill=(255, 255, 255, 30))
    canvas = Image.alpha_composite(canvas, ov)
    d = ImageDraw.Draw(canvas)
    # column numbers
    for c in range(sheet_im.width // T):
        d.text((20 + c * step + 4, 48), str(c), fill=(255, 240, 180, 200), font=font(11))
    for r in range(sheet_im.height // T):
        d.text((4, 46 + r * step + 4), str(r), fill=(255, 240, 180, 200), font=font(11))
    y = 46 + big.height + 6
    f = font(13)
    words = labels.split(" ")
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > W - 40:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    for ln in lines:
        d.text((20, y), ln, fill=(210, 204, 196, 255), font=f); y += 18
    canvas.convert("RGB").save(out)
    print("saved", out)

# ------------------------------------------------------------ mockup helpers
class Canvas:
    def __init__(self, w, h):
        self.im = Image.new("RGBA", (w * T, h * T), (0, 0, 0, 0))
    def put(self, tile, c, r):
        self.im.alpha_composite(tile, (int(c * T), int(r * T)))
    def fill(self, tile, c0, r0, c1, r1):
        for r in range(r0, r1):
            for c in range(c0, c1):
                self.put(tile, c, r)
    def player(self, cx, feet_y):
        # feet center at (32,58) in the 64x64 frame
        self.im.alpha_composite(PLAYER, (int(cx - 32), int(feet_y - 58)))

def blob13(S, outer, inner, mask, c, r, get_feature):
    """mask[r][c] True = feature. Returns tile for cell using 13-tile set located at outer/inner on sheet S."""
    H = len(mask); W = len(mask[0])
    def f(cc, rr):
        if cc < 0 or rr < 0 or cc >= W or rr >= H: return True
        return mask[rr][cc]
    if not f(c, r): return None
    N, Sx, Wt, Et = f(c, r-1), f(c, r+1), f(c-1, r), f(c+1, r)
    oc, orow = outer; ic, irow = inner
    if not N and not Wt: return S.t(oc, orow)
    if not N and not Et: return S.t(oc + 2, orow)
    if not Sx and not Wt: return S.t(oc, orow + 2)
    if not Sx and not Et: return S.t(oc + 2, orow + 2)
    if not N: return S.t(oc + 1, orow)
    if not Sx: return S.t(oc + 1, orow + 2)
    if not Wt: return S.t(oc, orow + 1)
    if not Et: return S.t(oc + 2, orow + 1)
    if not f(c-1, r-1): return S.t(ic, irow)
    if not f(c+1, r-1): return S.t(ic + 1, irow)
    if not f(c-1, r+1): return S.t(ic, irow + 1)
    if not f(c+1, r+1): return S.t(ic + 1, irow + 1)
    return get_feature()

def mask_from(rows, ch):
    return [[x == ch for x in row] for row in rows]

# ------------------------------------------------------------ zones
def zone_cavern(cv, ox, oy):
    rock = [C.t(i, 0) for i in range(3)]
    slate = C.t(3, 0)
    W, H = 16, 12
    # layout chars: . rock, s slate, p pool, c chasm
    rows = [
        "################",
        "#..............#",
        "#..sssss.......#",
        "#..sssss...ppp.#",
        "#..sssss..pppp.#",
        "#...sss...pppp.#",
        "#..........ppp.#",
        "#..............#",
        "#.....cccc.....#",
        "#.....cccc.....#",
        "#..............#",
        "################",
    ]
    for r in range(H):
        for c in range(W):
            cv.put(rock[(c * 7 + r * 3) % 5 % 3], ox + c, oy + r)
    # walls: top two rows wall face, side walls, bottom row
    for c in range(W):
        cv.put(C.t(5 + (c % 3 == 1), 4) if c % 4 != 2 else C.t(7, 4), ox + c, oy)
        cv.put(C.t(5, 5) if c % 5 else C.t(6, 5), ox + c, oy + 1)
    # crystal veins on wall
    cv.put(C.t(8, 4), ox + 4, oy + 1)
    cv.put(C.t(9, 4), ox + 11, oy + 1)
    cv.put(C.t(10, 4), ox + 7, oy + 1)
    # cave arch exit in top wall
    cv.put(C.t(8, 5), ox + 14, oy + 1)
    for r in range(2, H):
        cv.put(C.t(11, 4), ox, oy + r)
        cv.put(C.t(12, 4), ox + W - 1, oy + r)
    for c in range(W):
        cv.put(C.t(5, 5), ox + c, oy + H - 1)
    # slate patch
    ms = mask_from(rows, "s")
    for r in range(H):
        for c in range(W):
            t = blob13(C, (0, 1), (3, 1), ms, c, r, lambda: slate)
            if t is not None: cv.put(t, ox + c, oy + r)
    mp = mask_from(rows, "p")
    pool = C.t(6, 0)
    for r in range(H):
        for c in range(W):
            t = blob13(C, (5, 1), (8, 1), mp, c, r, lambda: pool)
            if t is not None: cv.put(t, ox + c, oy + r)
    mc = mask_from(rows, "c")
    chasm = C.t(9, 0)
    for r in range(H):
        for c in range(W):
            t = blob13(C, (10, 1), (13, 1), mc, c, r, lambda: chasm)
            if t is not None: cv.put(t, ox + c, oy + r)
    # vertical bridge across chasm at col 7, rows 8-9 (bridge pieces T/M/B stacked -> use M plus ends)
    cv.put(C.t(8, 8), ox + 7, oy + 7)
    cv.put(C.t(8, 9), ox + 7, oy + 8)
    cv.put(C.t(8, 10), ox + 7, oy + 9)
    # tracks: vertical line col 12 rows 7..10 then horizontal? simple vertical + cart
    for r in range(7, 11):
        cv.put(C.t(6, 7), ox + 12, oy + r)
    cv.put(C.t(13, 7), ox + 12, oy + 8)
    # timber supports
    cv.put(C.t(3, 7, 2, 2), ox + 1, oy + 2)
    # stalagmites & crystals
    cv.put(C.t(10, 8, 1, 2), ox + 2, oy + 8)
    cv.put(C.t(9, 8), ox + 4, oy + 9)
    cv.put(C.t(11, 8, 1, 2), ox + 14, oy + 3)
    cv.put(C.t(14, 8), ox + 10, oy + 3)
    cv.put(C.t(13, 9), ox + 3, oy + 6)
    cv.put(C.t(15, 8), ox + 10, oy + 6)
    cv.put(C.t(9, 10), ox + 14, oy + 9)
    cv.player(ox * T + 5 * T + 16, oy * T + 7 * T + 26)

def zone_dungeon(cv, ox, oy):
    W, H = 16, 12
    fl = [D.t(i, 0) for i in range(3)]
    for r in range(H):
        for c in range(W):
            cv.put(fl[(c * 3 + r * 5) % 3], ox + c, oy + r)
    # walls: top rows 0-1 wall faces, sides, bottom
    for c in range(W):
        cv.put(D.t(5, 4), ox + c, oy)
        k = [0, 1, 0, 2, 0, 4, 0, 1, 0, 3, 0, 0, 1, 0, 2, 0][c]
        cv.put(D.t(k, 4), ox + c, oy + 1)
    # torches on wall
    cv.put(D.t(12, 0), ox + 2, oy + 1)
    cv.put(D.t(12, 0), ox + 12, oy + 1)
    for r in range(2, H):
        cv.put(D.t(0, 4), ox, oy + r)
        cv.put(D.t(1, 4) if r % 3 == 0 else D.t(0, 4), ox + W - 1, oy + r)
    for c in range(W):
        cv.put(D.t(0, 4), ox + c, oy + H - 1)
    # prison cells: horizontal bars along row 3 from col 1 to 7, cell door
    for c in range(1, 8):
        cv.put(D.t(6, 4), ox + c, oy + 3)
    cv.put(D.t(9, 4), ox + 4, oy + 3)
    # vertical bars divider
    for r in range(4, 7):
        cv.put(D.t(7, 4), ox + 7, oy + r)
    # second cell row: bars horizontal row 7
    for c in range(1, 7):
        cv.put(D.t(6, 4), ox + c, oy + 7)
    cv.put(D.t(10, 4), ox + 3, oy + 7)
    # dungeon door in right wall area
    cv.put(D.t(11, 4, 1, 2), ox + 14, oy)
    # stairs
    cv.put(D.t(13, 4, 1, 2), ox + 12, oy + 3)
    cv.put(D.t(14, 4, 1, 2), ox + 12, oy + 6)
    # spike traps & grate
    cv.put(D.t(8, 0), ox + 9, oy + 8)
    cv.put(D.t(7, 0), ox + 10, oy + 8)
    cv.put(D.t(6, 0), ox + 9, oy + 5)
    cv.put(D.t(9, 0), ox + 2, oy + 5)
    cv.put(D.t(10, 0), ox + 2, oy + 9)
    cv.put(D.t(11, 0), ox + 3, oy + 9)
    cv.put(D.t(15, 4, 1, 2), ox + 14, oy + 8)
    cv.player(ox * T + 9 * T + 16, oy * T + 6 * T + 26)

def zone_castle(cv, ox, oy):
    W, H = 16, 12
    mar = [D.t(3 + i, 0) for i in range(3)]
    for r in range(H):
        for c in range(W):
            cv.put(mar[1] if (c + r) % 1 == 0 else mar[0], ox + c, oy + r)
    # walls
    for c in range(W):
        cv.put(D.t(9, 6), ox + c, oy)
        cv.put(D.t(10, 6) if c in (3, 12) else D.t(9, 6), ox + c, oy + 1)
    # stained glass windows on wall row 0-1
    cv.put(D.t(12, 6, 1, 2), ox + 5, oy)
    cv.put(D.t(13, 6, 1, 2), ox + 10, oy)
    # banners
    cv.put(D.t(14, 6, 1, 2), ox + 2, oy)
    cv.put(D.t(15, 6, 1, 2), ox + 13, oy)
    for r in range(2, H):
        cv.put(D.t(9, 6), ox, oy + r)
        cv.put(D.t(9, 6), ox + W - 1, oy + r)
    for c in range(W):
        cv.put(D.t(9, 6), ox + c, oy + H - 1)
    # grand door at bottom center
    cv.put(D.t(0, 11, 2, 2), ox + 7, oy + H - 2)
    # runner carpet vertical from throne to door
    cv.put(D.t(9, 1), ox + 7, oy + 5)
    for r in range(6, 10):
        cv.put(D.t(9, 2), ox + 7, oy + r)
    cv.put(D.t(9, 1), ox + 8, oy + 5)
    for r in range(6, 10):
        cv.put(D.t(9, 2), ox + 8, oy + r)
    # dais 3x2 at top center
    for ri, rr in enumerate([3, 4]):
        for ci in range(3):
            cv.put(D.t(1 + ci, 9 + ri), ox + 6 + ci, oy + rr)
    cv.put(D.t(0, 9, 1, 2), ox + 7, oy + 2)
    # suits of armor
    cv.put(D.t(5, 9, 1, 2), ox + 4, oy + 2)
    cv.put(D.t(5, 9, 1, 2), ox + 10, oy + 2)
    # candelabra
    cv.put(D.t(4, 9, 1, 2), ox + 2, oy + 4)
    cv.put(D.t(4, 9, 1, 2), ox + 13, oy + 4)
    # pedestals
    cv.put(D.t(6, 9, 1, 2), ox + 2, oy + 7)
    cv.put(D.t(6, 9, 1, 2), ox + 13, oy + 7)
    # banquet table
    for i, c in enumerate([3, 4, 5]):
        cv.put(D.t(7 + i, 9), ox + c, oy + 7)
    cv.put(D.t(13, 0), ox + 4, oy + 6)
    cv.put(D.t(15, 0), ox + 13, oy + 9)
    cv.put(D.t(15, 0), ox + 2, oy + 9)
    cv.player(ox * T + 8 * T + 0, oy * T + 8 * T + 20)

def zone_outdoor(cv, ox, oy):
    W, H = 16, 12
    for r in range(H):
        for c in range(W):
            cv.put(GRASS0, ox + c, oy + r)
    # cliff band rows 0..3 across whole width (top lip, mid, mid, bottom)
    for c in range(W):
        cv.put(E.t(1, 0), ox + c, oy)
        cv.put(E.t(1, 1), ox + c, oy + 1)
        cv.put(E.t(1, 1), ox + c, oy + 2)
        cv.put(E.t(1, 2), ox + c, oy + 3)
    # entrances embedded: cave 96x96 at cols 0-2 rows 0-2
    cv.put(E.t(8, 0, 3, 3), ox, oy)
    # mine 96x96 cols 4-6
    cv.put(E.t(11, 3, 3, 3), ox + 4, oy)
    # crypt 96x96 cols 8-10
    cv.put(E.t(0, 3, 3, 3), ox + 8, oy)
    # gatehouse 128x96 cols 12-15
    cv.put(E.t(5, 6, 4, 3), ox + 12, oy)
    # paths below entrances
    for r in range(4, 8):
        cv.put(E.t(5, 4), ox + 1, oy + r)
        cv.put(E.t(6, 4), ox + 9, oy + r)
    # mine track continuing
    cv.put(E.t(7, 4), ox + 5, oy + 4)
    cv.put(E.t(7, 4), ox + 5, oy + 5)
    # cellar hatch
    cv.put(E.t(3, 3, 2, 2), ox + 7, oy + 7)
    # props
    cv.put(E.t(15, 3, 1, 2), ox + 3, oy + 4)
    cv.put(E.t(15, 3, 1, 2), ox + 11, oy + 4)
    cv.put(E.t(7, 5), ox + 3, oy + 7)
    cv.put(E.t(6, 5), ox + 11, oy + 7)
    cv.put(E.t(14, 3), ox + 0, oy + 6)
    # castle walls along bottom
    for c in range(0, 6):
        cv.put(E.t(1 if c not in (0, 5) else (0 if c == 0 else 2), 6, 1, 2), ox + c, oy + 9)
    cv.put(E.t(3, 6, 2, 3), ox + 6, oy + 9)
    for c in range(8, 16):
        cv.put(E.t(1 if c not in (8, 15) else (0 if c == 8 else 2), 6, 1, 2), ox + c, oy + 9)
    cv.player(ox * T + 9 * T + 16, oy * T + 6 * T + 10)
    cv.player(ox * T + 13 * T + 16, oy * T + 5 * T + 10)

def build_mockup():
    cv = Canvas(32, 24)
    zone_cavern(cv, 0, 0)
    zone_dungeon(cv, 16, 0)
    zone_castle(cv, 0, 12)
    zone_outdoor(cv, 16, 12)
    cv.im.save(PRE + "/cdc_mockup_1x.png")
    cv.im.resize((cv.im.width * 2, cv.im.height * 2), Image.NEAREST).save(PRE + "/cdc_mockup_2x.png")
    print("mockup saved", cv.im.size)

if __name__ == "__main__":
    overview(CAV, "Qualia - Caverns, Pools, Chasms & Mines (cavern_mine.png, 32x32 tiles, 2x)",
             "Row 0: rock floor x3, slate floor x3, crystal pool frames x3, chasm void | Rows 1-3: 13-tile sets rock>slate, rock>pool, rock>chasm | Rows 4-6: cavern wall caps + wall faces, arches, steps, ladder | Rows 7-11: mine timbers, tracks, carts, bridges, stalagmites, crystals, ore, props",
             PRE + "/cavern_mine_2x.png")
    overview(DUN, "Qualia - Dungeons & Castle Interiors (dungeon_castle.png, 32x32 tiles, 2x)",
             "Row 0: dungeon flagstones, marble floors, grate, spike traps, props | Rows 1-3: crimson & sapphire carpets/runners, dungeon wall caps | Rows 4-5: dungeon walls, bars, doors, stairs | Rows 6-8: portcullis, castle caps, castle walls, windows, banners, doors | Rows 9-10: throne, dais, royal props",
             PRE + "/dungeon_castle_2x.png")
    overview(ENT, "Qualia - Outdoor Entrances (outdoor_entrances.png, 32x32 tiles, 2x)",
             "Rows 0-2: cliff kit + cave entrances (96x64, 96x96, boulder-blocked, boarded) | Rows 3-5: crypt, cellar hatch, boarded cave, mine entrances, path/track/props | Rows 6-12: battlements, tower, gatehouses (closed/open/no portcullis), portcullis inserts",
             PRE + "/outdoor_entrances_2x.png")
    build_mockup()
