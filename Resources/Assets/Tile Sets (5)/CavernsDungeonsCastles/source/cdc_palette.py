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
# CDC additions (caverns, dungeons, castles, entrances)
# ======================================================================
import os
VOID_BG = (24, 19, 32, 255)        # indoor dark void (same as Fantasy Indoors)
CAVE_VOID = (20, 16, 28, 255)      # deep cave darkness
CHASM = {
    "rim":  (44, 36, 54, 255),
    "base": (26, 21, 34, 255),
    "deep": (14, 11, 20, 255),
}
# Rough rocky cavern floor (cool grey-brown stone)
ROCK = {
    "hi":   (150, 146, 150, 255),
    "base": (118, 114, 120, 255),
    "mid":  (98, 94, 102, 255),
    "dark": (74, 70, 80, 255),
    "deep": (52, 48, 60, 255),
}
# Damp dark-slate cave floor
SLATE = {
    "hi":   (104, 112, 132, 255),
    "base": (78, 86, 106, 255),
    "mid":  (64, 70, 90, 255),
    "dark": (48, 52, 70, 255),
    "deep": (34, 36, 52, 255),
}
# Glowing crystal-blue subterranean pool
POOL = {
    "foam": (214, 252, 255, 255),
    "hi":   (120, 226, 240, 255),
    "mid":  (62, 178, 210, 255),
    "base": (40, 138, 184, 255),
    "dark": (28, 98, 146, 255),
    "deep": (20, 64, 108, 255),
    "glow": (170, 246, 255, 255),
}
MOSS = {
    "hi":   (120, 168, 84, 255),
    "base": (86, 132, 66, 255),
    "dark": (56, 92, 50, 255),
}
# Dark dungeon stone
DUNGEON = {
    "hi":   (128, 126, 142, 255),
    "base": (98, 96, 114, 255),
    "mid":  (78, 76, 94, 255),
    "dark": (56, 54, 72, 255),
    "deep": (38, 36, 52, 255),
    "mortar": (44, 40, 56, 255),
}
# Light castle ashlar
ASHLAR = {
    "hi":   (226, 222, 214, 255),
    "base": (196, 192, 188, 255),
    "mid":  (166, 162, 164, 255),
    "dark": (128, 124, 132, 255),
    "deep": (88, 84, 98, 255),
    "mortar": (104, 100, 112, 255),
}
MARBLE = {
    "hi":   (236, 234, 232, 255),
    "base": (210, 208, 210, 255),
    "mid":  (184, 184, 192, 255),
    "dark": (150, 150, 164, 255),
    "seam": (128, 128, 144, 255),
}
SAPPHIRE = {
    "hi":   (96, 120, 206, 255),
    "base": (62, 82, 168, 255),
    "mid":  (48, 62, 136, 255),
    "dark": (34, 42, 100, 255),
}
SILVER = {
    "hi":   (236, 240, 248, 255),
    "base": (196, 202, 216, 255),
    "dark": (140, 146, 166, 255),
}
CRIMSON = {
    "hi":   (206, 62, 70, 255),
    "base": (166, 40, 52, 255),
    "mid":  (136, 30, 44, 255),
    "dark": (98, 22, 36, 255),
}
FLAME = {
    "core": (255, 250, 210, 255),
    "hi":   (255, 226, 110, 255),
    "mid":  (250, 166, 52, 255),
    "low":  (226, 96, 36, 255),
}
BONE = {
    "hi":   (236, 230, 210, 255),
    "base": (204, 196, 172, 255),
    "dark": (150, 140, 120, 255),
}

def town_grass(variant=0):
    """Pixel-identical base meadow grass tile copied from town_terrain.png (read-only)."""
    p = "/workspace/qualia_out/tilesets/fantasy_town/final/town_terrain.png"
    sheet = Image.open(p).convert("RGBA")
    return sheet.crop((variant * T, 0, variant * T + T, T))

def town_dirt():
    p = "/workspace/qualia_out/tilesets/fantasy_town/final/town_terrain.png"
    sheet = Image.open(p).convert("RGBA")
    return sheet.crop((4 * T, 0, 5 * T, T))

def periodic_noise(x, y, seed, period=T):
    """Value noise that is strictly periodic with the given period."""
    return h2(x % period, y % period, seed)
