"""Write final/caverns_dungeons_castles_tileset.json describing every tile/piece."""
import json
from PIL import Image
FIN = "/workspace/qualia_out/tilesets/caverns_dungeons_castles/final/"

def it(name, col, row, w=1, h=1, **kw):
    d = {"name": name, "col": col, "row": row, "w": w, "h": h}
    d.update(kw); return d

def set13(name, oc, orow, feature, base):
    return {"name": name, "feature": feature, "surrounding": base,
            "outer_3x3": {"col": oc, "row": orow, "w": 3, "h": 3, "layout": "TL T TR / L C R / BL B BR"},
            "inner_2x2": {"col": oc + 3, "row": orow, "w": 2, "h": 2, "layout": "iTL iTR / iBL iBR"}}

J = {
 "name": "Qualia Caverns, Dungeons, Castles & Outdoor Entrances Tileset Pack",
 "tile_size": [32, 32],
 "style": "Magi-Nation (GBC) inspired full-color 3/4 top-down RPG pixel art, plum-charcoal outlines RGB(38,27,42), palette matched to Fantasy Town / Indoors / Outdoors; hard 0/255 alpha",
 "coordinates": "col/row are 32x32 atlas cells; w/h in tiles",
 "godot4_setup": {"recommended_nodes": ["Ground TileMapLayer for floors/transitions", "Walls/Objects TileMapLayer (y-sort) for walls, props and multi-tile entrances"],
                  "atlas_source_settings": {"texture_region_size": [32, 32]},
                  "terrain_sets": "13-tile convention (Match Corners and Sides): 3x3 outer block + 2x2 inner corners directly to its right"},
 "wall_rule": "All wall faces, wall caps and bottom wall rows are flush to the full 32x32 tile (x=0..31, y=0..31), fully opaque, with no baked-in floor strips.",
 "sheets": {}
}

cav = {
 "size_px": [512, 384], "grid": [16, 12],
 "floors_row0": [it("rock_floor_plain", 0, 0), it("rock_floor_pebbles", 1, 0), it("rock_floor_cracks", 2, 0),
                it("slate_floor_plain", 3, 0), it("slate_floor_sheen", 4, 0), it("slate_floor_puddle", 5, 0),
                it("crystal_pool_f0", 6, 0), it("crystal_pool_f1", 7, 0), it("crystal_pool_f2", 8, 0, note="animate at ~4 fps"),
                it("chasm_void", 9, 0)],
 "transitions_13tile": [set13("rock_to_slate", 0, 1, "slate", "rock"), set13("rock_to_crystal_pool", 5, 1, "pool", "rock"),
                        set13("rock_to_chasm", 10, 1, "chasm", "rock")],
 "cavern_wall_caps": {"outer_3x3": {"col": 0, "row": 4, "w": 3, "h": 3, "layout": "TL T TR / L void R / BL B BR over dark cave void"},
                      "inner_corners_2x2": {"col": 3, "row": 4, "w": 2, "h": 2, "layout": "iTL iTR / iBL iBR"},
                      "note": "organic rocky rim; (3,6) and (4,6) unused"},
 "cavern_wall_faces_row4": [it("rock_wall_plain", 5, 4), it("rock_wall_cracked", 6, 4), it("rock_wall_mossy_damp", 7, 4),
                            it("rock_wall_crystal_veins_violet", 8, 4), it("rock_wall_crystal_veins_teal", 9, 4),
                            it("rock_wall_shadowed_overhang", 10, 4), it("rock_wall_left_edge", 11, 4), it("rock_wall_right_edge", 12, 4)],
 "cavern_wall_bottom_and_openings_row5": [it("rock_wall_bottom_row", 5, 5, note="dark contact line at y=31, no floor strip"),
                            it("rock_wall_bottom_mossy", 6, 5), it("rock_wall_bottom_crystal_violet", 7, 5),
                            it("cave_tunnel_arch_top_wall", 8, 5), it("cave_tunnel_arch_top_wall_glints", 9, 5),
                            it("cave_exit_bottom_marker", 10, 5), it("carved_stone_steps", 11, 5), it("wooden_ladder", 12, 5)],
 "mine_supports": [it("timber_post_a", 0, 7, 1, 2), it("timber_post_b", 1, 7, 1, 2), it("timber_beam_overhead", 2, 7),
                   it("timber_braced_archway", 3, 7, 2, 2)],
 "minecart_tracks_row7": [it("track_h", 5, 7), it("track_v", 6, 7), it("track_bend_top_right", 7, 7), it("track_bend_top_left", 8, 7),
                          it("track_bend_bottom_right", 9, 7), it("track_bend_bottom_left", 10, 7), it("track_t_junction_branch_down", 11, 7),
                          it("track_end_buffer", 12, 7)],
 "minecarts": [it("minecart_ore_32", 13, 7), it("minecart_ore_64", 14, 7, 2, 1)],
 "bridges": [it("rope_plank_bridge_h_left", 5, 8), it("rope_plank_bridge_h_mid", 6, 8), it("rope_plank_bridge_h_right", 7, 8),
             it("rope_plank_bridge_v_top", 8, 8), it("rope_plank_bridge_v_mid", 8, 9), it("rope_plank_bridge_v_bottom", 8, 10)],
 "cave_props": [it("stalagmite_small", 9, 8), it("stalagmite_tall", 10, 8, 1, 2), it("crystal_formation_violet_tall", 11, 8, 1, 2),
                it("crystal_formation_teal_tall", 12, 8, 1, 2), it("crystal_formation_violet_small", 13, 8), it("crystal_formation_teal_small", 14, 8),
                it("gold_ore_rock", 15, 8), it("iron_ore_rock", 15, 9), it("rock_pile", 9, 9),
                it("glowing_cave_mushrooms_teal", 13, 9), it("glowing_cave_mushrooms_violet", 14, 9),
                it("pickaxe_and_crate", 9, 10), it("rubble_pile", 10, 10), it("hanging_mine_lantern", 15, 10)],
}

dun = {
 "size_px": [512, 448], "grid": [16, 14],
 "floors_and_hazards_row0": [it("dungeon_flagstone_plain", 0, 0), it("dungeon_flagstone_cracked", 1, 0), it("dungeon_flagstone_mossy_cracked", 2, 0),
     it("castle_marble_cream_slate", 3, 0), it("castle_marble_grand_checkerboard", 4, 0), it("castle_marble_inlaid_border", 5, 0),
     it("floor_drainage_grate", 6, 0), it("spike_trap_retracted", 7, 0), it("spike_trap_extended", 8, 0), it("bones_and_rubble", 9, 0),
     it("wooden_barrel", 10, 0), it("wooden_crate", 11, 0), it("wall_torch_lit", 12, 0), it("ornate_chair_a", 13, 0), it("ornate_chair_b", 14, 0),
     it("potted_marble_urn", 15, 0)],
 "carpets": {"royal_crimson_gold_3x3": {"col": 0, "row": 1, "w": 3, "h": 3}, "royal_sapphire_silver_3x3": {"col": 3, "row": 1, "w": 3, "h": 3},
     "crimson_runner_h_LMR": {"col": 6, "row": 1, "w": 3, "h": 1}, "crimson_runner_v_TMB": {"col": 9, "row": 1, "w": 1, "h": 3},
     "sapphire_runner_h_LMR": {"col": 6, "row": 2, "w": 3, "h": 1}, "sapphire_runner_v_TMB": {"col": 10, "row": 1, "w": 1, "h": 3},
     "note": "carpets are transparent outside the rug so they lay over any floor"},
 "dungeon_wall_caps": {"outer_3x3": {"col": 11, "row": 1, "w": 3, "h": 3}, "inner_corners_2x2": {"col": 14, "row": 1, "w": 2, "h": 2}},
 "dungeon_walls_row4": [it("dungeon_wall_plain", 0, 4), it("dungeon_wall_mossy", 1, 4), it("dungeon_wall_chains_shackles", 2, 4),
     it("dungeon_wall_iron_ring", 3, 4), it("dungeon_wall_barred_high_grate", 4, 4), it("dungeon_wall_top_trim", 5, 4)],
 "prison_bars_and_doors": [it("prison_bars_h", 6, 4), it("prison_bars_v", 7, 4), it("prison_bars_corner_junction", 8, 4),
     it("cell_door_closed", 9, 4), it("cell_door_open", 10, 4), it("iron_banded_dungeon_door_closed", 11, 4, 1, 2),
     it("iron_banded_dungeon_door_open", 12, 4, 1, 2), it("dungeon_stairs_up", 13, 4, 1, 2), it("dungeon_stairs_down", 14, 4, 1, 2),
     it("iron_brazier_lit", 15, 4, 1, 2)],
 "portcullis": [it("stone_portcullis_closed", 0, 6, 2, 2), it("stone_portcullis_open", 2, 6, 2, 2)],
 "castle_wall_caps": {"outer_3x3": {"col": 4, "row": 6, "w": 3, "h": 3}, "inner_corners_2x2": {"col": 7, "row": 6, "w": 2, "h": 2}},
 "castle_walls": [it("castle_ashlar_plain", 9, 6), it("castle_fluted_pilaster", 10, 6), it("castle_recessed_arch", 11, 6),
     it("stained_glass_gothic_royal", 12, 6, 1, 2), it("stained_glass_gothic_alt", 13, 6, 1, 2),
     it("royal_banner_crimson", 14, 6, 1, 2), it("royal_banner_sapphire", 15, 6, 1, 2)],
 "royal_props": [it("gilded_throne", 0, 9, 1, 2), {"name": "raised_dais_3x2", "col": 1, "row": 9, "w": 3, "h": 2, "layout": "top L M R / bottom L M R (front step face, carpet runner down middle)"},
     it("brass_candelabra", 4, 9, 1, 2), it("suit_of_knight_armor", 5, 9, 1, 2), it("crystal_pedestal", 6, 9, 1, 2),
     it("banquet_table_L", 7, 9), it("banquet_table_M", 8, 9), it("banquet_table_R", 9, 9), it("iron_brazier_unlit", 10, 9, 1, 2)],
 "castle_doors_and_stairs": [it("grand_double_castle_door_closed", 0, 11, 2, 2), it("grand_double_castle_door_open", 2, 11, 2, 2),
     it("grand_carpeted_stairs_up", 4, 11, 2, 2), it("grand_carpeted_stairs_down", 6, 11, 2, 2)],
}

ent = {
 "size_px": [512, 416], "grid": [16, 13],
 "cliff_kit": {"region": {"col": 0, "row": 0, "w": 5, "h": 3},
     "top_lip_row0": ["L", "M", "R", "inner_L", "inner_R"], "mid_face_row1": ["L", "M", "R", "crevice", "moss"], "bottom_row2": ["L", "M", "R", "end_L", "end_R"],
     "note": "same layout and pixel style as the earth cliff kit in town_terrain.png (rows 7-9, cols 0-4); grass is copied pixel-for-pixel from town_terrain.png grass_plain"},
 "cave_entrances": [it("cave_entrance_96x64", 5, 0, 3, 2), it("cave_entrance_96x96", 8, 0, 3, 3),
     it("cave_entrance_boulder_blocked_96x96", 11, 0, 3, 3), it("cave_entrance_boarded_up_96x64", 5, 2, 3, 2)],
 "mine_entrances": [it("timbered_mine_entrance_96x64", 8, 3, 3, 2), it("timbered_mine_entrance_96x96", 11, 3, 3, 3)],
 "crypt_entrances": [it("ancient_crypt_entrance_96x96", 0, 3, 3, 3), it("ground_level_cellar_crypt_stair_hatch_64x64", 3, 3, 2, 2)],
 "transition_props": [it("stone_dirt_path_grass_a", 5, 4), it("stone_dirt_path_grass_b", 6, 4), it("mine_track_end_on_dirt", 7, 4),
     it("mine_track_end_on_grass", 5, 5), it("outdoor_brazier", 6, 5), it("warning_signpost", 7, 5),
     it("mossy_boulder_a", 14, 3), it("outdoor_torch", 15, 3, 1, 2), it("mossy_boulder_b", 11, 9)],
 "castle_exterior": [it("battlement_wall_left", 0, 6, 1, 2), it("battlement_wall_mid", 1, 6, 1, 2), it("battlement_wall_right", 2, 6, 1, 2),
     it("tower_cap_crenellated", 3, 6, 2, 3),
     it("gatehouse_portcullis_closed", 5, 6, 4, 3), it("gatehouse_portcullis_open", 9, 6, 4, 3), it("gatehouse_no_portcullis", 5, 9, 4, 3),
     it("portcullis_insert_closed", 9, 9, 1, 2, note="transparent around bars; overlay on gatehouse_no_portcullis arch"),
     it("portcullis_insert_open", 10, 9, 1, 2)],
}
for n, d in [("cavern_mine.png", cav), ("dungeon_castle.png", dun), ("outdoor_entrances.png", ent)]:
    im = Image.open(FIN + n); assert list(im.size) == d["size_px"], (n, im.size)
    J["sheets"][n] = d
json.dump(J, open(FIN + "caverns_dungeons_castles_tileset.json", "w"), indent=1)
print("json ok")
