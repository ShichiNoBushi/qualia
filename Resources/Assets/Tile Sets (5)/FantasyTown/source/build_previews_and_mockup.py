"""Generate final/fantasy_town_tileset.json, labeled 2x previews, and the 18x13 Sample Town Mockup."""
import json
from PIL import Image, ImageDraw, ImageFont

T = 32
BASE = "/workspace/qualia_out/tilesets/fantasy_town"

terrain = Image.open(f"{BASE}/final/town_terrain.png").convert("RGBA")
buildings = Image.open(f"{BASE}/final/town_buildings.png").convert("RGBA")
props = Image.open(f"{BASE}/final/town_props.png").convert("RGBA")

def tile(sheet, c, r, w=1, h=1):
    return sheet.crop((c * T, r * T, (c + w) * T, (r + h) * T))

def put(canvas, sheet, sc, sr, dc, dr, w=1, h=1):
    t = tile(sheet, sc, sr, w, h)
    canvas.paste(t, (dc * T, dr * T), t)

def put_opaque(canvas, sheet, sc, sr, dc, dr, w=1, h=1):
    t = tile(sheet, sc, sr, w, h)
    canvas.paste(t, (dc * T, dr * T))

# ==============================================================================
# 1. JSON MANIFEST (fantasy_town_tileset.json)
# ==============================================================================

manifest = {
    "name": "Qualia Fantasy Town Tileset",
    "tile_size": [32, 32],
    "style": "Magi-Nation (GBC) inspired full-color 3/4 top-down RPG pixel art, dark plum-charcoal outlines matching Qualia character sprites",
    "godot4_setup": {
        "engine_version_observed": "Godot 4.7 (config_version=5, Nearest default_texture_filter=0)",
        "recommended_nodes": [
            "GroundTileMap (TileMapLayer) — use town_terrain.png (z_index 0, no Y-sort)",
            "ObjectsTileMap (TileMapLayer under YSort) — use town_buildings.png & town_props.png (y_sort_enabled=true)"
        ],
        "atlas_source_settings": {
            "texture_region_size": [32, 32],
            "tile_size": [32, 32],
            "terrain_set_mode": "Match Corners and Sides (3x3 minimal): each transition set provides a 3x3 outer block + 2x2 inner corners (13 tiles) with exact 8px border continuity."
        }
    },
    "sheets": {
        "town_terrain.png": {
            "size_px": list(terrain.size),
            "grid": [16, 10],
            "sections": {
                "base_ground": {
                    "grass_variants": [{"col": i, "row": 0, "w": 1, "h": 1, "name": n} for i, n in enumerate(["grass_plain", "grass_tufts", "grass_wildflowers", "grass_clover"])],
                    "dirt_variants": [{"col": 4 + i, "row": 0, "w": 1, "h": 1, "name": n} for i, n in enumerate(["dirt_plain", "dirt_pebbles", "dirt_scuffs"])],
                    "cobble_variants": [{"col": 7 + i, "row": 0, "w": 1, "h": 1, "name": n} for i, n in enumerate(["cobble_plain", "cobble_worn", "cobble_mossy"])],
                    "water_frames": [{"col": 10 + i, "row": 0, "w": 1, "h": 1, "name": f"water_f{i}"} for i in range(3)],
                    "ground_overlays": [
                        {"col": 13, "row": 0, "w": 1, "h": 1, "name": "overlay_wildflowers"},
                        {"col": 14, "row": 0, "w": 1, "h": 1, "name": "overlay_stepping_stones"},
                        {"col": 15, "row": 0, "w": 1, "h": 1, "name": "overlay_clover"}
                    ]
                },
                "transitions_13tile_blocks": [
                    {"name": "grass_to_dirt", "outer_3x3": [0, 1], "inner_2x2": [3, 1]},
                    {"name": "grass_to_cobble", "outer_3x3": [5, 1], "inner_2x2": [8, 1]},
                    {"name": "dirt_to_cobble", "outer_3x3": [10, 1], "inner_2x2": [13, 1]},
                    {"name": "grass_to_water", "outer_3x3": [0, 4], "inner_2x2": [3, 4]}
                ],
                "bridges_and_water_decor": {
                    "h_bridge_single": {"col": 5, "row": 4, "w": 3, "h": 1},
                    "h_bridge_wide": {"col": 5, "row": 5, "w": 3, "h": 2},
                    "v_bridge_single": {"col": 8, "row": 4, "w": 1, "h": 3},
                    "v_bridge_wide": {"col": 9, "row": 4, "w": 2, "h": 3},
                    "water_overlays": [
                        {"col": 11, "row": 4, "w": 1, "h": 1, "name": "lily_pads"},
                        {"col": 12, "row": 4, "w": 1, "h": 1, "name": "lotus"},
                        {"col": 13, "row": 4, "w": 1, "h": 1, "name": "reeds"},
                        {"col": 14, "row": 4, "w": 1, "h": 1, "name": "water_stones"}
                    ]
                },
                "cliffs_walls_stairs": {
                    "earth_cliff": {"col": 0, "row": 7, "w": 5, "h": 3},
                    "stone_retaining_wall": {"col": 5, "row": 7, "w": 5, "h": 3},
                    "stone_stairs_3wide": {"col": 10, "row": 7, "w": 3, "h": 3},
                    "stone_stairs_1wide": {"col": 13, "row": 7, "w": 1, "h": 3},
                    "wood_steps_1wide": {"col": 14, "row": 7, "w": 1, "h": 3},
                    "cliff_waterfall": {"col": 15, "row": 7, "w": 1, "h": 3}
                }
            }
        },
        "town_buildings.png": {
            "size_px": list(buildings.size),
            "grid": [16, 10],
            "sections": {
                "roof_terracotta_kit": {"col": 0, "row": 0, "w": 8, "h": 3, "notes": "Ridge L/M/R, Gables, Chimney (6,0), Dormer (7,0), Slope L/M/R, Eaves L/M/R"},
                "roof_slate_blue_kit": {"col": 8, "row": 0, "w": 8, "h": 3, "notes": "Identical modular layout in slate-blue"},
                "wall_half_timber_plaster": {"col": 0, "row": 3, "w": 8, "h": 3, "notes": "Row 3 upper under-eaves, Row 4 main body, Row 5 stone foundation base"},
                "wall_dressed_stone": {"col": 8, "row": 3, "w": 8, "h": 3, "notes": "Row 3 cornice top, Row 4 stone courses, Row 5 heavy stone base"},
                "doors": [
                    {"name": "cottage_door_closed", "col": 0, "row": 6, "w": 1, "h": 2},
                    {"name": "cottage_door_open", "col": 1, "row": 6, "w": 1, "h": 2},
                    {"name": "double_inn_door", "col": 2, "row": 6, "w": 2, "h": 2},
                    {"name": "forge_arch_door_closed", "col": 4, "row": 6, "w": 1, "h": 2},
                    {"name": "forge_arch_door_open", "col": 5, "row": 6, "w": 1, "h": 2},
                    {"name": "compact_doors_32x32", "col": 6, "row": 6, "w": 4, "h": 1},
                    {"name": "doorsteps_and_mats", "col": 6, "row": 7, "w": 4, "h": 1}
                ],
                "windows_and_wall_decor": [
                    {"name": "windows_row6", "col": 10, "row": 6, "w": 6, "h": 1, "items": ["shutter_unlit", "shutter_lit", "flowerbox_unlit", "flowerbox_lit", "shopfront_lit", "round_gable"]},
                    {"name": "wide_shop_window", "col": 10, "row": 7, "w": 2, "h": 1},
                    {"name": "forge_arch_window", "col": 12, "row": 7, "w": 1, "h": 1},
                    {"name": "wall_lantern", "col": 13, "row": 7, "w": 1, "h": 1},
                    {"name": "climbing_ivy_top_bot", "col": 14, "row": 7, "w": 2, "h": 1}
                ],
                "awnings_signs_accents": [
                    {"name": "awning_red_cream", "col": 0, "row": 8, "w": 3, "h": 1},
                    {"name": "awning_teal_cream", "col": 3, "row": 8, "w": 3, "h": 1},
                    {"name": "awning_purple_gold", "col": 6, "row": 8, "w": 3, "h": 1},
                    {"name": "sign_inn_mug", "col": 9, "row": 8, "w": 1, "h": 1},
                    {"name": "sign_merchant_pouch", "col": 10, "row": 8, "w": 1, "h": 1},
                    {"name": "sign_forge_crystal", "col": 11, "row": 8, "w": 1, "h": 1},
                    {"name": "sign_blank_plaque", "col": 12, "row": 8, "w": 1, "h": 1},
                    {"name": "balcony_railing", "col": 13, "row": 8, "w": 3, "h": 1},
                    {"name": "porch_posts", "col": 0, "row": 9, "w": 3, "h": 1},
                    {"name": "flowerboxes", "col": 3, "row": 9, "w": 3, "h": 1},
                    {"name": "firewood_stack", "col": 6, "row": 9, "w": 2, "h": 1},
                    {"name": "stone_forge_chimney", "col": 8, "row": 9, "w": 3, "h": 1},
                    {"name": "hanging_banners", "col": 11, "row": 9, "w": 3, "h": 1},
                    {"name": "shutter_and_weathervane", "col": 14, "row": 9, "w": 2, "h": 1}
                ]
            }
        },
        "town_props.png": {
            "size_px": list(props.size),
            "grid": [16, 8],
            "multi_tile_objects": [
                {"name": "broadleaf_tree", "col": 0, "row": 0, "w": 2, "h": 3},
                {"name": "evergreen_tree", "col": 2, "row": 0, "w": 2, "h": 3},
                {"name": "stone_fountain", "col": 4, "row": 0, "w": 2, "h": 2},
                {"name": "wishing_well", "col": 6, "row": 0, "w": 2, "h": 2},
                {"name": "market_stall_red", "col": 8, "row": 0, "w": 3, "h": 2},
                {"name": "gemsmith_crystal_workbench", "col": 11, "row": 0, "w": 2, "h": 2},
                {"name": "town_notice_board", "col": 13, "row": 0, "w": 2, "h": 2},
                {"name": "street_lamp_lit", "col": 15, "row": 0, "w": 1, "h": 2},
                {"name": "flowerbed_wide", "col": 12, "row": 5, "w": 2, "h": 1},
                {"name": "wooden_bench", "col": 14, "row": 5, "w": 2, "h": 1},
                {"name": "boulder_formation", "col": 0, "row": 6, "w": 2, "h": 1},
                {"name": "wooden_handcart", "col": 2, "row": 6, "w": 2, "h": 1},
                {"name": "crates_barrels_cluster", "col": 4, "row": 6, "w": 2, "h": 1},
                {"name": "stone_bench", "col": 6, "row": 6, "w": 2, "h": 1},
                {"name": "market_stall_teal", "col": 8, "row": 6, "w": 3, "h": 2},
                {"name": "crystal_monument", "col": 11, "row": 6, "w": 2, "h": 2},
                {"name": "banner_pole", "col": 13, "row": 6, "w": 1, "h": 2},
                {"name": "street_lamp_unlit", "col": 14, "row": 6, "w": 1, "h": 2},
                {"name": "tall_directional_signpost", "col": 15, "row": 6, "w": 1, "h": 2}
            ],
            "modular_sets": {
                "wooden_fence": {"col": 0, "row": 3, "w": 13, "h": 1},
                "low_stone_wall": {"col": 0, "row": 4, "w": 13, "h": 1},
                "trimmed_hedge": {"col": 0, "row": 5, "w": 11, "h": 1}
            },
            "small_props_row2": [
                {"col": 4 + i, "row": 2, "w": 1, "h": 1, "name": n}
                for i, n in enumerate(["signpost", "barrel", "twin_barrels", "crate", "apple_crate", "grain_sack", "boulder", "mossy_rock", "bush", "flowering_bush", "stump", "wild_crystal"])
            ]
        }
    }
}

with open(f"{BASE}/final/fantasy_town_tileset.json", "w") as f:
    json.dump(manifest, f, indent=2)
print("Saved fantasy_town_tileset.json")

# ==============================================================================
# 2. LABELED 2x PREVIEW SHEETS (with dark-slate checker backdrop)
# ==============================================================================

def make_labeled_preview(sheet, title, subtitle, out_path):
    scale = 2
    header_h = 40
    pad = 16
    w = sheet.width * scale + pad * 2
    h = sheet.height * scale + header_h + pad * 2
    canvas = Image.new("RGBA", (w, h), (26, 28, 36, 255))
    draw = ImageDraw.Draw(canvas)

    # Checkerboard behind sheet area
    cs = 16
    for y in range(header_h + pad, header_h + pad + sheet.height * scale, cs):
        for x in range(pad, pad + sheet.width * scale, cs):
            c = (38, 42, 54, 255) if ((x // cs + y // cs) % 2 == 0) else (32, 36, 46, 255)
            draw.rectangle([x, y, min(pad + sheet.width * scale, x + cs), min(header_h + pad + sheet.height * scale, y + cs)], fill=c)

    # Header bar
    draw.rectangle([0, 0, w, header_h], fill=(20, 22, 30, 255))
    draw.text((pad, 7), title, fill=(240, 234, 218, 255))
    draw.text((pad, 22), subtitle, fill=(156, 168, 192, 255))

    # Crisp 2x sheet
    s2 = sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)
    canvas.paste(s2, (pad, header_h + pad), s2)

    # Faint 32x32 (64px at 2x) grid border frame
    draw.rectangle([pad - 1, header_h + pad - 1, pad + sheet.width * scale, header_h + pad + sheet.height * scale], outline=(78, 86, 108, 255))
    canvas.save(out_path)
    print("Saved", out_path, canvas.size)

make_labeled_preview(
    terrain,
    "QUALIA FANTASY TOWN — town_terrain.png (512x320, 16x10 tiles @ 32x32, shown at 2x)",
    "Row 0: Grass/Dirt/Cobble/Water | Rows 1-3: Grass-Dirt, Grass-Cobble, Dirt-Cobble (13-tile sets) | Rows 4-6: Shoreline & Bridges | Rows 7-9: Cliffs, Walls, Stairs, Waterfall",
    f"{BASE}/previews/town_terrain_2x.png"
)
make_labeled_preview(
    buildings,
    "QUALIA FANTASY TOWN — town_buildings.png (512x320, 16x10 tiles @ 32x32, shown at 2x)",
    "Rows 0-2: Terracotta & Slate-Blue Roof Kits | Rows 3-5: Half-Timbered Plaster & Stone Walls | Rows 6-7: Doors & Windows | Rows 8-9: Awnings, NPC Signs, Accents",
    f"{BASE}/previews/town_buildings_2x.png"
)
make_labeled_preview(
    props,
    "QUALIA FANTASY TOWN — town_props.png (512x256, 16x8 tiles @ 32x32, shown at 2x)",
    "Rows 0-2: Trees, Fountain, Well, Market Stall, Gemsmith Crystal Bench, Notice Board, Lamp, Small Props | Rows 3-5: Fences, Walls, Hedges, Benches | Rows 6-7: Extras",
    f"{BASE}/previews/town_props_2x.png"
)

# ==============================================================================
# 3. SAMPLE TOWN MOCKUP (18x13 tiles = 576x416 @ 1x, assembled EXCLUSIVELY from tiles!)
# ==============================================================================

MW, MH = 18, 13
mockup = Image.new("RGBA", (MW * T, MH * T), (108, 166, 74, 255))

# --- Layer 0: Base Grass (varied organically across the map) ---
for r in range(MH):
    for c in range(MW):
        gv = 0 if (c * 3 + r * 5) % 7 > 2 else ((c + r) % 4)
        put_opaque(mockup, terrain, gv, 0, c, r)

# --- Layer 1: Elevated Terrace & Cliff/Retaining Wall at Top-Right (cols 12..17, rows 0..2) ---
# Top-right stone retaining wall along row 2 (cols 13..17) with stairs at col 12!
for c in range(13, 17):
    put_opaque(mockup, terrain, 6, 7, c, 1)  # Wall top cap
    put_opaque(mockup, terrain, 6, 8, c, 2)  # Wall mid face
    put_opaque(mockup, terrain, 6, 9, c, 3)  # Wall base shadow
put_opaque(mockup, terrain, 5, 7, 13, 1); put_opaque(mockup, terrain, 5, 8, 13, 2); put_opaque(mockup, terrain, 5, 9, 13, 3)
put_opaque(mockup, terrain, 8, 8, 15, 2)  # Ivy on stone retaining wall!
# Cliff waterfall at col 17, rows 1..3 feeding into the town stream!
put_opaque(mockup, terrain, 15, 7, 17, 1)
put_opaque(mockup, terrain, 15, 8, 17, 2)
put_opaque(mockup, terrain, 15, 9, 17, 3)
# 1-wide Stone Stairs ascending to terrace at col 12, rows 1..3
put(mockup, terrain, 13, 7, 12, 1)
put(mockup, terrain, 13, 8, 12, 2)
put(mockup, terrain, 13, 9, 12, 3)

# --- Layer 2: Town Stream (cols 14..17, rows 4..12) with Grass<->Water 13-tile transitions! ---
# Stream occupies cols 15..17 from row 4..12, widening slightly at cols 14..17 on rows 9..12
# Top bank row 4 (cols 15..17)
put_opaque(mockup, terrain, 0, 4, 15, 4)  # TL outer water corner
put_opaque(mockup, terrain, 1, 4, 16, 4)  # T water edge
put_opaque(mockup, terrain, 10, 0, 17, 4) # Full water directly receiving waterfall splash!
# Rows 5..8: left bank at col 15, full water at 16..17
for r in range(5, 9):
    put_opaque(mockup, terrain, 0, 5, 15, r)  # L water edge
    put_opaque(mockup, terrain, 10 + (r % 3), 0, 16, r)  # Full water
    put_opaque(mockup, terrain, 10 + ((r + 1) % 3), 0, 17, r)
# Row 9: stream widens left to col 14 -> col 14 is TL corner, col 15 is Inner-TL corner!
put_opaque(mockup, terrain, 0, 4, 14, 9)  # TL outer corner
put_opaque(mockup, terrain, 3, 4, 15, 9)  # iTL inner corner (exact continuity!)
put_opaque(mockup, terrain, 10, 0, 16, 9)
put_opaque(mockup, terrain, 11, 0, 17, 9)
# Rows 10..12: left bank at col 14, water at 15..17
for r in range(10, 13):
    put_opaque(mockup, terrain, 0, 5, 14, r)
    put_opaque(mockup, terrain, 10 + (r % 3), 0, 15, r)
    put_opaque(mockup, terrain, 11, 0, 16, r)
    put_opaque(mockup, terrain, 12, 0, 17, r)

# Water decor (lilies, lotus, reeds)
put(mockup, terrain, 11, 4, 16, 5)
put(mockup, terrain, 12, 4, 15, 11)
put(mockup, terrain, 13, 4, 14, 10)

# --- Layer 3: Central Cobblestone Town Plaza (cols 4..11, rows 5..10) with Grass<->Cobble transitions! ---
# Using Grass<->Cobble block at (5,1) outer 3x3 + (8,1) inner 2x2
for r in range(5, 11):
    for c in range(4, 12):
        if r == 5 and c == 4:   sc, sr = 5, 1  # TL
        elif r == 5 and c == 11: sc, sr = 7, 1 # TR
        elif r == 10 and c == 4: sc, sr = 5, 3 # BL
        elif r == 10 and c == 11: sc, sr = 7, 3 # BR
        elif r == 5:            sc, sr = 6, 1  # T
        elif r == 10:           sc, sr = 6, 3  # B
        elif c == 4:            sc, sr = 5, 2  # L
        elif c == 11:           sc, sr = 7, 2  # R
        else:                   sc, sr = 7 + ((c + r) % 3), 0  # Varied cobble fill
        put_opaque(mockup, terrain, sc, sr, c, r)

# --- Layer 4: Warm Dirt Path leading West (cols 0..3, rows 7..8) & East to Wooden Bridge (cols 12..14, rows 6..8) ---
# West dirt road (cols 0..3, rows 7..8) using Grass<->Dirt block at (0,1)
for c in range(0, 4):
    put_opaque(mockup, terrain, 1, 1, c, 7)  # T grass->dirt edge
    put_opaque(mockup, terrain, 1, 3, c, 8)  # B grass->dirt edge
# Transition into cobble plaza at col 4, rows 7..8 using Dirt<->Cobble left edge (10,2)!
put_opaque(mockup, terrain, 10, 2, 4, 7)
put_opaque(mockup, terrain, 10, 2, 4, 8)

# East dirt road (rows 6..7) aligned cleanly with the 2-tile-tall wooden bridge!
for c in range(12, 15):
    put_opaque(mockup, terrain, 1, 1, c, 6)  # T grass->dirt edge
    put_opaque(mockup, terrain, 1, 3, c, 7)  # B grass->dirt edge
put_opaque(mockup, terrain, 12, 2, 11, 6)
put_opaque(mockup, terrain, 12, 2, 11, 7)

# Wide Horizontal Wooden Bridge crossing the stream (cols 15..17, rows 6..7)!
put(mockup, terrain, 5, 5, 15, 6); put(mockup, terrain, 6, 5, 16, 6); put(mockup, terrain, 7, 5, 17, 6)
put(mockup, terrain, 5, 6, 15, 7); put(mockup, terrain, 6, 6, 16, 7); put(mockup, terrain, 7, 6, 17, 7)

# --- Layer 5: Ground Flower & Stepping-Stone Overlays ---
put(mockup, terrain, 13, 0, 1, 10)
put(mockup, terrain, 13, 0, 3, 11)
put(mockup, terrain, 14, 0, 2, 5)
put(mockup, terrain, 15, 0, 12, 11)

# --- Layer 6: Modular Building #1 — THE INN (cols 1..5, rows 0..4) ---
# Roof (Terracotta kit at 0..7, 0..2): rows 0..2
put(mockup, buildings, 0, 0, 1, 0)
for c in range(2, 5): put(mockup, buildings, 1, 0, c, 0)
put(mockup, buildings, 2, 0, 5, 0)
put(mockup, buildings, 0, 1, 1, 1)
put(mockup, buildings, 1, 1, 2, 1)
put(mockup, buildings, 7, 0, 3, 1)  # Dormer window on roof slope!
put(mockup, buildings, 1, 1, 4, 1)
put(mockup, buildings, 2, 1, 5, 1)
put(mockup, buildings, 0, 2, 1, 2)
for c in range(2, 5): put(mockup, buildings, 1, 2, c, 2)
put(mockup, buildings, 2, 2, 5, 2)
# Chimney on roof
put(mockup, buildings, 6, 0, 4, 0)

# Walls (Half-Timbered Cream Plaster kit at 0..7, 3..5): rows 3..4
put(mockup, buildings, 0, 3, 1, 3)
for c in range(2, 5): put(mockup, buildings, 1, 3, c, 3)
put(mockup, buildings, 2, 3, 5, 3)
put(mockup, buildings, 0, 5, 1, 4)
for c in range(2, 5): put(mockup, buildings, 1, 5, c, 4)
put(mockup, buildings, 2, 5, 5, 4)

# Inn Door (64x64 double inn door at cols 2..3, rows 3..4)
put(mockup, buildings, 2, 6, 2, 3, 2, 2)
# Lit flowerbox windows on cols 1 and 4, row 3
put(mockup, buildings, 13, 6, 1, 3)
put(mockup, buildings, 13, 6, 4, 3)
# Firewood stack neatly tucked by Inn wall + wall lantern + hanging Inn Mug sign!
put(mockup, buildings, 6, 9, 4, 4, 2, 1)
put(mockup, buildings, 13, 7, 1, 4)  # Wall lantern
put(mockup, buildings, 9, 8, 6, 3)   # Hanging Inn Mug sign projecting from right corner!
put(mockup, buildings, 15, 7, 5, 3)  # Climbing ivy

# --- Layer 7: Modular Building #2 — THE GEMSMITH FORGE (cols 7..10, rows 0..4) ---
# Roof (Slate-Blue kit at 8..15, 0..2)
put(mockup, buildings, 8, 0, 7, 0)
put(mockup, buildings, 9, 0, 8, 0)
put(mockup, buildings, 9, 0, 9, 0)
put(mockup, buildings, 10, 0, 10, 0)
put(mockup, buildings, 8, 1, 7, 1)
put(mockup, buildings, 9, 1, 8, 1)
put(mockup, buildings, 15, 0, 9, 1)  # Slate dormer
put(mockup, buildings, 10, 1, 10, 1)
put(mockup, buildings, 8, 2, 7, 2)
put(mockup, buildings, 9, 2, 8, 2)
put(mockup, buildings, 9, 2, 9, 2)
put(mockup, buildings, 10, 2, 10, 2)
put(mockup, buildings, 14, 0, 7, 0)  # Chimney

# Walls (Dressed Stone kit at 8..15, 3..5)
put(mockup, buildings, 8, 3, 7, 3)
put(mockup, buildings, 9, 3, 8, 3)
put(mockup, buildings, 9, 3, 9, 3)
put(mockup, buildings, 10, 3, 10, 3)
put(mockup, buildings, 8, 5, 7, 4)
put(mockup, buildings, 9, 5, 8, 4)
put(mockup, buildings, 9, 5, 9, 4)
put(mockup, buildings, 10, 5, 10, 4)

# Open glowing Stone-Arched Forge Door at col 8, rows 3..4
put(mockup, buildings, 5, 6, 8, 3, 1, 2)
# Arched Forge Windows at cols 7 & 9, row 3
put(mockup, buildings, 12, 7, 7, 3)
put(mockup, buildings, 12, 7, 9, 3)
# Hanging Forge Crystal Sign at col 11, row 3 + Violet banner at col 10, row 3
put(mockup, buildings, 11, 8, 11, 3)
put(mockup, buildings, 13, 9, 10, 3)

# --- Layer 8: Town Props, Trees, Fountain, Market Stall, Crystal Bench, Fences ---
# Broadleaf & Evergreen Trees framing the town
# Broadleaf tree on upper-right terrace & lower-left green
put(mockup, props, 0, 0, 0, 9, 2, 3)    # Lush Broadleaf Tree (lower-left)
put(mockup, props, 2, 0, 12, 9, 2, 3)   # Evergreen Tree (by river bank)

# Stone Town Fountain in center of cobblestone plaza (cols 7..8, rows 7..8)
put(mockup, props, 4, 0, 7, 7, 2, 2)

# Gemsmith Crystal Workbench right beside the Forge (cols 10..11, rows 4..5)
put(mockup, props, 11, 0, 10, 4, 2, 2)

# Covered Market Stall (Red/Cream) at lower-left plaza edge (cols 3..5, rows 9..10)
put(mockup, props, 8, 0, 3, 9, 3, 2)

# Town Notice Board near plaza north (cols 5..6, rows 4..5 -> put at cols 12..13, rows 4..5!)
put(mockup, props, 13, 0, 12, 4, 2, 2)

# Wishing Well at lower-center green (cols 7..8, rows 11..12)
put(mockup, props, 6, 0, 7, 11, 2, 2)

# Street Lamp Posts flanking plaza
put(mockup, props, 15, 0, 4, 5, 1, 2)
put(mockup, props, 15, 0, 11, 8, 1, 2)

# Wooden Bench & Wide Flowerbed along plaza bottom
put(mockup, props, 14, 5, 9, 10, 2, 1)
put(mockup, props, 12, 5, 5, 11, 2, 1)

# Wooden Fence along lower-left garden (cols 0..2, row 6)
put(mockup, props, 1, 3, 0, 6)
put(mockup, props, 2, 3, 1, 6)
put(mockup, props, 3, 3, 2, 6)

# Small Props: Signpost, Barrels, Crates, Wild Crystal, Bushes
put(mockup, props, 4, 2, 3, 6)    # Signpost by road
put(mockup, props, 6, 2, 1, 5)    # Twin barrels by Inn
put(mockup, props, 8, 2, 6, 10)   # Apple crate by Market Stall
put(mockup, props, 13, 2, 2, 11)  # Flowering bush
put(mockup, props, 15, 2, 13, 8)  # Glowing wild crystal near river

# --- Layer 9: Composite our 5 Existing Qualia Sprites at 1:1 Scale! ---
# Feet anchor in 64x64 sprite frame is (32, 58)
sprites = [
    ("/workspace/qualia_out/sprites/final/projector_sheet.png",           (6 * T + 16, 7 * T + 20)),  # Player in plaza left of fountain
    ("/workspace/qualia_out/sprites/villager/final/villager_sheet.png",   (10 * T + 8, 11 * T + 24)), # Villager standing on grass (tests grass contrast!)
    ("/workspace/qualia_out/sprites/innkeeper/final/innkeeper_sheet.png", (3 * T + 0,  5 * T + 20)),  # Innkeeper outside Inn door
    ("/workspace/qualia_out/sprites/merchant/final/merchant_sheet.png",   (4 * T + 16, 11 * T + 16)), # Merchant in front of Market Stall
    ("/workspace/qualia_out/sprites/forge/final/forge_sheet.png",         (9 * T + 14, 5 * T + 24)),  # Forge NPC outside Forge & Crystal Bench
]
# Sort by foot-Y for proper RPG Y-sorting!
sprites.sort(key=lambda item: item[1][1])
for sp_path, (fx, fy) in sprites:
    sp = Image.open(sp_path).convert("RGBA").crop((0, 0, 64, 64))
    mockup.paste(sp, (fx - 32, fy - 58), sp)

mockup.save(f"{BASE}/previews/town_mockup_1x.png")
mockup.resize((mockup.width * 2, mockup.height * 2), Image.NEAREST).save(f"{BASE}/previews/town_mockup_2x.png")
print("Saved town_mockup_1x.png & town_mockup_2x.png", mockup.size)

