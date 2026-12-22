# Voltkit: Tekkit-style Nether ores (one Nether ore = two Overworld ores).
# Regenerates BNO loot table and smelting overrides under kubejs/data/bno/.
# Usage: python3 -I tools/gen_nether_ores.py mods/BasicNetherOres-<ver>.jar kubejs/data/bno
import json, zipfile, sys, os, copy
jar, out = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(jar)
# material -> Overworld ore of the owning mod (see CLAUDE.md, section 5)
OVERWORLD = {
    "coal": "minecraft:coal_ore", "copper": "minecraft:copper_ore", "diamond": "minecraft:diamond_ore",
    "emerald": "minecraft:emerald_ore", "iron": "minecraft:iron_ore", "lapis": "minecraft:lapis_ore",
    "redstone": "minecraft:redstone_ore",
    "lead": "ic2:lead_ore", "tin": "ic2:tin_ore", "uranium": "ic2:uranium_ore",
    "osmium": "mekanism:osmium_ore",
    "nickel": "railcraft:nickel_ore", "silver": "railcraft:silver_ore", "zinc": "railcraft:zinc_ore",
    "aluminum": "immersiveengineering:ore_aluminum",  # Expanded only (IE owns aluminium)
}
VARIANTS = ("nether", "basalt", "soul")

def double_count(fns):
    fns = copy.deepcopy(fns or [])
    for f in fns:
        if f.get("function") == "minecraft:set_count":
            c = f["count"]
            if isinstance(c, (int, float)):
                f["count"] = c * 2
            elif c.get("type") == "minecraft:uniform":
                c["min"] *= 2; c["max"] *= 2
            elif c.get("type") == "minecraft:constant":
                c["value"] *= 2
            return fns
    return [{"function": "minecraft:set_count", "count": 2.0, "add": False}] + fns

n_loot = n_rec = 0
for m, ore in OVERWORLD.items():
    for v in VARIANTS:
        block = f"{v}_{m}_ore"
        lt = json.loads(z.read(f"data/bno/loot_table/blocks/{block}.json"))
        for pool in lt["pools"]:
            for e in pool["entries"]:
                for ch in e.get("children", []):
                    if ch.get("name") != f"bno:{block}":   # keep the silk-touch branch as is
                        ch["functions"] = double_count(ch.get("functions"))
        p = os.path.join(out, "loot_table", "blocks", f"{block}.json")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        json.dump(lt, open(p, "w"), indent=2); n_loot += 1
        for kind in ("smelting", "blasting"):
            names = [n for n in z.namelist() if n.startswith("data/bno/recipe/") and n.endswith(f"_from_{block}_{kind}.json")]
            for n in names:
                r = json.loads(z.read(n))
                r["result"] = {"id": ore, "count": 2}
                p = os.path.join(out, "recipe", os.path.basename(n))
                os.makedirs(os.path.dirname(p), exist_ok=True)
                json.dump(r, open(p, "w"), indent=2); n_rec += 1
print("loot tables:", n_loot, "recipes:", n_rec)
