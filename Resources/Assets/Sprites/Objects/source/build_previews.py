"""Catalog sheet, in-world scale preview, and animated GIF previews for the object sprites."""
import os, json
from PIL import Image, ImageDraw, ImageFont

ROOT = "/workspace/qualia_out/objects"
FINAL = os.path.join(ROOT, "final")
PREV = os.path.join(ROOT, "previews")
os.makedirs(PREV, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

man = json.load(open(os.path.join(FINAL, "objects_manifest.json")))
files = man["files"]
CATS = [
    ("signs", "Signs"),
    ("chests_loot", "Chests & Loot"),
    ("containers", "Containers"),
    ("mechanisms_doors", "Mechanisms & Doors"),
    ("lights_shrines", "Lights & Shrines"),
    ("crystals_wild", "Crystals & Wild Sparks"),
]


def checker(w, h, a=(58, 56, 70), b=(66, 64, 80), s=16):
    im = Image.new("RGBA", (w, h), a + (255,))
    d = ImageDraw.Draw(im)
    for y in range(0, h, s):
        for x in range(0, w, s):
            if ((x // s) + (y // s)) % 2:
                d.rectangle([x, y, x + s - 1, y + s - 1], fill=b + (255,))
    return im


def catalog():
    S = 2
    cols = 7
    cw, ch = 196, 150 + 48
    margin = 24
    title_h = 70
    head_h = 40
    # compute height
    H = title_h
    for cat, _ in CATS:
        n = sum(1 for f in files if f["category"] == cat)
        H += head_h + ((n + cols - 1) // cols) * ch + 16
    W = margin * 2 + cols * cw
    sheet = checker(W, H)
    d = ImageDraw.Draw(sheet)
    ft = ImageFont.truetype(FONTB, 34)
    fh = ImageFont.truetype(FONTB, 24)
    fl = ImageFont.truetype(FONT, 13)
    fd = ImageFont.truetype(FONT, 12)
    d.text((margin, 18), "Qualia - Standalone Object Sprites (individual PNGs, 32px units) - 2x", font=ft, fill=(240, 236, 226))
    y = title_h
    for cat, label in CATS:
        items = [f for f in files if f["category"] == cat]
        d.rectangle([margin, y, W - margin, y + head_h - 8], fill=(44, 34, 50))
        d.text((margin + 12, y + 4), f"{label}  ({len(items)})", font=fh, fill=(255, 222, 140))
        y += head_h
        for i, f in enumerate(items):
            im = Image.open(os.path.join(FINAL, f["path"])).convert("RGBA")
            im2 = im.resize((im.width * S, im.height * S), Image.NEAREST)
            cx = margin + (i % cols) * cw
            cy = y + (i // cols) * ch
            # cell backdrop
            d.rectangle([cx + 4, cy + 2, cx + cw - 6, cy + 132], fill=(78, 76, 92), outline=(96, 92, 110))
            # bottom-align so ground lines match; sparks centered
            if f["animation_group"] and "wild_spark" in (f["animation_group"] or ""):
                py = cy + 2 + (130 - im2.height) // 2
            else:
                py = cy + 132 - 4 - im2.height
            px_ = cx + 4 + (cw - 10 - im2.width) // 2
            sheet.alpha_composite(im2, (px_, py))
            name = os.path.basename(f["path"])
            lines = [name]
            if d.textlength(name, font=fl) > cw - 12:
                stem = name[:-4]
                cut = stem.rfind("_")
                lines = [stem[:cut + 1], stem[cut + 1:] + ".png"]
            yy = cy + 136
            for ln in lines:
                tw = d.textlength(ln, font=fl)
                d.text((cx + (cw - tw) / 2, yy), ln, font=fl, fill=(236, 232, 224))
                yy += 15
            dim = f"{f['size'][0]}x{f['size'][1]}"
            tw = d.textlength(dim, font=fd)
            d.text((cx + (cw - tw) / 2, yy + 1), dim, font=fd, fill=(170, 200, 230))
        n = len(items)
        y += ((n + cols - 1) // cols) * ch + 16
    sheet.save(os.path.join(PREV, "objects_catalog_2x.png"))
    return sheet.size


def ground(kind, w, h):
    terr = Image.open("/workspace/qualia_out/tilesets/fantasy_town/final/town_terrain.png").convert("RGBA")
    # find grass/cobble tiles from json
    tj = json.load(open("/workspace/qualia_out/tilesets/fantasy_town/final/fantasy_town_tileset.json"))
    bg = tj["sheets"]["town_terrain.png"]["sections"]["base_ground"]
    t = bg["grass_variants"][0] if kind == "grass" else bg["cobble_variants"][0]
    tile = terr.crop((t["col"] * 32, t["row"] * 32, t["col"] * 32 + 32, t["row"] * 32 + 32))
    im = Image.new("RGBA", (w, h))
    for y in range(0, h, 32):
        for x in range(0, w, 32):
            im.paste(tile, (x, y))
    return im


def place(scene, rel, gx, gy):
    """Place object so its bottom-center ground point is (gx, gy)."""
    im = Image.open(os.path.join(FINAL, rel)).convert("RGBA")
    scene.alpha_composite(im, (int(gx - im.width / 2), int(gy - im.height + 2)))


def player(scene, gx, gy):
    ps = Image.open("/workspace/qualia_out/sprites/final/projector_sheet.png").convert("RGBA")
    fr = ps.crop((0, 0, 64, 64))
    scene.alpha_composite(fr, (int(gx - 32), int(gy - 58)))


def scale_preview():
    W, H = 640, 288
    sc = ground("grass", W, H)
    cob = ground("cobble", W, H)
    # cobble plaza band in the middle rows
    sc.paste(cob.crop((0, 96, W, 224)), (0, 96))
    # row 1 (grass, ground line y=88)
    g1 = 88
    row1 = ["signs/sign_wood.png", "signs/sign_directional.png", "signs/mailbox.png", "signs/sign_stone_milepost.png",
            "chests_loot/chest_wood_closed.png", "chests_loot/chest_wood_open.png", "chests_loot/chest_ornate_closed.png",
            "chests_loot/loot_pouch.png", "containers/pot_clay.png", "containers/barrel_wood.png"]
    xs = [30, 84, 138, 192, 246, 300, 354, 408, 462, 516]
    for r, x in zip(row1, xs):
        place(sc, r, x, g1)
    player(sc, 590, g1)
    # row 2 (cobble, ground y=216) tall objects
    g2 = 214
    row2 = ["signs/notice_board.png", "lights_shrines/lamp_post_lit.png", "mechanisms_doors/crystal_switch_on.png",
            "mechanisms_doors/door_wood_closed.png", "lights_shrines/brazier_lit_1.png", "lights_shrines/shrine_healing.png",
            "lights_shrines/well_stone.png", "mechanisms_doors/gate_iron_closed.png"]
    xs2 = [44, 100, 140, 184, 228, 284, 364, 452]
    for r, x in zip(row2, xs2):
        place(sc, r, x, g2)
    player(sc, 530, g2)
    place(sc, "crystals_wild/wild_spark_1.png", 590, g2 - 14)
    # row 3 (grass bottom, ground y=280)
    g3 = 282
    row3 = ["lights_shrines/campfire_lit_1.png", "mechanisms_doors/lever_off.png", "mechanisms_doors/lever_on.png",
            "crystals_wild/qualia_crystal_violet.png", "crystals_wild/qualia_crystal_teal.png",
            "crystals_wild/qualia_crystal_fire.png", "crystals_wild/qualia_crystal_earth.png",
            "containers/crate_wood.png", "containers/pushable_boulder.png", "chests_loot/chest_crystal_open.png",
            "mechanisms_doors/gate_fence_closed.png", "chests_loot/potion_red.png"]
    xs3 = [30, 84, 128, 176, 222, 268, 314, 362, 410, 460, 514, 570]
    for r, x in zip(row3, xs3):
        place(sc, r, x, g3)
    player(sc, 616, g3)
    sc1 = sc.copy()
    sc1.save(os.path.join(PREV, "objects_scale_preview_1x.png"))
    sc.resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(PREV, "objects_scale_preview_2x.png"))


def gif(frames, out, scale=3, dur=140):
    ims = [Image.open(os.path.join(FINAL, f)).convert("RGBA") for f in frames]
    out_frames = []
    for im in ims:
        bg = Image.new("RGBA", im.size, (96, 150, 80, 255))
        bg.alpha_composite(im)
        bg = bg.resize((im.width * scale, im.height * scale), Image.NEAREST).convert("RGB")
        out_frames.append(bg.quantize(colors=255, dither=Image.Dither.NONE))
    out_frames[0].save(os.path.join(PREV, out), save_all=True, append_images=out_frames[1:], duration=dur, loop=0)


if __name__ == "__main__":
    print("catalog", catalog())
    scale_preview()
    gif(["lights_shrines/campfire_lit_1.png", "lights_shrines/campfire_lit_2.png", "lights_shrines/campfire_lit_3.png",
         "lights_shrines/campfire_lit_2.png"], "campfire_3x.gif", 3, 130)
    gif(["crystals_wild/wild_spark_1.png", "crystals_wild/wild_spark_2.png", "crystals_wild/wild_spark_3.png",
         "crystals_wild/wild_spark_2.png"], "wild_spark_3x.gif", 3, 120)
    gif(["crystals_wild/wild_spark_rare_1.png", "crystals_wild/wild_spark_rare_2.png", "crystals_wild/wild_spark_rare_3.png",
         "crystals_wild/wild_spark_rare_2.png"], "wild_spark_rare_3x.gif", 3, 120)
    gif(["crystals_wild/wild_spark_large_1.png", "crystals_wild/wild_spark_large_2.png", "crystals_wild/wild_spark_large_3.png",
         "crystals_wild/wild_spark_large_2.png"], "wild_spark_large_3x.gif", 3, 120)
    gif(["lights_shrines/brazier_lit_1.png", "lights_shrines/brazier_lit_2.png"], "brazier_3x.gif", 3, 160)
    print(sorted(os.listdir(PREV)))
