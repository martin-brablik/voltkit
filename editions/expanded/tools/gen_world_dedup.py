# Voltkit Expanded: one mod per kind of world feature (structures, small structures).
#
# Owners (see CLAUDE.md, "Rozhodnutí (Expanded)"):
#   villages, pillager outposts ........ Towns and Towers (+ vanilla)
#   mineshafts, dungeons, strongholds,
#   desert/jungle temples, witch huts,
#   ocean monuments, desert wells ....... YUNG's
#   Nether ............................... Incendium (+ BNO ores)
#   End .................................. BetterEnd
#   wild tomatoes/onions/carrots/potatoes/beetroots ... Farmer's Delight
# Repurposed Structures and Terralith keep everything nobody else does (mansions, cities, ruins,
# Terralith mage towers/spires/lodges, RS structures in the Nether/End that Incendium/BetterEnd lack...).
# Igloos are not deduplicated: vanilla ones are snowy only, RS adds grassy/stone/mangrove/mushroom
# igloos in other biomes and Terralith one only in its snowy cherry grove, so they never overlap.
#
# A structure set is switched off by an empty "structures" list (the same trick Terralith uses for
# its own "disable.custom_structures" overlay); partially used sets keep only the listed entries.
# Placement is copied from the jar so salts and spacing stay untouched.
#
# Usage (from the instance folder):  python3 -I tools/gen_world_dedup.py
import glob, json, os, zipfile

INSTANCE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KJS = os.path.join(INSTANCE, "kubejs", "data")

# jar glob -> {structure_set: None (disable) | [structures to remove]}
STRUCTURE_SETS = {
    "repurposed_structures-*.jar": {
        "repurposed_structures:villages_overworld": None,   # Towns and Towers
        "repurposed_structures:villages_mushroom": None,    # Towns and Towers
        "repurposed_structures:villages_nether": None,      # Incendium piglin village
        "repurposed_structures:outposts_overworld": None,   # Towns and Towers
        "repurposed_structures:outposts_ocean": None,       # Towns and Towers
        "repurposed_structures:mineshafts_overworld": None, # YUNG's Better Mineshafts
        "repurposed_structures:mineshafts_ocean": None,     # YUNG's Better Mineshafts
        "repurposed_structures:witch_huts_overworld": None, # YUNG's Better Witch Huts
        "repurposed_structures:pyramids_overworld": None,   # YUNG's Better Desert Temples
        "repurposed_structures:pyramids_mushroom": None,    # YUNG's Better Desert Temples
        "repurposed_structures:temples_overworld": None,    # YUNG's Better Jungle Temples
        "repurposed_structures:monuments_overworld": None,  # YUNG's Better Ocean Monuments
        "repurposed_structures:shipwrecks_end": None,       # BetterEnd crashed ship
    },
    "Terralith_*.jar": {
        "terralith:rare_village": None,                     # fortified villages -> Towns and Towers
        "terralith:underground_dungeon": None,              # frosted dungeon -> YUNG's Better Dungeons
        "terralith:regular": ["terralith:witch_hut",        # YUNG's Better Witch Huts
                              "terralith:desert_outpost"],  # Towns and Towers
    },
    "adastra-*.jar": {
        "ad_astra:oil_well": None,                          # oil comes only from BuildCraft
    },
}

# jar glob -> biome modifiers (path under data/<ns>/neoforge/biome_modifier/) replaced by neoforge:none
BIOME_MODIFIERS = {
    "repurposed_structures-*.jar": [
        # dungeons -> YUNG's Better Dungeons (End dungeon stays, nobody else has one)
        *[f"repurposed_structures:dungeons/{b}" for b in (
            "badlands", "dark_forest", "deep", "desert", "icy", "jungle", "mushroom", "nether",
            "ocean_cold", "ocean_frozen", "ocean_lukewarm", "ocean_neutral", "ocean_warm", "snow",
            "swamp", "vanilla_deep_removal")],
        # wells -> YUNG's Extras (Nether well stays)
        *[f"repurposed_structures:wells/{b}" for b in (
            "badlands", "cherry", "forest", "mossy_stone", "mushroom", "snow")],
    ],
    # wild crops that Farmer's Delight already scatters (FD owns tomato and onion); F&C keeps its own
    # (barley, corn, emmer, lettuce, oat, strawberry, nettle, ribwort) and the abandoned fields
    "letsdo-farm_and_charm-*.jar": [
        *[f"farm_and_charm:add_wild_{c}" for c in ("tomatoes", "onions", "carrots", "potatoes", "beetroots")],
    ],
}


def jar(pattern):
    found = glob.glob(os.path.join(INSTANCE, "mods", pattern))
    if len(found) != 1:
        raise SystemExit(f"expected exactly one jar for {pattern}, found {found}")
    return zipfile.ZipFile(found[0])


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def main():
    for pattern, sets in STRUCTURE_SETS.items():
        z = jar(pattern)
        for set_id, remove in sets.items():
            ns, name = set_id.split(":")
            rel = f"data/{ns}/worldgen/structure_set/{name}.json"
            data = json.loads(z.read(rel))
            if remove is None:
                data["structures"] = []
            else:
                present = {e["structure"] for e in data["structures"]}
                missing = set(remove) - present
                if missing:
                    raise SystemExit(f"{set_id}: {sorted(missing)} not in the set any more, check the mod update")
                data["structures"] = [e for e in data["structures"] if e["structure"] not in remove]
            write(os.path.join(KJS, ns, "worldgen", "structure_set", name + ".json"), data)
            print(f"{set_id}: {'off' if remove is None else 'kept ' + ', '.join(e['structure'] for e in data['structures'])}")
    for pattern, mods in BIOME_MODIFIERS.items():
        z = jar(pattern)
        for mod_id in mods:
            ns, name = mod_id.split(":")
            rel = f"data/{ns}/neoforge/biome_modifier/{name}.json"
            z.getinfo(rel)  # fails loudly if the mod renamed it
            write(os.path.join(KJS, ns, "neoforge", "biome_modifier", name + ".json"), {"type": "neoforge:none"})
        print(f"{pattern}: {len(mods)} biome modifiers off")


if __name__ == "__main__":
    main()
