# Regenerates kubejs/data/voltkit/pe_custom_conversions/ic2.json from the IC2 jar.
# Usage: python3 -I tools/gen_ic2_emc.py mods/ic2-neoforge-<ver>.jar kubejs/data/voltkit/pe_custom_conversions/ic2.json
import json, zipfile, sys, re, os
jar, out = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(jar)
TYPES = {"macerator", "compressor", "extractor", "metal_former_cutting", "metal_former_extruding",
         "metal_former_rolling", "block_cutter", "centrifuge"}
# inputs we never convert from: ore processing (keeps ProjectE's ore/raw-ore blacklist semantics),
# fluids/cells, UU-matter, scrap, reactor products, containers with contents
BAD_IN = re.compile(r"(ores/|raw_materials/|storage_blocks/raw_|_ore$|raw_|crushed_|purified_|_cell$|bucket|uu_matter|scrap|depleted|filled_tin_can|plutonium|rtg_|^ic2:uranium$|plant_ball|bio_chaff|weed|leaves|saplings|seeds|melon|pumpkin|wheat|potato|carrot|cactus|sugar_cane|tall_grass|nether_gold_ore|gilded_blackstone|air_cell|empty_cell)")
BAD_OUT = re.compile(r"(_cell$|uu_matter|scrap|bio_chaff|iodine|small_sulfur_dust|coffee_powder|air_cell)")

def ing(x):
    if isinstance(x, list):
        return None  # alternatives: skip
    if "tag" in x: key = {"tag": x["tag"]}; name = x["tag"]
    elif "item" in x: key = {"id": x["item"]}; name = x["item"]
    else: return None
    if BAD_IN.search(name): return None
    d = {"type": "projecte:item", **key}
    n = x.get("count", 1)
    if n != 1: d["amount"] = n
    return d

convs = {}
for n in sorted(z.namelist()):
    m = re.match(r"data/ic2/recipe/([a-z_]+)/(.+)\.json$", n)
    if not m or m.group(1) not in TYPES: continue
    r = json.loads(z.read(n))
    res = r.get("result")
    if isinstance(res, list):
        if len(res) != 1: continue  # multi-output machine recipes are skipped
        res = res[0]
    oid = res.get("item") or res.get("id")
    if not oid or not oid.startswith("ic2:") or BAD_OUT.search(oid): continue
    src = r.get("ingredient")
    if src is None: continue
    i = ing(src)
    if i is None: continue
    src_name = i.get("id") or i.get("tag")
    # skip recycling recipes (part -> dust); they only duplicate existing values
    if oid.endswith("_dust") and re.search(r"(casing|fuel_rod|tin_can|dense_|_plate|plates/|ingots/steel)", src_name):
        continue
    c = {"ingredients": [i], "output": {"type": "projecte:item", "id": oid}}
    if res.get("count", 1) != 1: c["count"] = res["count"]
    convs.setdefault(m.group(1), []).append(c)

# 1 dust -> 9 tiny piles (IC2 only has the 9 tiny -> 1 dust direction as a recipe)
small = []
for m in ["bronze", "copper", "gold", "iron", "lapis", "lead", "lithium", "obsidian", "silver", "tin", "sulfur", "diamond"]:
    small.append({"count": 9, "ingredients": [{"type": "projecte:item", "id": f"ic2:{m}_dust"}],
                  "output": {"type": "projecte:item", "id": f"ic2:small_{m}_dust"}})
# coal dust from coal (macerator recipe lists a single item and is filtered as 'coal' passes; keep explicit)
groups = {
    "ic2_machines": {"comment": "IC2 machine recipes (macerator, compressor, extractor, metal former, block cutter, single-output centrifuge) mirrored 1:1 so ProjectE derives EMC from the inputs. Ore processing, fluids/cells, UU-matter, scrap and reactor products are deliberately not mapped.",
                     "conversions": [c for k in sorted(convs) for c in convs[k]]},
    "ic2_small_dusts": {"comment": "Tiny piles of dust are worth 1/9 of the dust.", "conversions": small},
    "ic2_fluid_and_canner": {"comment": "IC2 recipes that use water or a canner. Water is free in ProjectE; coolant uses the cheapest IC2 recipe (distilled water + 1 lapis dust) so cheap coolant cells cannot be sold for more than they cost.",
        "conversions": [
            {"ingredients": [{"type": "projecte:item", "id": "ic2:fuel_rod"}, {"type": "projecte:item", "id": "ic2:uranium"}],
             "output": {"type": "projecte:item", "id": "ic2:uranium_fuel_rod"}},
            {"ingredients": [{"type": "projecte:item", "id": "ic2:empty_cell"}, {"type": "projecte:item", "tag": "c:dusts/lapis"}],
             "output": {"type": "projecte:item", "id": "ic2:coolant_cell"}},
            {"ingredients": [{"type": "projecte:item", "tag": "c:dusts/coal"}],
             "output": {"type": "projecte:item", "id": "ic2:coal_fuel_dust"}},
            {"ingredients": [{"type": "projecte:item", "tag": "c:dusts/tin"}],
             "output": {"type": "projecte:item", "id": "ic2:hydrated_tin_dust"}},
            {"count": 9, "ingredients": [{"type": "projecte:item", "id": "ic2:uranium_238"}],
             "output": {"type": "projecte:item", "id": "ic2:small_uranium_238"}}]},
    "ic2_iridium": {"comment": "9 iridium shards compress into iridium ore.",
                    "conversions": [{"ingredients": [{"type": "projecte:item", "amount": 9, "id": "ic2:iridium_shard"}],
                                     "output": {"type": "projecte:item", "id": "ic2:iridium_ore"}}]},
}
values = {"before": [
    {"type": "projecte:item", "id": "ic2:resin", "emc_value": 24},
    {"type": "projecte:item", "id": "ic2:scrap", "emc_value": 8},
    {"type": "projecte:item", "id": "ic2:iridium_shard", "emc_value": 1333},
    {"type": "projecte:item", "id": "ic2:small_uranium_235", "emc_value": 4096},
    {"type": "projecte:item", "id": "ic2:coffee_beans", "emc_value": 24},
    {"type": "projecte:item", "id": "ic2:hops", "emc_value": 24},
    {"type": "projecte:item", "id": "ic2:terra_wart", "emc_value": 24},
    {"type": "projecte:item", "id": "ic2:milk_wart", "emc_value": 24},
    {"type": "projecte:item", "id": "ic2:weed", "emc_value": 1},
    {"type": "projecte:item", "id": "ic2:rubber_leaves", "emc_value": 1},
]}
doc = {"comment": "Voltkit: EMC values for IndustrialCraft 2 Refactored. Generated from IC2 machine recipes; see CLAUDE.md for the rationale.",
       "groups": groups, "values": values}
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(doc, open(out, "w"), indent=2)
print({k: len(v) for k, v in convs.items()}, "small", len(small))
