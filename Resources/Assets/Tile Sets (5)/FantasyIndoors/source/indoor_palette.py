"""Shared Magi-Nation-inspired pixel-art palettes and helpers for Qualia Fantasy Indoors."""
import math
import numpy as np
from PIL import Image

T = 32  # Tile unit size (32x32)

# Core outline matching Fantasy Town & Qualia character sprites (~RGB(38,27,42))
OUTLINE = (38, 27, 42, 255)
OUTLINE_SOFT = (56, 42, 60, 255)
VOID_BG = (24, 19, 32, 255)       # Classic RPG indoor dark void
TRANSP = (0, 0, 0, 0)

# --- Indoor Floor Palettes ---
# Warm honey oak planks (homes & inns)
OAK = {
    "hi":   (218, 174, 114, 255),
    "base": (192, 144, 88, 255),
    "mid":  (166, 118, 68, 255),
    "dark": (132, 88, 50, 255),
    "seam": (96, 62, 38, 255),
}

# Darker walnut / tavern floorboards (shops & inn lobbies)
WALNUT = {
    "hi":   (154, 112, 78, 255),
    "base": (128, 88, 60, 255),
    "mid":  (104, 68, 46, 255),
    "dark": (80, 50, 36, 255),
    "seam": (56, 34, 28, 255),
}

# Dressed warm-grey stone flagstones (workshops & forge)
FLAGSTONE = {
    "hi":     (184, 188, 198, 255),
    "base":   (150, 156, 168, 255),
    "warm":   (160, 156, 148, 255),
    "mid":    (124, 130, 144, 255),
    "dark":   (96, 100, 116, 255),
    "mortar": (68, 70, 86, 255),
}

# Cozy kitchen checkerboard tiles
TILE_CREAM = {"hi": (246, 236, 214, 255), "base": (228, 214, 186, 255), "dark": (192, 176, 148, 255)}
TILE_TERRA = {"hi": (208, 120, 90, 255),  "base": (182, 92, 68, 255),   "dark": (140, 66, 52, 255)}
TILE_SAGE  = {"hi": (142, 172, 154, 255), "base": (110, 142, 126, 255), "dark": (80, 108, 96, 255)}
TILE_TAN   = {"hi": (206, 174, 132, 255), "base": (178, 144, 104, 255), "dark": (142, 110, 76, 255)}

# --- Wall & Architecture Palettes (harmonized with Fantasy Town) ---
PLASTER = {
    "hi":   (248, 240, 220, 255),
    "base": (234, 220, 194, 255),
    "mid":  (210, 192, 164, 255),
    "dark": (176, 154, 128, 255),
    "shd":  (142, 120, 102, 255),
}

TIMBER = {
    "hi":   (138, 92, 60, 255),
    "base": (106, 68, 44, 255),
    "dark": (76, 46, 34, 255),
    "deep": (48, 30, 28, 255),
}

WOOD = {
    "hi":   (204, 152, 98, 255),
    "base": (166, 114, 68, 255),
    "mid":  (132, 84, 48, 255),
    "dark": (96, 58, 36, 255),
    "deep": (62, 38, 28, 255),
}

STONE = {
    "hi":   (204, 204, 210, 255),
    "base": (170, 172, 180, 255),
    "mid":  (138, 140, 152, 255),
    "dark": (104, 106, 120, 255),
    "deep": (70, 70, 86, 255),
}

# --- Fabric, Rug, Glass, Fire & Crystal Palettes ---
RED_CLOTH = {
    "hi":   (232, 92, 84, 255),
    "base": (190, 56, 58, 255),
    "mid":  (156, 42, 48, 255),
    "dark": (118, 30, 40, 255),
}
TEAL_CLOTH = {
    "hi":   (96, 198, 188, 255),
    "base": (56, 148, 144, 255),
    "mid":  (42, 118, 120, 255),
    "dark": (30, 84, 92, 255),
}
BLUE_CLOTH = {
    "hi":   (126, 168, 224, 255),
    "base": (78, 122, 186, 255),
    "mid":  (54, 88, 146, 255),
    "dark": (38, 62, 108, 255),
}
PURPLE_CLOTH = {
    "hi":   (174, 106, 198, 255),
    "base": (128, 68, 154, 255),
    "dark": (84, 42, 108, 255),
}
CREAM_CLOTH = {
    "hi":   (252, 246, 232, 255),
    "base": (232, 220, 196, 255),
    "dark": (188, 172, 146, 255),
}
GOLD = {
    "hi":   (255, 240, 152, 255),
    "base": (232, 186, 68, 255),
    "dark": (176, 124, 38, 255),
}
IRON = {
    "hi":   (152, 158, 176, 255),
    "base": (102, 108, 126, 255),
    "dark": (62, 66, 82, 255),
}
FIRE = {
    "white":  (255, 250, 212, 255),
    "yellow": (255, 216, 84, 255),
    "orange": (242, 132, 48, 255),
    "red":    (196, 60, 46, 255),
}
DAYLIGHT = {
    "hi":   (218, 244, 255, 255),
    "base": (152, 210, 244, 255),
    "mid":  (102, 166, 218, 255),
}
GLASS = {
    "hi":   (228, 250, 255, 255),
    "base": (166, 222, 238, 255),
    "mid":  (114, 176, 202, 255),
    "dark": (74, 124, 154, 255),
}
CRYSTAL_V = {
    "hi":   (238, 198, 255, 255),
    "base": (182, 110, 238, 255),
    "mid":  (132, 68, 194, 255),
    "dark": (82, 40, 134, 255),
}
CRYSTAL_T = {
    "hi":   (198, 252, 246, 255),
    "base": (92, 214, 204, 255),
    "mid":  (48, 158, 158, 255),
    "dark": (30, 102, 114, 255),
}
CRYSTAL_A = {
    "hi":   (255, 240, 178, 255),
    "base": (244, 182, 66, 255),
    "mid":  (204, 124, 38, 255),
    "dark": (142, 74, 28, 255),
}
LEAF = {
    "hi":   (152, 210, 94, 255),
    "base": (102, 168, 72, 255),
    "mid":  (68, 130, 58, 255),
    "dark": (46, 94, 48, 255),
}

def h2(x, y, seed=0):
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

def add_outline(im, col=OUTLINE):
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
    arr = np.array(im)
    mask = arr[:, :, 3] >= thresh
    arr[~mask] = (0, 0, 0, 0)
    arr[mask, 3] = 255
    return Image.fromarray(arr, "RGBA")

def paste_tile(sheet, tile, col, row):
    sheet.paste(tile, (col * T, row * T), tile)

def paste_tile_opaque(sheet, tile, col, row):
    sheet.paste(tile, (col * T, row * T))

def dither_shadow_rect(im, x0, y0, x1, y1, col=(34, 28, 44, 255)):
    for y in range(max(0, int(y0)), min(im.height, int(y1))):
        for x in range(max(0, int(x0)), min(im.width, int(x1))):
            if (x + y) % 2 == 0 and im.getpixel((x, y))[3] == 0:
                im.putpixel((x, y), col)

def dither_shadow_ellipse(im, cx, cy, rx, ry, col=(34, 28, 44, 255)):
    for y in range(max(0, int(cy - ry - 1)), min(im.height, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(im.width, int(cx + rx + 2))):
            if (x + y) % 2 == 0:
                dx = (x + 0.5 - cx) / max(0.01, rx)
                dy = (y + 0.5 - cy) / max(0.01, ry)
                if dx * dx + dy * dy <= 1.0 and im.getpixel((x, y))[3] == 0:
                    im.putpixel((x, y), col)
