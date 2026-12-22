# Voltkit: finds crafting-grid recipes that collide once Almost Unified has unified the materials, and
# writes kubejs/server_scripts/voltkit_dedup.js that keeps only the material owner's copy.
#
# Almost Unified turns every storage recipe (ingot <-> block / nugget, raw <-> raw block, gear, ...)
# into the owner's item, but it only drops duplicates of the same recipe type. IC2 uses its own
# ic2:shaped / ic2:shapeless types, so e.g. "1 lead ingot -> 9 nuggets" existed four times in the grid.
#
# DUP   = same inputs, same (unified) output   -> handled here: only the owner's recipe stays
#         (owner = mod of the unified output item; if it has no copy, the first one found stays).
#         Copies of the same type as the kept one stay in the list for Almost Unified, which removes
#         same-type duplicates on its own (and picks the survivor itself).
# CLASH = same inputs, different outputs       -> printed for a human decision (voltkit_recipes.js).
#
# Needs the Almost Unified tag dump (config/almostunified/debug.json "dump_tags": true, then start the
# game once): it is the only full list of unified tags. Tags of materials added to placeholders.json
# after that run are rebuilt from the mods' and KubeJS' tag files.
#
# Usage (from the instance folder):  python3 -I tools/gen_recipe_dedup.py [--report]
import collections, glob, json, os, re, sys, zipfile

INST = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(INST, "kubejs", "server_scripts", "voltkit_dedup.js")



def unified_items():
    mat = json.load(open(f"{INST}/config/almostunified/unification/materials.json"))
    over, prio = mat["priority_overrides"], mat["mod_priorities"]
    tags = {}
    for line in open(f"{INST}/logs/almostunified/debug/tags.txt"):
        if "=>" in line:
            t, items = line.split("=>")
            tags[t.strip()] = [i.strip() for i in items.split(",")]
    # materials added to placeholders.json after the last dump: rebuild their tags from the mods'
    # and KubeJS' tag files (plain item entries only)
    materials = json.load(open(f"{INST}/config/almostunified/placeholders.json"))["material"]
    wanted = {pat.replace("{material}", m) for pat in mat["tags"] for m in materials} - set(tags)
    found = collections.defaultdict(set)
    sources = [zipfile.ZipFile(j) for j in glob.glob(f"{INST}/mods/*.jar")]
    for t in wanted:
        ns, path = t.split(":", 1)
        rel = f"data/{ns}/tags/item/{path}.json"
        for z in sources:
            if rel in z.namelist():
                for v in json.loads(z.read(rel)).get("values", []):
                    v = v.get("id") if isinstance(v, dict) else v
                    if isinstance(v, str) and not v.startswith("#"):
                        found[t].add(v)
        kjs = f"{INST}/kubejs/{rel}"
        if os.path.exists(kjs):
            for v in json.load(open(kjs)).get("values", []):
                v = v.get("id") if isinstance(v, dict) else v
                if isinstance(v, str) and not v.startswith("#"):
                    found[t].add(v)
    ignored = set(mat.get("ignored_items", []))
    for t, items in found.items():
        items = sorted(items - ignored)
        if len(items) > 1:
            tags[t] = items
    owner, tag_of = {}, {}
    for t, items in tags.items():
        o = over.get(t)
        cand = [i for i in items if i.split(":")[0] == o] if o else []
        for m in ([] if cand else prio):
            cand = [i for i in items if i.split(":")[0] == m]
            if cand:
                break
        for i in items:
            owner[i], tag_of[i] = (cand or items)[0], t
    return mat, owner, tag_of


def installed_mods():
    mods = {"minecraft", "neoforge", "c"}
    for j in glob.glob(f"{INST}/mods/*.jar"):
        try:
            toml = zipfile.ZipFile(j).read("META-INF/neoforge.mods.toml").decode(errors="ignore")
        except KeyError:
            continue
        for block in re.split(r"^\s*\[\[", toml, flags=re.M):
            if block.startswith("mods]]"):
                mods |= set(re.findall(r'modId\s*=\s*"([^"]+)"', block))
    return mods


def main(report):
    mat, owner, tag_of = unified_items()
    tag_owner = {t: owner[i].split(":")[0] for i, t in tag_of.items()}
    mods = installed_mods()

    def cond_ok(c):
        ty = c.get("type", "")
        if ty == "neoforge:mod_loaded":
            return c.get("modid") in mods
        if ty == "neoforge:not":
            return not cond_ok(c["value"])
        if ty == "neoforge:and":
            return all(cond_ok(x) for x in c["values"])
        if ty == "neoforge:or":
            return any(cond_ok(x) for x in c["values"])
        return ty != "neoforge:false"

    def ing(x):
        if isinstance(x, list):
            return "|".join(sorted(ing(i) for i in x))
        if not isinstance(x, dict):
            return str(x)
        if "item" in x:
            return "#" + tag_of[x["item"]] if x["item"] in tag_of else x["item"]
        if "tag" in x:
            return "#" + x["tag"]
        return json.dumps(x, sort_keys=True)

    recipes = {}

    def load(name, data):
        m = re.match(r"data/([^/]+)/recipes?/(.+)\.json$", name)
        if m:
            try:
                r = json.loads(data)
            except ValueError:
                return
            if isinstance(r, dict):
                recipes[f"{m.group(1)}:{m.group(2)}"] = r

    for j in sorted(glob.glob(f"{INST}/mods/*.jar")):
        z = zipfile.ZipFile(j)
        for n in z.namelist():
            if n.startswith("data/") and "/recipe" in n and n.endswith(".json"):
                load(n, z.read(n))
    for p in glob.glob(f"{INST}/kubejs/data/**/*.json", recursive=True):
        load(os.path.relpath(p, f"{INST}/kubejs"), open(p, "rb").read())

    # recipes other Voltkit scripts already remove (not this generated file)
    removed_ids, removed_out, removed_in = set(), set(), set()
    for p in glob.glob(f"{INST}/kubejs/server_scripts/*.js"):
        if os.path.abspath(p) == OUT:
            continue
        s = open(p).read()
        removed_ids |= set(re.findall(r"id:\s*'([^']+)'", s))
        # lists handed to event.remove({ output: id }) / event.remove({ input: id })
        for name, body in re.findall(r"let (\w+) = \[(.*?)\]", s, re.S):
            ids = set(re.findall(r"'([^']+)'", body))
            if re.search(name + r"\.forEach\(\s*id\s*=>\s*event\.remove\(\{\s*output:", s):
                removed_out |= ids
            if re.search(name + r"\.forEach\(\s*id\s*=>\s*event\.remove\(\{\s*input:", s):
                removed_in |= ids

    groups = collections.defaultdict(list)
    for rid, r in recipes.items():
        ty = r.get("type", "")
        if not re.search(r"(shaped|shapeless)$", ty) or ty in mat.get("ignored_recipe_types", []):
            continue
        if rid in removed_ids or not all(cond_ok(c) for c in r.get("neoforge:conditions", [])):
            continue
        o = r.get("result") or r.get("output")
        if not isinstance(o, dict):
            continue
        item = o.get("id") or o.get("item")
        if item in removed_out or any(f'"{i}"' in json.dumps(r) for i in removed_in):
            continue
        out = (owner.get(item, item), o.get("count", 1))
        if ty.endswith("shapeless"):
            sig = "SL:" + ",".join(sorted(ing(i) for i in r.get("ingredients", [])))
        else:
            pat = r.get("pattern", [])
            if not pat or not "".join(pat).strip():
                continue
            w = max(len(x) for x in pat)
            pat = [x.ljust(w) for x in pat]
            # vanilla trims empty edge rows/columns; ic2:shaped keeps positions (UU-matter recipes)
            if not ty.startswith("ic2:"):
                cols = [k for k in range(w) if any(row[k] != " " for row in pat)]
                rows = [i for i, row in enumerate(pat) if row.strip()]
                pat = [row[cols[0]:cols[-1] + 1] for row in pat[rows[0]:rows[-1] + 1]]
            key = {k: ing(v) for k, v in r.get("key", {}).items()}
            sig = "SH:" + "/".join(";".join("_" if ch == " " else key.get(ch, "?") for ch in row) for row in pat)
        used = {t for t in re.findall(r'"tag":\s*"([^"]+)"', json.dumps(r)) if t in tag_owner}
        used |= {tag_of[i] for i in re.findall(r'"item":\s*"([^"]+)"', json.dumps(r)) if i in tag_of and i != item}
        groups[sig].append((rid, out, used, ty))

    remove, clashes = [], []
    for sig, rs in groups.items():
        if len(rs) < 2:
            continue
        outs = {o for _, o, _, _ in rs}
        if len(outs) > 1:
            clashes.append(rs)
            continue
        item = rs[0][1][0]
        inputs = set().union(*(u for _, _, u, _ in rs))
        if item not in owner.values() and not inputs:  # only recipes of unified materials
            continue
        # keep the output owner's recipe; for vanilla outputs (copper ingot from nuggets, charcoal from
        # a block) the recipe of the unified input material's owner
        prefer = [item.split(":")[0]] + sorted({tag_owner[t] for t in inputs})
        keep, keep_ty = next(((rid, ty) for ns in prefer for rid, _, _, ty in rs if rid.split(":")[0] == ns),
                             (rs[0][0], rs[0][3]))
        # recipes of the kept recipe's type are left to Almost Unified: it drops same-type duplicates
        # itself and may keep another mod's copy (charcoal block: Forestry, not Mekanism), so removing
        # them here could leave no recipe at all
        remove += [rid for rid, _, _, ty in rs if ty != keep_ty]

    remove.sort()
    js = ("// GENERATED by tools/gen_recipe_dedup.py - edit the generator, not this file.\n"
          "// Voltkit: Almost Unified gives these recipes the owner's output, but it can't drop them as\n"
          "// duplicates when the types differ (ic2:shaped vs minecraft:crafting_shaped), so the same\n"
          "// ingot/block/nugget/raw recipe showed up several times. Only the material owner's copy stays.\n\n"
          "let VOLTKIT_DUPLICATE_RECIPES = [\n" + ",\n".join(f"  '{i}'" for i in remove) + "\n]\n\n"
          "ServerEvents.recipes(event => {\n"
          "  VOLTKIT_DUPLICATE_RECIPES.forEach(id => event.remove({ id: id }))\n"
          "})\n")
    open(OUT, "w").write(js)
    print(f"{len(remove)} duplicate recipes removed -> {os.path.relpath(OUT, INST)}")
    print(f"{len(clashes)} clashes (same inputs, different outputs) left for a decision:")
    for rs in clashes:
        print("  " + "  |  ".join(f"{rid} -> {o[1]}x {o[0]}" for rid, o, _, _ in rs))
    if report:
        for sig, rs in groups.items():
            if len(rs) > 1 and len({o for _, o, _, _ in rs}) == 1:
                print("DUP", sig[:120], [rid for rid, _, _, _ in rs])


if __name__ == "__main__":
    main("--report" in sys.argv)
