"""Generate final/fantasy_indoors_tileset.json, 2x labeled previews, and the 3-Room Interior Mockup."""
import json
from PIL import Image, ImageDraw

T = 32
BASE = "/workspace/qualia_out/tilesets/fantasy_indoors"

struct = Image.open(f"{BASE}/final/indoor_structure.png").convert("RGBA")
home_inn = Image.open(f"{BASE}/final/indoor_home_inn.png").convert("RGBA")
shop_ws = Image.open(f"{BASE}/final/indoor_shop_workshop.png").convert("RGBA")

def tile(sheet, c, r, w=1, h=1):
    return sheet.crop((c * T, r * T, (c + w) * T, (r + h) * T))

def put(canvas, sheet, sc, sr, dc, dr, w=1, h=1):
    t = tile(sheet, sc, sr, w, h)
    canvas.paste(t, (dc * T, dr * T), t)

def put_opaque(canvas, sheet, sc, sr, dc, dr, w=1, h=1):
    t = tile(sheet, sc, sr, w, h)
    canvas.paste(t, (dc * T, dr * T))

# ==============================================================================
# 1. JSON MANIFEST (fantasy_indoors_tileset.json)
# ==============================================================================

manifest = {
    "name": "Qualia Fantasy Indoors Tileset",
    "tile_size": [32, 32],
    "style": "Magi-Nation (GBC) inspired crisp pixel art matching Qualia Fantasy Town & character sprites (hard 0/255 alpha, plum-charcoal outlines, full-tile flush walls with no baked-in floor strips)",
    "godot4_setup": {
        "recommended_nodes": [
            "FloorTileMap (TileMapLayer) — indoor_structure.png floors, rugs & wall-caps",
            "WallTileMap (TileMapLayer) — indoor_structure.png interior walls, doors, windows & stairs",
            "ObjectsTileMap (TileMapLayer under YSort) — indoor_home_inn.png & indoor_shop_workshop.png furniture/props (y_sort_enabled=true)"
        ],
        "atlas_source_settings": {
            "texture_region_size": [32, 32],
            "tile_size": [32, 32]
        }
    },
    "sheets": {
        "indoor_structure.png": {
            "size_px": list(struct.size),
            "grid": [16, 10],
            "sections": {
                "floors_row0": {
                    "honey_oak_planks": {"col": 0, "row": 0, "w": 3, "h": 1},
                    "walnut_floorboards": {"col": 3, "row": 0, "w": 3, "h": 1},
                    "stone_flagstones": {"col": 6, "row": 0, "w": 3, "h": 1},
                    "checkerboard_kitchen": {"col": 9, "row": 0, "w": 3, "h": 1, "variants": ["cream_terracotta", "cream_sage", "cream_tan"]},
                    "dividers_and_mats": {"col": 12, "row": 0, "w": 4, "h": 1, "items": ["divider_h", "divider_v", "doormat", "exit_mat_red"]}
                },
                "rugs_and_wall_caps_rows1_3": {
                    "rug_crimson_gold_3x3": {"col": 0, "row": 1, "w": 3, "h": 3},
                    "rug_teal_cream_3x3": {"col": 3, "row": 1, "w": 3, "h": 3},
                    "wide_doormat": {"col": 6, "row": 1, "w": 2, "h": 1},
                    "runner_rugs": {"col": 6, "row": 2, "w": 2, "h": 2},
                    "wall_cap_timber_3x3": {"col": 8, "row": 1, "w": 3, "h": 3},
                    "wall_cap_stone_3x3": {"col": 11, "row": 1, "w": 3, "h": 3},
                    "wall_cap_inner_corners_2x2": {"col": 14, "row": 1, "w": 2, "h": 2},
                    "wall_cap_exit_endcaps": {"col": 14, "row": 3, "w": 2, "h": 1}
                },
                "interior_walls_rows4_5": {
                    "plaster_and_timber": {"col": 0, "row": 4, "w": 5, "h": 2, "notes": "100% opaque full 32x32 flush, no floor strips"},
                    "inn_wood_wainscoting": {"col": 5, "row": 4, "w": 5, "h": 2, "notes": "100% opaque full 32x32 flush, no floor strips"},
                    "dressed_stone_masonry": {"col": 10, "row": 4, "w": 5, "h": 2, "notes": "100% opaque full 32x32 flush, no floor strips"},
                    "support_column": {"col": 15, "row": 4, "w": 1, "h": 2}
                },
                "doors_windows_stairs_rows6_9": {
                    "wood_door_closed": {"col": 0, "row": 6, "w": 1, "h": 2},
                    "wood_door_open": {"col": 1, "row": 6, "w": 1, "h": 2},
                    "stone_arch_open": {"col": 2, "row": 6, "w": 1, "h": 2},
                    "stone_arch_closed": {"col": 3, "row": 6, "w": 1, "h": 2},
                    "double_inn_door": {"col": 4, "row": 6, "w": 2, "h": 2},
                    "daylight_windows_row6": {"col": 6, "row": 6, "w": 6, "h": 1, "items": ["curtain_red", "curtain_teal", "tavern", "wide_L", "wide_R", "stone_arch"]},
                    "exit_thresholds_row7": {"col": 6, "row": 7, "w": 5, "h": 1, "items": ["oak_exit", "walnut_exit", "stone_exit", "red_rug_exit", "teal_rug_exit"]},
                    "trapdoors_and_ladder": [{"col": 11, "row": 7, "w": 1, "h": 1, "name": "trapdoor_closed"}, {"col": 12, "row": 6, "w": 1, "h": 1, "name": "trapdoor_open"}, {"col": 12, "row": 7, "w": 1, "h": 1, "name": "wall_ladder"}],
                    "overhead_beams_and_shadows": {"col": 13, "row": 6, "w": 3, "h": 2},
                    "stairs_wood_up_2x2": {"col": 0, "row": 8, "w": 2, "h": 2},
                    "stairs_wood_down_2x2": {"col": 2, "row": 8, "w": 2, "h": 2},
                    "stairs_stone_up_2x2": {"col": 4, "row": 8, "w": 2, "h": 2},
                    "stairs_stone_down_2x2": {"col": 6, "row": 8, "w": 2, "h": 2},
                    "stairs_1wide_wood_and_stone": {"col": 8, "row": 8, "w": 4, "h": 2},
                    "stairs_sideways_wood_and_stone": {"col": 12, "row": 8, "w": 4, "h": 2}
                }
            }
        },
        "indoor_home_inn.png": {
            "size_px": list(home_inn.size),
            "grid": [16, 6],
            "multi_tile_objects": [
                {"name": "single_bed_red", "col": 0, "row": 0, "w": 1, "h": 2},
                {"name": "single_bed_blue", "col": 1, "row": 0, "w": 1, "h": 2},
                {"name": "double_bed_crimson", "col": 2, "row": 0, "w": 2, "h": 2},
                {"name": "stone_fireplace_lit", "col": 4, "row": 0, "w": 2, "h": 2},
                {"name": "kitchen_hearth_cauldron", "col": 6, "row": 0, "w": 2, "h": 2},
                {"name": "kitchen_cupboard", "col": 8, "row": 0, "w": 2, "h": 2},
                {"name": "bookshelf_narrow", "col": 10, "row": 0, "w": 1, "h": 2},
                {"name": "bookshelf_wide", "col": 11, "row": 0, "w": 2, "h": 2},
                {"name": "wardrobe", "col": 13, "row": 0, "w": 1, "h": 2},
                {"name": "grandfather_clock", "col": 14, "row": 0, "w": 1, "h": 2},
                {"name": "tall_indoor_plant", "col": 15, "row": 0, "w": 1, "h": 2},
                {"name": "wide_dining_table", "col": 0, "row": 3, "w": 2, "h": 1},
                {"name": "double_keg_rack", "col": 14, "row": 3, "w": 2, "h": 1},
                {"name": "large_square_table", "col": 0, "row": 4, "w": 2, "h": 2},
                {"name": "crimson_sofa", "col": 2, "row": 4, "w": 2, "h": 1},
                {"name": "framed_landscape_painting", "col": 4, "row": 4, "w": 2, "h": 1},
                {"name": "mounted_tapestry", "col": 7, "row": 4, "w": 2, "h": 1}
            ],
            "modular_sets": {
                "bar_and_reception_counter": {"col": 0, "row": 2, "w": 16, "h": 1},
                "banquet_table_L_M_R": {"col": 2, "row": 3, "w": 3, "h": 1},
                "seating_and_small_tables": {"col": 5, "row": 3, "w": 9, "h": 1},
                "tabletop_overlays": {"col": 4, "row": 5, "w": 12, "h": 1}
            }
        },
        "indoor_shop_workshop.png": {
            "size_px": list(shop_ws.size),
            "grid": [16, 5],
            "multi_tile_objects": [
                {"name": "potion_alchemy_shelf", "col": 0, "row": 0, "w": 2, "h": 2},
                {"name": "general_goods_shelf", "col": 2, "row": 0, "w": 2, "h": 2},
                {"name": "narrow_shop_shelf", "col": 4, "row": 0, "w": 1, "h": 2},
                {"name": "weapon_rack", "col": 5, "row": 0, "w": 1, "h": 2},
                {"name": "armor_stand", "col": 6, "row": 0, "w": 1, "h": 2},
                {"name": "fabric_bolts_rack", "col": 7, "row": 0, "w": 1, "h": 2},
                {"name": "crystal_forge_furnace", "col": 8, "row": 0, "w": 2, "h": 2},
                {"name": "jeweler_crystal_workbench", "col": 10, "row": 0, "w": 2, "h": 2},
                {"name": "crystal_pedestal_violet", "col": 12, "row": 0, "w": 1, "h": 2},
                {"name": "crystal_pedestal_teal", "col": 13, "row": 0, "w": 1, "h": 2},
                {"name": "crystal_pedestal_amber", "col": 14, "row": 0, "w": 1, "h": 2},
                {"name": "crystal_brazier_lamp", "col": 15, "row": 0, "w": 1, "h": 2},
                {"name": "produce_display_bin", "col": 14, "row": 2, "w": 2, "h": 1},
                {"name": "mineral_sorting_bins", "col": 4, "row": 3, "w": 2, "h": 1},
                {"name": "wall_tool_rack", "col": 6, "row": 3, "w": 2, "h": 1},
                {"name": "blueprint_drafting_desk", "col": 8, "row": 3, "w": 2, "h": 1},
                {"name": "craftsman_worktable", "col": 10, "row": 3, "w": 2, "h": 1},
                {"name": "alchemy_enchanting_table", "col": 12, "row": 3, "w": 2, "h": 1},
                {"name": "stacked_lumber", "col": 0, "row": 4, "w": 2, "h": 1},
                {"name": "crates_and_barrels_cluster", "col": 2, "row": 4, "w": 2, "h": 1}
            ],
            "modular_sets": {
                "glass_display_cases_and_merchant_props": {"col": 0, "row": 2, "w": 14, "h": 1},
                "forge_tools_and_workshop_props": {"col": 0, "row": 3, "w": 16, "h": 2}
            }
        }
    }
}

with open(f"{BASE}/final/fantasy_indoors_tileset.json", "w") as f:
    json.dump(manifest, f, indent=2)
print("Saved fantasy_indoors_tileset.json")

# ==============================================================================
# 2. LABELED 2x PREVIEW SHEETS
# ==============================================================================

def make_labeled_preview(sheet, title, subtitle, out_path):
    scale = 2
    header_h = 40
    pad = 16
    w = sheet.width * scale + pad * 2
    h = sheet.height * scale + header_h + pad * 2
    canvas = Image.new("RGBA", (w, h), (26, 28, 36, 255))
    draw = ImageDraw.Draw(canvas)

    cs = 16
    for y in range(header_h + pad, header_h + pad + sheet.height * scale, cs):
        for x in range(pad, pad + sheet.width * scale, cs):
            c = (38, 42, 54, 255) if ((x // cs + y // cs) % 2 == 0) else (32, 36, 46, 255)
            draw.rectangle([x, y, min(pad + sheet.width * scale, x + cs), min(header_h + pad + sheet.height * scale, y + cs)], fill=c)

    draw.rectangle([0, 0, w, header_h], fill=(20, 22, 30, 255))
    draw.text((pad, 7), title, fill=(240, 234, 218, 255))
    draw.text((pad, 22), subtitle, fill=(156, 168, 192, 255))

    s2 = sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)
    canvas.paste(s2, (pad, header_h + pad), s2)
    draw.rectangle([pad - 1, header_h + pad - 1, pad + sheet.width * scale, header_h + pad + sheet.height * scale], outline=(78, 86, 108, 255))
    canvas.save(out_path)
    print("Saved", out_path, canvas.size)

make_labeled_preview(
    struct,
    "QUALIA FANTASY INDOORS — indoor_structure.png (512x320, 16x10 tiles @ 32x32, shown at 2x)",
    "Row 0: Floors & Mats | Rows 1-3: 3x3 Rugs & Wall Caps | Rows 4-5: Flush Plaster/Wainscot/Stone Walls | Rows 6-9: Doors, Windows, Exits & Stairs",
    f"{BASE}/previews/indoor_structure_2x.png"
)
make_labeled_preview(
    home_inn,
    "QUALIA FANTASY INDOORS — indoor_home_inn.png (512x192, 16x6 tiles @ 32x32, shown at 2x)",
    "Rows 0-1: Beds, Fireplace, Cauldron Hearth, Cupboard, Bookshelves, Wardrobe, Clock | Row 2: Reception/Bar Counter | Rows 3-5: Tables, Chairs, Decor & Overlays",
    f"{BASE}/previews/indoor_home_inn_2x.png"
)
make_labeled_preview(
    shop_ws,
    "QUALIA FANTASY INDOORS — indoor_shop_workshop.png (512x160, 16x5 tiles @ 32x32, shown at 2x)",
    "Rows 0-1: Potion/Goods Shelves, Weapon/Armor/Fabric Racks, Crystal Furnace, Jeweler Bench, Crystal Pedestals | Row 2: Display Cases | Rows 3-4: Forge & Workshop",
    f"{BASE}/previews/indoor_shop_workshop_2x.png"
)

# ==============================================================================
# 3. MULTI-ROOM SAMPLE INTERIOR MOCKUP (25x10 tiles = 800x320 @ 1x, 1600x640 @ 2x)
#    3 Distinct Rooms Side-by-Side on RPG Dark Void:
#    Room A (cols 0..8):  Cozy Inn & Home Room
#    Room B (cols 9..16): Merchant Shop
#    Room C (cols 17..24): Gemsmith Crystal Workshop
# ==============================================================================

MW, MH = 25, 10
mockup = Image.new("RGBA", (MW * T, MH * T), (24, 19, 32, 255))

def build_room_shell(c0, c1, cap_base_col, wall_base_col, floor_base_col, exit_col, exit_tile):
    """Assembles a complete modular RPG room strictly from indoor_structure.png."""
    # Top wall cap row (row 0)
    put_opaque(mockup, struct, cap_base_col + 0, 1, c0, 0)
    for c in range(c0 + 1, c1):
        put_opaque(mockup, struct, cap_base_col + 1, 1, c, 0)
    put_opaque(mockup, struct, cap_base_col + 2, 1, c1, 0)

    # Left & right vertical side caps (rows 1..8)
    for r in range(1, MH - 1):
        put_opaque(mockup, struct, cap_base_col + 0, 2, c0, r)
        put_opaque(mockup, struct, cap_base_col + 2, 2, c1, r)

    # Bottom wall cap row (row 9), with exit doorway cutout at exit_col!
    put_opaque(mockup, struct, cap_base_col + 0, 3, c0, MH - 1)
    for c in range(c0 + 1, c1):
        if c == exit_col:
            put_opaque(mockup, struct, floor_base_col, 0, c, MH - 1)
            put(mockup, struct, exit_tile[0], exit_tile[1], c, MH - 1)
        else:
            put_opaque(mockup, struct, cap_base_col + 1, 3, c, MH - 1)
    put_opaque(mockup, struct, cap_base_col + 2, 3, c1, MH - 1)

    # Interior back walls (rows 1..2, cols c0+1..c1-1) — 100% flush full 32x32!
    for c in range(c0 + 1, c1):
        wc = wall_base_col + (0 if c == c0 + 1 else (2 if c == c1 - 1 else 1))
        put_opaque(mockup, struct, wc, 4, c, 1)
        put_opaque(mockup, struct, wc, 5, c, 2)

    # Seamless interior floor (rows 3..8, cols c0+1..c1-1)
    for r in range(3, MH - 1):
        for c in range(c0 + 1, c1):
            fv = (c + r) % 3
            put_opaque(mockup, struct, floor_base_col + fv, 0, c, r)

# --- ROOM A: COZY INN & HOME ROOM (cols 0..8) ---
build_room_shell(0, 8, cap_base_col=8, wall_base_col=5, floor_base_col=0, exit_col=4, exit_tile=(9, 7))
# Crimson/Gold 3x3 rug in center (cols 3..5, rows 5..7)
for dr in range(3):
    for dc in range(3):
        put(mockup, struct, dc, 1 + dr, 3 + dc, 5 + dr)
# Windows & wall decor on Inn back wall
put(mockup, struct, 6, 6, 1, 1)          # Curtained red daylight window
put(mockup, home_inn, 4, 0, 3, 1, 2, 2)  # Glowing stone fireplace (cols 3..4, rows 1..2)
put(mockup, home_inn, 11, 0, 6, 1, 2, 2) # Wide bookshelf (cols 6..7, rows 1..2)
put(mockup, home_inn, 9, 4, 2, 1)        # Glowing wall sconce
put(mockup, home_inn, 9, 4, 5, 1)        # Glowing wall sconce
# Reception counter L-shape (cols 1..3, row 4 + col 3, row 3)
put(mockup, home_inn, 0, 2, 1, 4)
put(mockup, home_inn, 1, 2, 2, 4)
put(mockup, home_inn, 6, 2, 3, 4)
put(mockup, home_inn, 7, 2, 3, 3)
put(mockup, home_inn, 14, 2, 2, 4)       # Reception ledger & brass bell!
# Cozy single bed (red quilt) in bottom-right corner + nightstand + potted plant
put(mockup, home_inn, 0, 0, 7, 6, 1, 2)  # Single bed red
put(mockup, home_inn, 12, 3, 6, 6)       # Nightstand with candle
put(mockup, home_inn, 15, 0, 1, 6, 1, 2) # Tall indoor plant
# Dining table + chairs + mugs & roast
put(mockup, home_inn, 5, 3, 6, 4)        # Round tavern table
put(mockup, home_inn, 4, 5, 6, 4)        # Foaming mugs overlay
put(mockup, home_inn, 8, 3, 5, 4)        # Chair facing right
put(mockup, home_inn, 9, 3, 7, 4)        # Chair facing left

# --- ROOM B: MERCHANT SHOP (cols 9..16) ---
build_room_shell(9, 16, cap_base_col=8, wall_base_col=0, floor_base_col=3, exit_col=12, exit_tile=(10, 7))
# Teal/Cream 3x3 rug in shop floor (cols 11..13, rows 5..7)
for dr in range(3):
    for dc in range(3):
        put(mockup, struct, 3 + dc, 1 + dr, 11 + dc, 5 + dr)
# Stocked shelves & racks along back wall
put(mockup, shop_ws, 0, 0, 10, 1, 2, 2)  # Potion & alchemy shelf
put(mockup, shop_ws, 2, 0, 12, 1, 2, 2)  # General goods shelf
put(mockup, shop_ws, 5, 0, 14, 1, 1, 2)  # Weapon rack
put(mockup, shop_ws, 6, 0, 15, 1, 1, 2)  # Armor stand
# Modular Glass Display Cases across shop (cols 10..14, row 4)
put(mockup, shop_ws, 0, 2, 10, 4)
put(mockup, shop_ws, 1, 2, 11, 4)
put(mockup, shop_ws, 1, 2, 12, 4)
put(mockup, shop_ws, 2, 2, 13, 4)
put(mockup, shop_ws, 10, 2, 11, 4)       # Brass merchant scales on display case!
put(mockup, shop_ws, 11, 2, 14, 3)       # Open gold coin chest behind counter
# Produce bin & supply crates in shop foreground
put(mockup, shop_ws, 14, 2, 10, 7, 2, 1) # Produce display bin
put(mockup, shop_ws, 2, 4, 14, 7, 2, 1)  # Crates & barrels cluster
put(mockup, shop_ws, 7, 0, 15, 4, 1, 2)  # Hanging fabric bolts

# --- ROOM C: GEMSMITH CRYSTAL WORKSHOP (cols 17..24) ---
build_room_shell(17, 24, cap_base_col=11, wall_base_col=10, floor_base_col=6, exit_col=20, exit_tile=(8, 7))
# Back wall: Crystal-Forge Furnace, Wall Tool Rack, Arched Daylight Window, Jeweler's Crystal Workbench
put(mockup, shop_ws, 8, 0, 18, 1, 2, 2)  # Stone Crystal-Forge Furnace (cols 18..19, rows 1..2)
put(mockup, shop_ws, 6, 3, 20, 1, 2, 1)  # Wall-mounted tool rack
put(mockup, struct, 11, 6, 22, 1)        # Arched stone daylight window
put(mockup, shop_ws, 15, 3, 23, 1)       # Workshop wall lantern
put(mockup, shop_ws, 10, 0, 22, 2, 2, 2) # Jeweler's Crystal-Cutting Workbench (cols 22..23, rows 2..3)
# Forge equipment & glowing Qualia crystal display pedestals!
put(mockup, shop_ws, 0, 3, 18, 4)        # Heavy iron anvil
put(mockup, shop_ws, 1, 3, 19, 4)        # Quenching water trough
put(mockup, shop_ws, 2, 3, 20, 3)        # Forge bellows
put(mockup, shop_ws, 12, 0, 18, 6, 1, 2) # Glowing Violet Crystal Pedestal
put(mockup, shop_ws, 13, 0, 23, 6, 1, 2) # Glowing Teal Crystal Pedestal
put(mockup, shop_ws, 4, 3, 21, 7, 2, 1)  # Mineral & crystal sorting bins
put(mockup, shop_ws, 3, 3, 19, 7)        # Raw crystal specimen crate

# --- Composite All 5 Existing Qualia Sprites at True 1:1 Scale! ---
sprites = [
    ("/workspace/qualia_out/sprites/innkeeper/final/innkeeper_sheet.png", (2 * T + 16, 3 * T + 26)),  # Innkeeper behind reception counter
    ("/workspace/qualia_out/sprites/final/projector_sheet.png",           (4 * T + 16, 6 * T + 20)),  # Player in Inn on crimson rug
    ("/workspace/qualia_out/sprites/villager/final/villager_sheet.png",   (5 * T + 18, 7 * T + 18)),  # Villager relaxing in Inn
    ("/workspace/qualia_out/sprites/merchant/final/merchant_sheet.png",   (12 * T + 16, 3 * T + 26)), # Merchant behind glass display cases
    ("/workspace/qualia_out/sprites/forge/final/forge_sheet.png",         (21 * T + 16, 5 * T + 22)), # Gemsmith Forge NPC in her workshop!
]
sprites.sort(key=lambda item: item[1][1])
for sp_path, (fx, fy) in sprites:
    sp = Image.open(sp_path).convert("RGBA").crop((0, 0, 64, 64))
    mockup.paste(sp, (fx - 32, fy - 58), sp)

mockup.save(f"{BASE}/previews/indoor_mockup_1x.png")
mockup.resize((mockup.width * 2, mockup.height * 2), Image.NEAREST).save(f"{BASE}/previews/indoor_mockup_2x.png")
print("Saved indoor_mockup_1x.png & indoor_mockup_2x.png", mockup.size)
