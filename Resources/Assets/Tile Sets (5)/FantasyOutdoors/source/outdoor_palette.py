"""Shared Magi-Nation-inspired pixel-art palettes and crisp drawing helpers for Qualia Fantasy Town."""
import math
import numpy as np
from PIL import Image, ImageDraw

T = 32  # Tile unit size (32x32)

# Core outline matching Qualia character sprites (~RGB(38,27,42))
OUTLINE = (38, 27, 42, 255)
OUTLINE_SOFT = (56, 42, 60, 255)
SHADOW_GND = (30, 26, 42, 95)   # Translucent ground shadow on props (use hard alpha in final or dithered; we use solid dark tint on opaque tiles and crisp hard-alpha on transparent props!)
TRANSP = (0, 0, 0, 0)

# --- Terrain Palettes ---
# Lush emerald-meadow grass (warmer/richer than villager's muted olive vest)
GRASS = {
    "hi":   (138, 192, 92, 255),
    "base": (108, 166, 74, 255),
    "mid":  (90, 146, 62, 255),
    "dark": (68, 118, 50, 255),
    "deep": (48, 86, 40, 255),
}

# Warm packed dirt path
DIRT = {
    "hi":   (222, 184, 134, 255),
    "base": (198, 156, 108, 255),
    "mid":  (174, 130, 86, 255),
    "dark": (140, 98, 64, 255),
    "deep": (102, 68, 46, 255),
}

# Neat town cobblestone
COBBLE = {
    "hi":     (194, 198, 206, 255),
    "base":   (162, 168, 178, 255),
    "warm":   (174, 168, 158, 255),
    "cool":   (144, 154, 168, 255),
    "dark":   (122, 128, 142, 255),
    "mortar": (84, 86, 100, 255),
    "deep":   (58, 58, 74, 255),
}

# Clear Magi-Nation town water
WATER = {
    "foam": (224, 248, 255, 255),
    "hi":   (124, 206, 242, 255),
    "mid":  (74, 162, 214, 255),
    "base": (54, 134, 192, 255),
    "dark": (40, 102, 158, 255),
    "deep": (30, 74, 122, 255),
}

# Earth & Cliff rock
CLIFF = {
    "hi":   (168, 142, 118, 255),
    "base": (136, 110, 90, 255),
    "mid":  (108, 84, 70, 255),
    "dark": (78, 58, 52, 255),
    "deep": (50, 36, 38, 255),
}

# Warm timber / wood
WOOD = {
    "hi":   (204, 152, 98, 255),
    "base": (166, 114, 68, 255),
    "mid":  (132, 84, 48, 255),
    "dark": (96, 58, 36, 255),
    "deep": (62, 38, 28, 255),
}

# Dark timber beams (half-timbered buildings)
TIMBER = {
    "hi":   (138, 92, 60, 255),
    "base": (106, 68, 44, 255),
    "dark": (76, 46, 34, 255),
    "deep": (48, 30, 28, 255),
}

# Cream plaster walls
PLASTER = {
    "hi":   (248, 240, 220, 255),
    "base": (234, 220, 194, 255),
    "mid":  (210, 192, 164, 255),
    "dark": (176, 154, 128, 255),
    "shd":  (142, 120, 102, 255),
}

# Dressed building stone
STONE = {
    "hi":   (204, 204, 210, 255),
    "base": (170, 172, 180, 255),
    "mid":  (138, 140, 152, 255),
    "dark": (104, 106, 120, 255),
    "deep": (70, 70, 86, 255),
}

# Terracotta roof shingles
ROOF_RED = {
    "hi":   (232, 124, 80, 255),
    "base": (200, 88, 56, 255),
    "mid":  (164, 64, 44, 255),
    "dark": (122, 44, 38, 255),
    "deep": (80, 28, 32, 255),
}

# Slate-blue roof shingles
ROOF_BLUE = {
    "hi":   (126, 158, 196, 255),
    "base": (92, 122, 162, 255),
    "mid":  (68, 94, 134, 255),
    "dark": (48, 68, 104, 255),
    "deep": (34, 46, 74, 255),
}

# Foliage (trees & hedges)
LEAF = {
    "hi":   (152, 210, 94, 255),
    "base": (102, 168, 72, 255),
    "mid":  (68, 130, 58, 255),
    "dark": (46, 94, 48, 255),
    "deep": (30, 62, 40, 255),
}

PINE = {
    "hi":   (98, 166, 114, 255),
    "base": (62, 126, 86, 255),
    "mid":  (42, 94, 68, 255),
    "dark": (28, 66, 54, 255),
    "deep": (20, 44, 40, 255),
}

# Accents (glass, gold, iron, crystals, flowers)
WINDOW_LIT = {
    "hi":   (255, 244, 186, 255),
    "base": (248, 206, 104, 255),
    "mid":  (222, 154, 64, 255),
    "dark": (168, 98, 44, 255),
}
WINDOW_DARK = {
    "hi":   (134, 166, 194, 255),
    "base": (88, 118, 152, 255),
    "mid":  (58, 80, 112, 255),
    "dark": (38, 52, 78, 255),
}
CRYSTAL_V = {
    "hi":   (236, 196, 255, 255),
    "base": (182, 110, 238, 255),
    "mid":  (132, 68, 194, 255),
    "dark": (82, 40, 134, 255),
}
CRYSTAL_T = {
    "hi":   (196, 252, 246, 255),
    "base": (92, 214, 204, 255),
    "mid":  (48, 158, 158, 255),
    "dark": (30, 102, 114, 255),
}
GOLD = {
    "hi":   (255, 238, 146, 255),
    "base": (232, 186, 68, 255),
    "dark": (176, 124, 38, 255),
}
IRON = {
    "hi":   (136, 142, 158, 255),
    "base": (92, 98, 114, 255),
    "dark": (56, 60, 74, 255),
}
RED_CLOTH = {
    "hi":   (232, 92, 84, 255),
    "base": (192, 58, 58, 255),
    "dark": (136, 36, 44, 255),
}
TEAL_CLOTH = {
    "hi":   (92, 196, 186, 255),
    "base": (56, 148, 144, 255),
    "dark": (36, 102, 106, 255),
}
PURPLE_CLOTH = {
    "hi":   (174, 106, 198, 255),
    "base": (128, 68, 154, 255),
    "dark": (84, 42, 108, 255),
}
CREAM_CLOTH = {
    "hi":   (252, 246, 230, 255),
    "base": (232, 220, 196, 255),
    "dark": (188, 172, 146, 255),
}

def h2(x, y, seed=0):
    """Deterministic integer hash -> [0, 1)."""
    n = (int(x) * 374761393 + int(y) * 668265263 + int(seed) * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return (n & 0xFFFF) / 65536.0

def new_tile(w=T, h=T, bg=TRANSP):
    return Image.new("RGBA", (w, h), bg)

def px(im, x, y, col):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((int(x), int(y)), col)

def rect(im, x0, y0, x1, y1, col):
    """Inclusive-start, exclusive-end filled rectangle."""
    for y in range(max(0, int(y0)), min(im.height, int(y1))):
        for x in range(max(0, int(x0)), min(im.width, int(x1))):
            im.putpixel((x, y), col)

def hline(im, x0, x1, y, col):
    rect(im, x0, y, x1, y + 1, col)

def vline(im, x, y0, y1, col):
    rect(im, x, y0, x + 1, y1, col)

def box_outline(im, x0, y0, x1, y1, col):
    hline(im, x0, x1, y0, col)
    hline(im, x0, x1, y1 - 1, col)
    vline(im, x0, y0, y1, col)
    vline(im, x1 - 1, y0, y1, col)

def fill_ellipse(im, cx, cy, rx, ry, col):
    for y in range(max(0, int(cy - ry - 1)), min(im.height, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(im.width, int(cx + rx + 2))):
            dx = (x + 0.5 - cx) / max(0.01, rx)
            dy = (y + 0.5 - cy) / max(0.01, ry)
            if dx * dx + dy * dy <= 1.0:
                im.putpixel((x, y), col)

def add_outline(im, col=OUTLINE, skip_bottom_shadow=False):
    """Adds a crisp 1px 4-connected outline around opaque pixels on a transparent canvas."""
    arr = np.array(im)
    alpha = arr[:, :, 3] > 128
    h, w = alpha.shape
    out = arr.copy()
    for y in range(h):
        for x in range(w):
            if not alpha[y, x]:
                if ((x > 0 and alpha[y, x-1]) or
                    (x < w-1 and alpha[y, x+1]) or
                    (y > 0 and alpha[y-1, x]) or
                    (y < h-1 and alpha[y+1, x])):
                    out[y, x] = col
    return Image.fromarray(out, "RGBA")

def enforce_hard_alpha(im, thresh=128):
    """Ensures strict 0 or 255 alpha (no semi-transparent fringes)."""
    arr = np.array(im)
    mask = arr[:, :, 3] >= thresh
    arr[~mask] = (0, 0, 0, 0)
    arr[mask, 3] = 255
    return Image.fromarray(arr, "RGBA")

def paste_tile(sheet, tile, col, row):
    sheet.paste(tile, (col * T, row * T), tile)

def paste_tile_opaque(sheet, tile, col, row):
    sheet.paste(tile, (col * T, row * T))

def dither_shadow_ellipse(im, cx, cy, rx, ry, col=(34, 30, 46, 255)):
    """Checkerboard-dithered crisp pixel shadow (hard 0/255 alpha, classic GBC/SNES look!)."""
    for y in range(max(0, int(cy - ry - 1)), min(im.height, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(im.width, int(cx + rx + 2))):
            if (x + y) % 2 == 0:
                dx = (x + 0.5 - cx) / max(0.01, rx)
                dy = (y + 0.5 - cy) / max(0.01, ry)
                if dx * dx + dy * dy <= 1.0:
                    if im.getpixel((x, y))[3] == 0:
                        im.putpixel((x, y), col)

# ======================================================================
# Fantasy Outdoors additions (same core palette as Fantasy Town above)
# ======================================================================

MOSS = {  # forest floor / leaf litter (darker, cooler than meadow)
    "hi":   (112, 150, 70, 255),
    "base": (82, 118, 56, 255),
    "mid":  (64, 98, 48, 255),
    "dark": (46, 76, 40, 255),
    "deep": (32, 56, 32, 255),
}
MED = {  # medium wild grass
    "hi":   (146, 198, 92, 255),
    "base": (104, 162, 70, 255),
    "mid":  (82, 138, 58, 255),
    "dark": (58, 108, 46, 255),
    "deep": (40, 80, 38, 255),
}
TALL = {  # tall encounter-style grass
    "hi":   (118, 184, 82, 255),
    "base": (72, 138, 60, 255),
    "mid":  (52, 112, 50, 255),
    "dark": (36, 84, 42, 255),
    "deep": (24, 60, 34, 255),
}
WHEAT = {
    "hi":   (252, 228, 128, 255),
    "base": (232, 192, 84, 255),
    "mid":  (204, 156, 60, 255),
    "dark": (162, 112, 44, 255),
    "deep": (116, 76, 36, 255),
    "stem": (186, 150, 70, 255),
}
SOIL = {  # tilled farmland
    "hi":   (146, 100, 64, 255),
    "base": (112, 74, 48, 255),
    "mid":  (90, 58, 40, 255),
    "dark": (66, 42, 32, 255),
    "deep": (46, 30, 26, 255),
}
SAND = {
    "hi":   (246, 226, 170, 255),
    "base": (230, 204, 142, 255),
    "mid":  (206, 176, 116, 255),
    "dark": (172, 140, 92, 255),
    "deep": (132, 102, 70, 255),
}
DEEP_LAKE = {
    "foam": (200, 236, 250, 255),
    "hi":   (92, 166, 216, 255),
    "mid":  (52, 112, 172, 255),
    "base": (38, 88, 148, 255),
    "dark": (28, 66, 118, 255),
    "deep": (20, 46, 88, 255),
}
SHALLOW = {  # turquoise shoreline water
    "foam": (232, 252, 255, 255),
    "hi":   (150, 226, 232, 255),
    "mid":  (96, 196, 212, 255),
    "base": (72, 172, 196, 255),
    "dark": (52, 138, 168, 255),
    "deep": (38, 104, 134, 255),
}
BIRCH = {
    "hi":   (236, 206, 96, 255),
    "base": (214, 168, 64, 255),
    "mid":  (182, 128, 48, 255),
    "dark": (136, 90, 40, 255),
    "deep": (92, 58, 34, 255),
}
BARK_BIRCH = {
    "hi":   (244, 240, 226, 255),
    "base": (214, 208, 192, 255),
    "dark": (150, 142, 132, 255),
}
AUTUMN = {
    "hi":   (236, 150, 70, 255),
    "base": (204, 104, 50, 255),
    "mid":  (164, 72, 42, 255),
    "dark": (118, 48, 38, 255),
    "deep": (78, 34, 32, 255),
}
HAY = {
    "hi":   (246, 216, 120, 255),
    "base": (222, 184, 88, 255),
    "mid":  (190, 148, 64, 255),
    "dark": (146, 106, 48, 255),
    "deep": (100, 70, 38, 255),
}
PUMPKIN = {
    "hi":   (250, 164, 70, 255),
    "base": (230, 122, 44, 255),
    "dark": (172, 76, 34, 255),
}
RED_CAP = {
    "hi":   (232, 96, 84, 255),
    "base": (192, 56, 54, 255),
    "dark": (132, 34, 42, 255),
}

def h2t(x, y, seed=0, period=T):
    """Toroidal hash: identical on opposite tile edges -> seamless tiling."""
    return h2(int(x) % period, int(y) % period, seed)
