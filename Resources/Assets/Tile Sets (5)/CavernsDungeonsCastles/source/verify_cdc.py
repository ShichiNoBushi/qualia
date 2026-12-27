"""Automated checks: hard alpha, sheet multiples of 32, opaque full-tile walls/floors, 3x3 seam check, grass match."""
import json, numpy as np
from PIL import Image
FIN = "/workspace/qualia_out/tilesets/caverns_dungeons_castles/final/"
T = 32
res = {}
def tile(im, c, r):
    return np.array(im.crop((c*T, r*T, c*T+T, r*T+T)))

sheets = {n: Image.open(FIN + n).convert("RGBA") for n in ["cavern_mine.png", "dungeon_castle.png", "outdoor_entrances.png"]}
for n, im in sheets.items():
    a = np.array(im)[:, :, 3]
    bad = int(((a != 0) & (a != 255)).sum())
    res[n] = {"size": list(im.size), "multiple_of_32": im.size[0] % 32 == 0 and im.size[1] % 32 == 0, "semi_transparent_pixels": bad}

opaque_checks = {
 "cavern_mine.png": {
   "rock_floors": [(0,0),(1,0),(2,0)], "slate_floors": [(3,0),(4,0),(5,0)], "pool_frames": [(6,0),(7,0),(8,0)], "chasm": [(9,0)],
   "wall_faces": [(c,4) for c in range(5,13)] + [(c,5) for c in range(5,8)],
   "wall_caps": [(c,r) for c in range(0,5) for r in range(4,7)],
   "transitions": [(c,r) for c in range(0,15) for r in range(1,4)],
 },
 "dungeon_castle.png": {
   "floors": [(c,0) for c in range(0,6)],
   "dungeon_walls": [(c,4) for c in range(0,6)],
   "dungeon_caps": [(c,r) for c in range(11,16) for r in range(1,4)],
   "castle_walls": [(9,6),(10,6),(11,6)],
   "castle_caps": [(c,r) for c in range(4,9) for r in range(6,9)],
 },
}
op = {}
for n, groups in opaque_checks.items():
    for g, cells in groups.items():
        fails = [list(c) for c in cells if (tile(sheets[n], *c)[:, :, 3] != 255).any()]
        op[f"{n}:{g}"] = {"checked": len(cells), "not_fully_opaque": fails}
res["opaque_full_tile_checks"] = op

def seam(im, c, r):
    t = tile(im, c, r)[:, :, :3].astype(int)
    big = np.tile(t, (3, 3, 1))
    # compare wrap-around neighbour difference vs interior neighbour differences
    def coldiff(x): return float(np.abs(big[:, x] - big[:, x-1]).mean())
    def rowdiff(y): return float(np.abs(big[y, :] - big[y-1, :]).mean())
    interior_c = np.mean([coldiff(x) for x in range(1, 96) if x % 32 != 0])
    interior_r = np.mean([rowdiff(y) for y in range(1, 96) if y % 32 != 0])
    seam_c = max(coldiff(32), coldiff(64))
    seam_r = max(rowdiff(32), rowdiff(64))
    return {"seam_col_diff": round(seam_c, 2), "avg_interior_col_diff": round(float(interior_c), 2),
            "seam_row_diff": round(seam_r, 2), "avg_interior_row_diff": round(float(interior_r), 2),
            "seam_free": bool(seam_c <= interior_c * 1.6 + 1.0 and seam_r <= interior_r * 1.6 + 1.0)}
sc = {}
for (c, nm) in [(0,"rock_plain"),(1,"rock_pebbles"),(2,"rock_cracks"),(3,"slate_0"),(4,"slate_1"),(5,"slate_2"),(6,"pool_0"),(7,"pool_1"),(8,"pool_2"),(9,"chasm")]:
    sc["cavern_mine:" + nm] = seam(sheets["cavern_mine.png"], c, 0)
for (c, nm) in [(0,"dungeon_flag_0"),(1,"dungeon_flag_1"),(2,"dungeon_flag_2"),(3,"marble"),(4,"marble_checker"),(5,"marble_inlay")]:
    sc["dungeon_castle:" + nm] = seam(sheets["dungeon_castle.png"], c, 0)
res["seam_3x3_checks"] = sc

# grass pixel match
town = np.array(Image.open("/workspace/qualia_out/tilesets/fantasy_town/final/town_terrain.png").convert("RGBA"))[:32, :32]
ent = sheets["outdoor_entrances.png"]
cliff_top_left = tile(ent, 0, 0)
# cliff top tile: top rows are grass; compare rows 0..12 fully
res["grass_match"] = {
  "cliff_top_L_rows0_12_equal_town_grass": bool((cliff_top_left[:13] == town[:13]).all()),
  "cliff_top_M_rows0_12_equal_town_grass": bool((tile(ent, 1, 0)[:13] == town[:13]).all()),
}
json.dump(res, open("/workspace/qualia_out/tilesets/caverns_dungeons_castles/previews/verification.json", "w"), indent=1)
print(json.dumps(res, indent=1))
