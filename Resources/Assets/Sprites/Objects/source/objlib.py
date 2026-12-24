"""Shared drawing helpers for Qualia standalone object sprites.
Reuses the fantasy town palette + outline (read-only import)."""
import sys, math
sys.path.insert(0, "/workspace/qualia_out/tilesets/fantasy_town/source")
from palette import *  # noqa
from PIL import Image, ImageDraw

CLAY = {"hi": (226, 146, 100, 255), "base": (192, 104, 66, 255), "mid": (154, 76, 50, 255),
        "dark": (112, 52, 40, 255), "deep": (74, 36, 34, 255)}
LEATHER = {"hi": (176, 118, 70, 255), "base": (140, 88, 50, 255), "mid": (108, 64, 38, 255),
           "dark": (76, 44, 30, 255)}
SILVER = {"hi": (240, 244, 252, 255), "base": (196, 204, 220, 255), "mid": (150, 158, 180, 255),
          "dark": (100, 106, 130, 255)}
FIRE_C = {"core": (255, 252, 214, 255), "hi": (255, 226, 110, 255), "base": (250, 160, 52, 255),
          "mid": (232, 100, 40, 255), "dark": (180, 52, 36, 255)}
EARTH_C = {"hi": (255, 240, 160, 255), "base": (240, 196, 52, 255), "mid": (196, 146, 34, 255),
           "dark": (140, 98, 28, 255)}
FIRE_CR = {"hi": (255, 176, 150, 255), "base": (236, 78, 56, 255), "mid": (186, 42, 44, 255),
           "dark": (124, 26, 40, 255)}
SPARK = {"core": (244, 255, 255, 255), "hi": (170, 246, 250, 255), "base": (86, 206, 236, 255),
         "mid": (52, 146, 214, 255), "dark": (40, 92, 170, 255)}
SPARK_RARE = {"core": (255, 240, 250, 255), "hi": (255, 150, 200, 255), "base": (236, 70, 120, 255),
              "mid": (190, 40, 96, 255), "dark": (130, 26, 76, 255)}
BLUE_POT = {"hi": (170, 214, 255, 255), "base": (80, 140, 230, 255), "mid": (50, 96, 186, 255),
            "dark": (34, 60, 130, 255)}
RED_POT = {"hi": (255, 150, 140, 255), "base": (222, 62, 66, 255), "mid": (176, 38, 52, 255),
           "dark": (120, 24, 44, 255)}
ROPE = {"hi": (236, 214, 160, 255), "base": (206, 176, 116, 255), "dark": (150, 118, 72, 255)}
WHITE = (255, 255, 255, 255)


def canvas(w, h):
    return Image.new("RGBA", (w, h), TRANSP)


def poly(im, pts, col):
    ImageDraw.Draw(im).polygon([(int(x), int(y)) for x, y in pts], fill=col)


def ellipse(im, cx, cy, rx, ry, col):
    fill_ellipse(im, cx, cy, rx, ry, col)


def line(im, x0, y0, x1, y1, col, wdt=1):
    ImageDraw.Draw(im).line([(int(x0), int(y0)), (int(x1), int(y1))], fill=col, width=wdt)


def ground_shadow(im, cx, cy, rx, ry):
    dither_shadow_ellipse(im, cx, cy, rx, ry, col=(34, 30, 46, 255))


def finish(obj, shadow=None):
    """Outline the object layer and composite it over an optional dithered ground shadow.
    shadow = (cx, cy, rx, ry) or None."""
    im = canvas(*obj.size)
    if shadow is not None:
        ground_shadow(im, *shadow)
    o = add_outline(obj, OUTLINE)
    im.alpha_composite(o)
    return enforce_hard_alpha(im)


def shade_cylinder_v(im, x0, x1, y0, y1, pal, keys=("hi", "base", "mid", "dark")):
    """Vertical bands across x0..x1-1 giving a rounded cylinder look (light from left)."""
    w = x1 - x0
    for x in range(x0, x1):
        t = (x - x0) / max(1, w - 1)
        if t < 0.12:
            c = pal[keys[2]]
        elif t < 0.38:
            c = pal[keys[0]]
        elif t < 0.72:
            c = pal[keys[1]]
        elif t < 0.9:
            c = pal[keys[2]]
        else:
            c = pal[keys[3]]
        vline(im, x, y0, y1, c)
