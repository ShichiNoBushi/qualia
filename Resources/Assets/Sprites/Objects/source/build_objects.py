"""Build all standalone object sprites into ../final/<category>/ and write objects_manifest.json."""
import os, json
from objlib import *  # noqa
import obj_items as I
import obj_mech as M

ROOT = "/workspace/qualia_out/objects"
FINAL = os.path.join(ROOT, "final")

REG = []  # (category, name, image, size, state, anim_group, note)

def add(cat, name, im, state=None, anim=None, note=""):
    REG.append(dict(category=cat, name=name, im=im, state=state, anim=anim, note=note))

# signs
add("signs", "sign_wood", I.sign_wood(), note="Classic wooden post sign.")
add("signs", "sign_directional", I.sign_directional(), note="Two-way arrow signpost.")
add("signs", "sign_stone_milepost", I.sign_stone_milepost(), note="Carved roadside stone marker.")
add("signs", "notice_board", I.notice_board(), note="Town bulletin board with pinned notices (matches town_props notice board style).")
add("signs", "mailbox", I.mailbox(), note="Cottage mailbox with red flag.")
for kind, ids in (("metal", (1, 2)), ("wood", (3, 4)), ("slate", (5, 6)), ("amber", (7, 8))):
    add("signs", f"sign_board_{kind}", I.sign_project_style(kind, False),
        note=f"Redraw of project placeholder sign_{ids[0]}.png ({kind} board), plain.")
    add("signs", f"sign_board_{kind}_notice", I.sign_project_style(kind, True),
        note=f"Redraw of project placeholder sign_{ids[1]}.png ({kind} board with posted notice).")

# chests & loot
for style in ("wood", "ornate", "crystal"):
    add("chests_loot", f"chest_{style}_closed", I.chest(style, False), state="closed", anim=f"chest_{style}",
        note="Drop-in for chest.tscn animation 'closed'.")
    add("chests_loot", f"chest_{style}_open", I.chest(style, True), state="opened", anim=f"chest_{style}",
        note="Drop-in for chest.tscn animation 'opened'.")
add("chests_loot", "loot_pouch", I.loot_pouch())
add("chests_loot", "coin_bag", I.coin_bag())
add("chests_loot", "key_gold", I.key_gold())
add("chests_loot", "potion_red", I.potion(RED_POT))
add("chests_loot", "potion_blue", I.potion(BLUE_POT))

# containers
add("containers", "pot_clay", I.pot_clay(), state="intact", anim="pot_clay")
add("containers", "pot_clay_broken", I.pot_clay_broken(), state="broken", anim="pot_clay")
add("containers", "barrel_wood", I.barrel_wood(), state="intact", anim="barrel_wood")
add("containers", "barrel_wood_broken", I.barrel_wood_broken(), state="broken", anim="barrel_wood")
add("containers", "crate_wood", I.crate_wood(), state="intact", anim="crate_wood")
add("containers", "crate_wood_broken", I.crate_wood_broken(), state="broken", anim="crate_wood")
add("containers", "grain_sack", I.grain_sack())
add("containers", "pushable_boulder", I.pushable_boulder())

# mechanisms & doors
add("mechanisms_doors", "lever_off", M.lever(False), state="off", anim="lever")
add("mechanisms_doors", "lever_on", M.lever(True), state="on", anim="lever")
add("mechanisms_doors", "pressure_plate_up", M.pressure_plate(False), state="up", anim="pressure_plate")
add("mechanisms_doors", "pressure_plate_down", M.pressure_plate(True), state="down", anim="pressure_plate")
add("mechanisms_doors", "crystal_switch_off", M.crystal_switch(False), state="off", anim="crystal_switch")
add("mechanisms_doors", "crystal_switch_on", M.crystal_switch(True), state="on", anim="crystal_switch")
add("mechanisms_doors", "door_wood_closed", M.door_wood(False), state="closed", anim="door_wood")
add("mechanisms_doors", "door_wood_open", M.door_wood(True), state="open", anim="door_wood")
add("mechanisms_doors", "gate_fence_closed", M.gate_fence(False), state="closed", anim="gate_fence")
add("mechanisms_doors", "gate_fence_open", M.gate_fence(True), state="open", anim="gate_fence")
add("mechanisms_doors", "gate_iron_closed", M.gate_iron(False), state="closed", anim="gate_iron")
add("mechanisms_doors", "gate_iron_open", M.gate_iron(True), state="open", anim="gate_iron")

# lights & shrines
add("lights_shrines", "campfire_unlit", M.campfire(None), state="unlit")
for f in range(3):
    add("lights_shrines", f"campfire_lit_{f+1}", M.campfire(f), state=f"lit_{f+1}", anim="campfire_lit")
add("lights_shrines", "brazier_unlit", M.brazier(None), state="unlit")
for f in range(2):
    add("lights_shrines", f"brazier_lit_{f+1}", M.brazier(f), state=f"lit_{f+1}", anim="brazier_lit")
add("lights_shrines", "lamp_post_unlit", M.lamp_post(False), state="unlit", anim="lamp_post", note="Matches town_props lamp post.")
add("lights_shrines", "lamp_post_lit", M.lamp_post(True), state="lit", anim="lamp_post", note="Matches town_props lamp post.")
add("lights_shrines", "shrine_healing", M.shrine_healing())
add("lights_shrines", "well_stone", M.well_stone(), note="Matches town_props wishing well.")

# crystals & wild sparks
add("crystals_wild", "qualia_crystal_violet", M.qualia_crystal(CRYSTAL_V))
add("crystals_wild", "qualia_crystal_teal", M.qualia_crystal(CRYSTAL_T))
add("crystals_wild", "qualia_crystal_fire", M.qualia_crystal(FIRE_CR), note="Fire type colour.")
add("crystals_wild", "qualia_crystal_earth", M.qualia_crystal(EARTH_C), note="Earth type colour (gold/amber, per TypeData/earth.tres).")
add("crystals_wild", "qualia_crystal_generic", M.qualia_crystal_generic(), note="Clear generic Qualia crystal (battles award 'generic qualia crystals').")
for f in range(3):
    add("crystals_wild", f"wild_spark_{f+1}", M.wild_spark(f), state=f"frame_{f+1}", anim="wild_spark",
        note="Overworld wild-encounter spark (small), 32x32 like sparkle_small_anim.png frames.")
for f in range(3):
    add("crystals_wild", f"wild_spark_rare_{f+1}", M.wild_spark(f, pal=SPARK_RARE), state=f"frame_{f+1}", anim="wild_spark_rare",
        note="Rare wild spark (red/pink, matches sparkle_rare_anim.png palette).")
for f in range(3):
    add("crystals_wild", f"wild_spark_large_{f+1}", M.wild_spark(f, size=64), state=f"frame_{f+1}", anim="wild_spark_large",
        note="Large wild spark, 64x64 like spark_large_anim.png frames.")


def main():
    manifest = {
        "name": "Qualia standalone object sprites",
        "tile_unit": [32, 32],
        "style": "Magi-Nation (GBC) inspired full-color pixel art, outline RGB(38,27,42), hard 0/255 alpha",
        "anchor_note": "Grounded objects sit with their base near the bottom-center of the image (about 2-4 px above the bottom edge, like the character feet anchor at y~58 of 64). Set the Sprite2D/AnimatedSprite2D so the node origin is at bottom-center for Y-sorting, e.g. for a 32x32 sprite centered=true with offset (0,-14) puts the origin near y=30; hovering sparks are centered in their frame.",
        "files": [],
    }
    counts = {}
    for r in REG:
        if r["im"] is None:
            continue
        d = os.path.join(FINAL, r["category"])
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, r["name"] + ".png")
        im = enforce_hard_alpha(r["im"].convert("RGBA"))
        im.save(p)
        bb = im.getbbox()
        manifest["files"].append({
            "path": f"{r['category']}/{r['name']}.png",
            "size": list(im.size),
            "category": r["category"],
            "state": r["state"],
            "animation_group": r["anim"],
            "content_bbox": list(bb) if bb else None,
            "note": r["note"],
        })
        counts[r["category"]] = counts.get(r["category"], 0) + 1
    manifest["counts_by_category"] = counts
    manifest["total"] = sum(counts.values())
    with open(os.path.join(FINAL, "objects_manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(counts, manifest["total"])

if __name__ == "__main__":
    main()
