"""Standalone object sprites: mechanisms & doors, lights & shrines, crystals & wild sparks."""
from objlib import *  # noqa
import build_props_town as TP


# =====================================================================
# MECHANISMS & DOORS
# =====================================================================
def lever(on):
    o = canvas(32, 32)
    # stone base block
    rect(o, 7, 21, 25, 29, STONE["base"])
    hline(o, 7, 25, 21, STONE["hi"]); vline(o, 7, 21, 29, STONE["hi"])
    hline(o, 7, 25, 28, STONE["dark"]); vline(o, 24, 21, 29, STONE["dark"])
    rect(o, 10, 19, 22, 22, STONE["mid"]); hline(o, 10, 22, 19, STONE["hi"])
    # slot
    rect(o, 12, 19, 20, 21, STONE["deep"])
    # handle: off = leaning left, on = leaning right
    if not on:
        tip = (8, 6)
    else:
        tip = (24, 6)
    line(o, 16, 20, tip[0], tip[1] + 2, WOOD["base"], 2)
    line(o, 16, 20, tip[0] + (1 if not on else -1), tip[1] + 2, WOOD["hi"], 1)
    # knob
    ellipse(o, tip[0], tip[1], 3, 3, RED_CLOTH["base"])
    px(o, tip[0] - 1, tip[1] - 1, RED_CLOTH["hi"]); px(o, tip[0] + 1, tip[1] + 1, RED_CLOTH["dark"])
    # pivot bolt
    px(o, 16, 20, IRON["hi"])
    return finish(o, (16, 28, 11, 2))


def pressure_plate(down):
    o = canvas(32, 32)
    # outer stone frame on the floor (top-down-ish, slight 3/4)
    rect(o, 3, 6, 29, 27, STONE["dark"])
    rect(o, 4, 6, 28, 25, STONE["mid"])
    hline(o, 4, 28, 6, STONE["base"])
    if not down:
        rect(o, 7, 8, 25, 22, STONE["base"])
        hline(o, 7, 25, 8, STONE["hi"]); vline(o, 7, 8, 22, STONE["hi"])
        rect(o, 7, 22, 25, 24, STONE["dark"])  # front thickness
        hline(o, 8, 24, 22, STONE["mid"])
    else:
        rect(o, 7, 10, 25, 23, STONE["dark"])
        hline(o, 7, 25, 10, STONE["dark"])
        rect(o, 7, 8, 25, 10, STONE["deep"])  # shadow in the recess
        hline(o, 7, 25, 23, STONE["base"])
    # rune mark
    cy = 15 if not down else 16
    rc = CRYSTAL_T["base"] if not down else CRYSTAL_T["hi"]
    line(o, 16, cy - 3, 19, cy, rc); line(o, 19, cy, 16, cy + 3, rc)
    line(o, 16, cy + 3, 13, cy, rc); line(o, 13, cy, 16, cy - 3, rc)
    return finish(o, None)


def crystal_switch(on):
    o = canvas(32, 64)
    # base
    rect(o, 6, 54, 26, 61, STONE["mid"]); hline(o, 6, 26, 54, STONE["base"])
    rect(o, 8, 50, 24, 55, STONE["base"]); hline(o, 8, 24, 50, STONE["hi"])
    # pillar
    rect(o, 10, 20, 22, 51, STONE["base"])
    vline(o, 10, 20, 51, STONE["hi"]); vline(o, 11, 20, 51, STONE["hi"])
    rect(o, 19, 20, 22, 51, STONE["mid"]); vline(o, 21, 20, 51, STONE["dark"])
    # capital
    rect(o, 8, 17, 24, 21, STONE["base"]); hline(o, 8, 24, 17, STONE["hi"])
    # runes on the shaft
    rc = CRYSTAL_V["hi"] if on else STONE["dark"]
    for ry in (27, 35, 43):
        line(o, 16, ry - 2, 18, ry, rc); line(o, 18, ry, 16, ry + 2, rc)
        line(o, 16, ry + 2, 14, ry, rc); line(o, 14, ry, 16, ry - 2, rc)
    # orb in a cradle
    rect(o, 11, 14, 21, 18, STONE["mid"])
    if on:
        ellipse(o, 16, 10, 7, 7, CRYSTAL_V["mid"])
        ellipse(o, 16, 10, 6, 6, CRYSTAL_V["base"])
        ellipse(o, 14, 8, 3, 3, CRYSTAL_V["hi"])
        px(o, 13, 7, WHITE)
        # sparkles
        for sx, sy in [(5, 6), (27, 9), (25, 2)]:
            px(o, sx, sy, CRYSTAL_V["hi"]); px(o, sx - 1, sy, CRYSTAL_V["base"]); px(o, sx + 1, sy, CRYSTAL_V["base"])
            px(o, sx, sy - 1, CRYSTAL_V["base"]); px(o, sx, sy + 1, CRYSTAL_V["base"])
    else:
        ellipse(o, 16, 10, 6, 6, (96, 80, 116, 255))
        ellipse(o, 14, 8, 3, 3, (130, 112, 150, 255))
    return finish(o, (16, 60, 12, 3))


def door_wood(opened):
    o = canvas(32, 64)
    # stone frame
    rect(o, 2, 4, 30, 62, STONE["mid"])
    rect(o, 3, 5, 29, 62, STONE["base"])
    # arched top
    ellipse(o, 16, 8, 13, 6, STONE["base"])
    hline(o, 3, 29, 5, STONE["hi"])
    if not opened:
        # door leaf
        rect(o, 6, 10, 26, 61, WOOD["base"])
        ellipse(o, 16, 11, 10, 5, WOOD["base"])
        for x in (11, 16, 21):
            vline(o, x, 8, 61, WOOD["mid"])
        vline(o, 7, 12, 60, WOOD["hi"])
        # iron straps
        for sy in (18, 50):
            rect(o, 6, sy, 26, sy + 3, IRON["dark"])
            hline(o, 6, 26, sy, IRON["base"])
            for nx in (8, 23):
                px(o, nx, sy + 1, IRON["hi"])
        # ring handle
        ellipse(o, 22, 36, 2, 3, GOLD["base"]); px(o, 22, 36, WOOD["dark"])
        # arch highlight
        hline(o, 10, 22, 7, WOOD["hi"])
    else:
        # dark interior
        rect(o, 6, 10, 26, 61, (26, 18, 28, 255))
        ellipse(o, 16, 11, 10, 5, (26, 18, 28, 255))
        # floor glimpse at the bottom
        rect(o, 8, 54, 24, 61, (58, 44, 50, 255))
        hline(o, 8, 24, 54, (76, 58, 60, 255))
        # door leaf swung open to the left, foreshortened
        poly(o, [(6, 10), (12, 13), (12, 58), (6, 61)], WOOD["dark"])
        poly(o, [(7, 12), (10, 14), (10, 57), (7, 59)], WOOD["mid"])
        line(o, 8, 20, 10, 21, IRON["dark"]); line(o, 8, 50, 10, 50, IRON["dark"])
    # threshold step
    rect(o, 3, 60, 29, 62, STONE["mid"]); hline(o, 3, 29, 60, STONE["hi"])
    return finish(o, None)


def gate_fence(opened):
    o = canvas(32, 32)
    # fence posts on both sides
    for px0 in (1, 28):
        rect(o, px0, 8, px0 + 3, 30, WOOD["base"]); vline(o, px0, 8, 30, WOOD["hi"]); vline(o, px0 + 2, 8, 30, WOOD["dark"])
        px(o, px0 + 1, 7, WOOD["hi"])
    if not opened:
        # rails
        rect(o, 4, 13, 28, 16, WOOD["base"]); hline(o, 4, 28, 13, WOOD["hi"])
        rect(o, 4, 23, 28, 26, WOOD["base"]); hline(o, 4, 28, 23, WOOD["hi"])
        # pickets
        for x in range(5, 28, 4):
            rect(o, x, 10, x + 2, 29, WOOD["mid"]); vline(o, x, 10, 29, WOOD["hi"])
            px(o, x, 9, WOOD["hi"])
        # diagonal brace
        line(o, 5, 25, 26, 14, WOOD["dark"])
        # latch
        rect(o, 24, 17, 28, 19, IRON["base"])
    else:
        # gate swung toward viewer on left hinge, foreshortened: drawn as narrow panel angled
        poly(o, [(4, 13), (13, 17), (13, 30), (4, 26)], WOOD["mid"])
        line(o, 4, 13, 13, 17, WOOD["hi"])
        for k in range(3):
            line(o, 6 + k * 3, 14 + k, 6 + k * 3, 27 + k, WOOD["dark"])
        # rails of the open gate
        line(o, 4, 16, 13, 20, WOOD["base"]); line(o, 4, 23, 13, 27, WOOD["base"])
    return finish(o, (16, 29, 15, 2))


def gate_iron(opened):
    o = canvas(64, 64)
    # stone pillars
    for px0 in (2, 54):
        rect(o, px0, 10, px0 + 8, 61, STONE["base"])
        vline(o, px0, 10, 61, STONE["hi"]); vline(o, px0 + 1, 10, 61, STONE["hi"])
        rect(o, px0 + 6, 10, px0 + 8, 61, STONE["dark"])
        for yy in range(18, 60, 9):
            hline(o, px0, px0 + 8, yy, STONE["mid"])
        rect(o, px0 - 1, 6, px0 + 9, 11, STONE["mid"]); hline(o, px0 - 1, px0 + 9, 6, STONE["hi"])
        px(o, px0 + 3, 4, STONE["base"]); px(o, px0 + 4, 4, STONE["base"])
    if not opened:
        # arched top rail
        for x in range(10, 54):
            t = (x - 32) / 22
            y = int(round(16 - 8 * (1 - t * t)))
            px(o, x, y, IRON["base"]); px(o, x, y + 1, IRON["dark"])
            if x < 30:
                px(o, x, y, IRON["hi"])
        # horizontal rails
        for ry in (22, 54):
            rect(o, 10, ry, 54, ry + 2, IRON["base"]); hline(o, 10, 54, ry, IRON["hi"])
        # vertical bars with spear tips
        for bx in range(12, 53, 5):
            rect(o, bx, 12, bx + 2, 60, IRON["base"]); vline(o, bx, 12, 60, IRON["hi"])
            t = (bx - 32) / 22
            top = int(round(16 - 8 * (1 - t * t))) - 3
            px(o, bx, top + 1, IRON["base"]); px(o, bx + 1, top + 1, IRON["base"])
            px(o, bx, top, IRON["hi"])
        # central ornament / lock
        ellipse(o, 32, 36, 5, 6, IRON["dark"])
        ellipse(o, 32, 36, 3, 4, GOLD["base"]); px(o, 31, 34, GOLD["hi"])
        px(o, 32, 37, OUTLINE)
    else:
        # both leaves swung back: foreshortened panels near the pillars
        for side in (0, 1):
            if side == 0:
                xa, xb = 10, 20
            else:
                xa, xb = 44, 54
            poly(o, [(xa, 14), (xb, 10), (xb, 58), (xa, 60)] if side == 0 else [(xa, 10), (xb, 14), (xb, 60), (xa, 58)], IRON["dark"])
            for k in range(3):
                x = xa + 2 + k * 3
                vline(o, x, 13, 58, IRON["base"])
            if side == 0:
                line(o, xa, 24, xb, 21, IRON["hi"]); line(o, xa, 52, xb, 50, IRON["base"])
            else:
                line(o, xa, 21, xb, 24, IRON["hi"]); line(o, xa, 50, xb, 52, IRON["base"])
    return finish(o, (32, 60, 30, 3))


# =====================================================================
# LIGHTS & SHRINES
# =====================================================================
def _flame(o, cx, base_y, h, w, frame, pal=FIRE_C):
    """Teardrop flame. frame shifts the tip and inner tongue."""
    tip_dx = [0, -2, 2, -1][frame % 4]
    for y in range(base_y - h, base_y + 1):
        t = (base_y - y) / h  # 0 at base, 1 at tip
        if t < 0.55:
            hw = w * (1 - 0.35 * (t / 0.55))
        else:
            hw = w * 0.65 * (1 - (t - 0.55) / 0.45)
        hw = max(0, hw)
        shift = tip_dx * max(0.0, (t - 0.3) / 0.7)
        for x in range(int(math.floor(cx + shift - hw)), int(math.ceil(cx + shift + hw)) + 1):
            if abs(x - (cx + shift)) <= hw + 0.01:
                px(o, x, y, pal["base"])
    # outer darker edge on right
    for y in range(base_y - h, base_y + 1):
        for x in range(cx + 1, o.width):
            if o.getpixel((x, y))[:3] == pal["base"][:3] and (x + 1 >= o.width or o.getpixel((x + 1, y))[3] == 0):
                px(o, x, y, pal["mid"])
    # inner tongue
    ih = int(h * 0.6)
    iw = w * 0.5
    idx = [0, 1, -1, 1][frame % 4]
    for y in range(base_y - ih, base_y + 1):
        t = (base_y - y) / max(1, ih)
        hw = iw * (1 - t)
        for x in range(int(math.floor(cx + idx * t - hw)), int(math.ceil(cx + idx * t + hw)) + 1):
            px(o, x, y, pal["hi"])
    ellipse(o, cx, base_y - 1, max(1, iw * 0.6), max(1, ih * 0.35), pal["core"])


def campfire(frame):
    """frame: None = unlit, else 0..2 lit."""
    o = canvas(32, 32)
    # stone ring
    for sx, sy in [(5, 25), (9, 27), (15, 28), (21, 27), (26, 25), (7, 22), (25, 22)]:
        ellipse(o, sx, sy, 3, 2, STONE["base"]); px(o, sx - 1, sy - 1, STONE["hi"])
    # crossed logs
    line(o, 8, 26, 23, 21, WOOD["dark"], 3)
    line(o, 8, 21, 23, 26, WOOD["base"], 3)
    line(o, 9, 20, 22, 25, WOOD["hi"], 1)
    px(o, 8, 26, WOOD["hi"]); px(o, 23, 26, TIMBER["hi"])
    if frame is None:
        # charred log tops & a little ash
        px(o, 15, 22, TIMBER["deep"]); px(o, 17, 23, TIMBER["deep"])
    else:
        _flame(o, 16, 24, 17 + [0, 2, -1][frame], 6, frame)
        # small side flame
        if frame == 1:
            px(o, 22, 17, FIRE_C["hi"])
        if frame == 2:
            px(o, 10, 15, FIRE_C["base"])
    return finish(o, (16, 28, 13, 3))


def brazier(frame):
    o = canvas(32, 64)
    # tripod legs
    line(o, 15, 44, 8, 61, IRON["dark"], 2)
    line(o, 17, 44, 24, 61, IRON["dark"], 2)
    rect(o, 15, 42, 18, 60, IRON["base"]); vline(o, 15, 42, 60, IRON["hi"])
    rect(o, 12, 58, 21, 61, IRON["dark"])
    # bowl
    ellipse(o, 16, 36, 12, 5, IRON["base"])
    rect(o, 4, 32, 28, 37, IRON["base"])
    hline(o, 4, 28, 32, IRON["hi"])
    rect(o, 22, 33, 28, 38, IRON["dark"])
    ellipse(o, 16, 41, 8, 3, IRON["dark"])
    # bowl rim
    ellipse(o, 16, 32, 12, 3, IRON["dark"])
    ellipse(o, 16, 32, 10, 2, TIMBER["deep"] if frame is None else FIRE_C["dark"])
    if frame is not None:
        _flame(o, 16, 32, 24 + [0, 3][frame], 8, frame + 1)
        if frame == 1:
            px(o, 24, 14, FIRE_C["hi"]); px(o, 7, 20, FIRE_C["base"])
        else:
            px(o, 8, 12, FIRE_C["hi"]); px(o, 25, 22, FIRE_C["base"])
    else:
        # cold coals
        for cx, cy in [(12, 32), (16, 31), (20, 32)]:
            px(o, cx, cy, IRON["hi"])
    return finish(o, (16, 61, 11, 2))


def lamp_post(lit):
    im = TP.make_lamp_post(lit=lit).copy()
    return enforce_hard_alpha(im)


def shrine_healing():
    o = canvas(64, 64)
    # stepped base
    rect(o, 8, 54, 56, 61, STONE["mid"]); hline(o, 8, 56, 54, STONE["hi"])
    rect(o, 12, 49, 52, 55, STONE["base"]); hline(o, 12, 52, 49, STONE["hi"])
    # side pillars
    for px0 in (13, 46):
        rect(o, px0, 18, px0 + 5, 50, STONE["base"])
        vline(o, px0, 18, 50, STONE["hi"]); vline(o, px0 + 4, 18, 50, STONE["dark"])
    # back slab
    rect(o, 18, 20, 46, 50, STONE["mid"])
    rect(o, 20, 22, 44, 48, STONE["base"])
    # arched pediment
    for y in range(6, 20):
        hw = min(24, (y - 6) * 2 + 8)
        for dx in range(-hw, hw + 1):
            px(o, 32 + dx, y, STONE["base"] if abs(dx) < hw - 1 else STONE["mid"])
    hline(o, 8, 56, 19, STONE["hi"])
    rect(o, 8, 18, 56, 21, STONE["mid"]); hline(o, 8, 56, 18, STONE["hi"])
    # gold trim on pediment
    px(o, 32, 4, GOLD["hi"]); rect(o, 31, 5, 34, 7, GOLD["base"])
    # glowing teal crystal floating in the niche
    for y in range(25, 43):
        t = y - 25
        hw = min(5, t // 2 + 1) if t < 10 else max(1, 5 - (t - 10) // 2)
        for dx in range(-hw, hw + 1):
            col = CRYSTAL_T["hi"] if dx < -1 else (CRYSTAL_T["base"] if dx <= 2 else CRYSTAL_T["mid"])
            px(o, 32 + dx, y, col)
    px(o, 30, 30, WHITE)
    # small altar bowl with gold rim
    rect(o, 24, 43, 40, 48, STONE["hi"]); hline(o, 24, 40, 43, GOLD["base"])
    ellipse(o, 32, 43, 7, 2, GOLD["dark"])
    ellipse(o, 32, 43, 5, 1, CRYSTAL_T["hi"])
    # sparkles
    for sx, sy in [(24, 28), (40, 32), (38, 25)]:
        px(o, sx, sy, CRYSTAL_T["hi"]); px(o, sx - 1, sy, CRYSTAL_T["base"]); px(o, sx + 1, sy, CRYSTAL_T["base"])
        px(o, sx, sy - 1, CRYSTAL_T["base"]); px(o, sx, sy + 1, CRYSTAL_T["base"])
    # gold emblem on base
    rect(o, 30, 56, 34, 59, GOLD["base"]); px(o, 31, 56, GOLD["hi"])
    return finish(o, (32, 60, 26, 3))


def well_stone():
    return enforce_hard_alpha(TP.make_wishing_well().copy())


# =====================================================================
# CRYSTALS & WILD SPARKS
# =====================================================================
def _shard(o, bx, by, h, w, lean, pal):
    """Crystal shard growing from base (bx, by) upward, tip leaning by lean."""
    for i in range(h):
        t = i / max(1, h - 1)  # 0 base -> 1 tip
        y = by - i
        cx = bx + lean * t
        if t < 0.7:
            hw = w
        else:
            hw = w * (1 - (t - 0.7) / 0.3)
        x0 = int(round(cx - hw)); x1 = int(round(cx + hw))
        for x in range(x0, x1 + 1):
            if x < cx - hw * 0.3:
                c = pal["hi"] if i > 1 else pal["base"]
            elif x <= cx + hw * 0.35:
                c = pal["base"]
            else:
                c = pal["mid"]
            px(o, x, y, c)
        if i == h - 1:
            px(o, int(round(cx)), y, pal["hi"])


def qualia_crystal(pal, seed=0):
    o = canvas(32, 32)
    # rocky base
    ellipse(o, 16, 27, 11, 3, STONE["dark"])
    ellipse(o, 15, 26, 9, 2, STONE["mid"])
    _shard(o, 9, 26, 12, 2, -2, pal)
    _shard(o, 23, 26, 14, 2, 2, pal)
    _shard(o, 16, 27, 22, 3, 1, pal)
    # sparkle
    sx, sy = 25, 8
    px(o, sx, sy, WHITE); px(o, sx - 1, sy, pal["hi"]); px(o, sx + 1, sy, pal["hi"])
    px(o, sx, sy - 1, pal["hi"]); px(o, sx, sy + 1, pal["hi"])
    return finish(o, (16, 28, 12, 2))


def _star(o, cx, cy, r_long, r_short, r_diag, pal, rot=0):
    """4-point sparkle star with diagonal shorter points."""
    pts = []
    for k in range(8):
        ang = rot + k * math.pi / 4
        if k % 2 == 0:
            r = r_long if k % 4 == 0 else r_short
        else:
            r = r_diag
        pts.append((cx + r * math.sin(ang), cy - r * math.cos(ang)))
    poly(o, pts, pal["base"])
    # inner lighter core
    pts2 = [(cx + (x - cx) * 0.55, cy + (y - cy) * 0.55) for x, y in pts]
    poly(o, pts2, pal["hi"])
    ellipse(o, cx, cy, max(1.5, r_diag * 0.45), max(1.5, r_diag * 0.45), pal["core"])
    # shade lower-right
    for y in range(o.height):
        for x in range(o.width):
            if o.getpixel((x, y))[:3] == pal["base"][:3] and (x - cx) + (y - cy) > r_short * 0.6:
                px(o, x, y, pal["mid"])


def wild_spark(frame, pal=SPARK, size=32, scale=1.0):
    o = canvas(size, size)
    c = size / 2
    R = size * 0.44 * scale
    if frame == 0:
        _star(o, c, c, R, R * 0.8, R * 0.32, pal, 0)
    elif frame == 1:
        _star(o, c, c, R * 0.92, R * 0.72, R * 0.42, pal, math.pi / 4 * 0.0)
        # twinkle bits
    else:
        _star(o, c, c, R * 0.8, R * 0.64, R * 0.5, pal, 0)
    # little orbiting sparkles that move per frame
    orbit = [(0.0, -1.0), (0.9, 0.5), (-0.9, 0.5)][frame % 3]
    sx = int(round(c + orbit[0] * size * 0.40 + (size * 0.0)))
    sy = int(round(c + orbit[1] * size * 0.40))
    for dx, dy in [(0, 0)]:
        px(o, sx, sy, pal["hi"])
    orbit2 = [(0.85, -0.6), (-0.85, -0.6), (0.0, 0.95)][frame % 3]
    sx2 = int(round(c + orbit2[0] * size * 0.42)); sy2 = int(round(c + orbit2[1] * size * 0.42))
    px(o, sx2, sy2, pal["core"]); 
    if size >= 64:
        for ddx, ddy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            px(o, sx2 + ddx, sy2 + ddy, pal["hi"])
    return finish(o, None)


def qualia_crystal_generic():
    """Clear/white generic Qualia crystal cluster."""
    return qualia_crystal(SILVER)
