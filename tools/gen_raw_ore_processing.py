# Voltkit: Mekanism processes one raw ore like one ore block.
#
# Mekanism takes raw ore in threes (Enrichment 3 -> 4 dust, Injection 3 -> 8 shards, Dissolution
# 3 -> 2000 mB slurry), so one or two raw ores stay behind in the input slot and block the machine
# for other items. Each raw-ore recipe here takes a single raw ore and gives what the matching ore
# block gives (Enrichment 2 dust, Purification 3 clumps, Injection 4 shards, Dissolution 1000 mB);
# a raw-ore block gives nine times that. Chemical inputs stay as Mekanism has them.
#
# Mekanism's recipes are overridden under their own ids in kubejs/data/mekanism/; Voltkit's own
# Enrichment recipes for other metals (kubejs/data/voltkit/recipe/ore_processing/*_enriching.json)
# are rewritten in place. Lite removes Injection and Dissolution by recipe type in KubeJS, so the
# overrides for them do nothing there.
#
# Usage (from the instance folder):  python3 -I tools/gen_raw_ore_processing.py
# Rerun after Mekanism updates.
import glob, json, os, re, shutil, sys, zipfile

INSTANCE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(INSTANCE, "kubejs", "data", "mekanism", "recipe", "processing")
CUSTOM = os.path.join(INSTANCE, "kubejs", "data", "voltkit", "recipe", "ore_processing")
RAW_BLOCK = 9
# processing step folder -> recipe file of the same step made from an ore block
STEPS = {"dust": "dust/from_ore", "clump": "clump/from_ore", "shard": "shard/from_ore",
         "slurry/dirty": "slurry/dirty/from_ore"}


def scale_output(recipe, ore_recipe, factor):
    out = dict(recipe["output"])
    ore_out = ore_recipe["output"]
    if "amount" in ore_out:
        out["amount"] = ore_out["amount"] * factor
    else:
        out["count"] = ore_out.get("count", 1) * factor
    recipe["output"] = out


def set_input_count(recipe, count):
    key = "item_input" if "item_input" in recipe else "input"
    recipe[key] = dict(recipe[key], count=count)


def dump(path, recipe):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(recipe, f, indent=2)
        f.write("\n")


def mekanism():
    jars = glob.glob(os.path.join(INSTANCE, "mods", "Mekanism-1*.jar"))
    if len(jars) != 1:
        sys.exit(f"expected one Mekanism jar, found {jars}")
    z = zipfile.ZipFile(jars[0])
    names = set(z.namelist())
    prefix = "data/mekanism/recipe/processing/"
    shutil.rmtree(OUT, ignore_errors=True)
    written = 0
    for name in sorted(names):
        m = re.fullmatch(re.escape(prefix) + r"([a-z_]+)/(.+)/from_raw_(ore|block)\.json", name)
        if not m or m.group(2) not in STEPS:
            continue
        metal, step, kind = m.groups()
        ore_name = f"{prefix}{metal}/{STEPS[step]}.json"
        if ore_name not in names:
            print(f"skip {name}: no {ore_name}")
            continue
        recipe = json.loads(z.read(name))
        ore_recipe = json.loads(z.read(ore_name))
        set_input_count(recipe, 1)
        scale_output(recipe, ore_recipe, 1 if kind == "ore" else RAW_BLOCK)
        dump(os.path.join(OUT, metal, step, f"from_raw_{kind}.json"), recipe)
        written += 1
    print(f"Mekanism: {written} raw-ore recipes -> {os.path.relpath(OUT, INSTANCE)}")


def custom():
    for path in sorted(glob.glob(os.path.join(CUSTOM, "*_from_raw_*_enriching.json"))):
        m = re.fullmatch(r"(.+)_from_raw_(ore|block)_enriching\.json", os.path.basename(path))
        ore_path = os.path.join(CUSTOM, f"{m.group(1)}_from_ore_enriching.json")
        if not os.path.exists(ore_path):
            print(f"skip {path}: no {ore_path}")
            continue
        recipe = json.load(open(path))
        ore_recipe = json.load(open(ore_path))
        set_input_count(recipe, 1)
        scale_output(recipe, ore_recipe, 1 if m.group(2) == "ore" else RAW_BLOCK)
        dump(path, recipe)
        print(f"Voltkit: {os.path.relpath(path, INSTANCE)}")


mekanism()
custom()
