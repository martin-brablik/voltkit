# Voltkit: fixes the ore loot tables of IC2 Refactored 1.4.1.
#
# Their Silk Touch check still uses the 1.20 item-predicate format ({"enchantments": [...]} directly
# in the predicate). 1.21.1 ignores the unknown field, so the "silk touch" branch matches any tool and
# tin, lead and uranium ores always drop the ore block instead of raw tin/lead/uranium. The copies
# written here use the 1.21 format ({"predicates": {"minecraft:enchantments": [...]}}); everything else
# (fortune, explosion decay, items) stays as IC2 ships it.
#
# Reinforced glass has the same broken check but is left alone on purpose: it therefore always drops
# itself (as in classic IC2); fixing it would make it break into nothing without Silk Touch.
#
# Usage (from the instance folder):  python3 -I tools/fix_ic2_ore_loot.py mods/ic2-neoforge-<ver>.jar
# Writes kubejs/data/ic2/loot_table/blocks/<ore>.json. Delete them once IC2 fixes its loot tables.
import json, os, sys, zipfile

INSTANCE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORES = ["tin_ore", "deepslate_tin_ore", "lead_ore", "deepslate_lead_ore", "uranium_ore", "deepslate_uranium_ore"]
OUT = os.path.join(INSTANCE, "kubejs", "data", "ic2", "loot_table", "blocks")


def fix(node):
    """Moves old-style enchantment predicates of match_tool conditions to the 1.21 format."""
    fixed = 0
    if isinstance(node, dict):
        if node.get("condition") == "minecraft:match_tool":
            pred = node.get("predicate", {})
            if "enchantments" in pred:
                old = pred.pop("enchantments")
                pred.setdefault("predicates", {})["minecraft:enchantments"] = [
                    {"enchantments": e["enchantment"], "levels": e["levels"]} if "enchantment" in e else e for e in old]
                fixed += 1
        for v in node.values():
            fixed += fix(v)
    elif isinstance(node, list):
        for v in node:
            fixed += fix(v)
    return fixed


def main(jar):
    z = zipfile.ZipFile(jar)
    os.makedirs(OUT, exist_ok=True)
    for ore in ORES:
        table = json.loads(z.read(f"data/ic2/loot_table/blocks/{ore}.json"))
        n = fix(table)
        if not n:
            print(f"{ore}: already in the 1.21 format, nothing written (delete an old override if there is one)")
            continue
        with open(os.path.join(OUT, f"{ore}.json"), "w", encoding="utf-8") as f:
            json.dump(table, f, indent=2)
            f.write("\n")
        print(f"{ore}: fixed {n} silk touch check(s)")


if __name__ == "__main__":
    main(sys.argv[1])
