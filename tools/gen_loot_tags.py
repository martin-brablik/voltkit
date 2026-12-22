# Voltkit: unifies loot that is drawn from item tags.
#
# Almost Unified's loot unification swaps single items in loot tables for the material owner's item,
# but a "minecraft:tag" loot entry is resolved only when the chest is filled. With "expand": true it
# picks one random item of the tag, so e.g. Railcraft's railcraft:ingot_chest_loot (#c:ingots/tin,
# #c:ingots/lead, ...) put tin ingots of every mod into dungeon and mineshaft chests.
#
# This finds every tag used by a loot table entry, resolves it (mod jars, KubeJS data, Almost Unified's
# tag dump) and, when it contains items that are not their material owner's, writes a KubeJS tag
# override (replace: true) with each item swapped for its owner, duplicates removed. Each material then
# appears once, as the mod intended. Tags in the shared namespaces (c:, minecraft:, neoforge:) are only
# reported (overriding them would change recipes too), and so are tags that include a vanilla tag (its
# content is not in the mod jars, flattening it would drop the vanilla items).
#
# Owners and the tag dump come from gen_recipe_dedup.py (needs logs/almostunified/debug/tags.txt).
# Usage (from the instance folder):  python3 -I tools/gen_loot_tags.py
# Rerun after mod updates. Written files are listed in kubejs/voltkit_loot_tags.json.
import collections, glob, json, os, re, sys, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_recipe_dedup import INST, unified_items  # noqa: E402

MANIFEST = os.path.join(INST, "kubejs", "voltkit_loot_tags.json")
SHARED_NS = {"c", "minecraft", "neoforge"}


def sources():
    """(name, bytes) of every data file from the mod jars, then KubeJS (KubeJS loads last)."""
    for j in sorted(glob.glob(f"{INST}/mods/*.jar")):
        z = zipfile.ZipFile(j)
        for n in z.namelist():
            if n.startswith("data/") and n.endswith(".json"):
                yield "jar", n, lambda z=z, n=n: z.read(n)
    for p in glob.glob(f"{INST}/kubejs/data/**/*.json", recursive=True):
        yield "kubejs", os.path.relpath(p, f"{INST}/kubejs").replace(os.sep, "/"), lambda p=p: open(p, "rb").read()


def main():
    _, owner, tag_of = unified_items()
    previous = set(json.load(open(MANIFEST))) if os.path.exists(MANIFEST) else set()

    tags = collections.defaultdict(list)  # tag -> raw values, in load order
    tag_entries = collections.defaultdict(set)  # tag -> loot tables using it
    for origin, name, read in sources():
        m = re.match(r"data/([^/]+)/tags/items?/(.+)\.json$", name)
        if m:
            if origin == "kubejs" and name in previous:
                continue  # our own earlier output
            try:
                d = json.loads(read())
            except ValueError:
                continue
            t = f"{m.group(1)}:{m.group(2)}"
            if d.get("replace"):
                tags[t] = []
            for v in d.get("values", []):
                v = v.get("id") if isinstance(v, dict) else v
                if isinstance(v, str):
                    tags[t].append(v)
            continue
        m = re.match(r"data/([^/]+)/loot_tables?/(.+)\.json$", name)
        if m:
            text = read().decode("utf-8", "ignore")
            if '"minecraft:tag"' in text:
                try:
                    d = json.loads(text)
                except ValueError:
                    continue

                def walk(node):
                    if isinstance(node, dict):
                        if node.get("type") == "minecraft:tag" and isinstance(node.get("name"), str):
                            tag_entries[node["name"]].add(f"{m.group(1)}:{m.group(2)}")
                        for v in node.values():
                            walk(v)
                    elif isinstance(node, list):
                        for v in node:
                            walk(v)
                walk(d)

    # unified tags: the dump is the final content (incl. KubeJS script tags)
    dumped = collections.defaultdict(list)
    for item, t in tag_of.items():
        dumped[t].append(item)

    incomplete = set()  # tags that reference vanilla tags (their content is not in the mod jars)

    def resolve(t, seen=frozenset()):
        if t in seen:
            return []
        out = []
        for v in tags.get(t, []):
            if v.startswith("#"):
                sub = v[1:]
                if sub in dumped:
                    out += dumped[sub]
                else:
                    if sub.split(":")[0] == "minecraft":
                        incomplete.add(seen | {t})
                    out += resolve(sub, seen | {t})
            else:
                out.append(v)
        return out

    def swap(i):
        # only another mod's copy of a material counts; variants of one mod (stone/deepslate ore) stay
        o = owner.get(i, i)
        return o if o.split(":")[0] != i.split(":")[0] else i

    written, reported = [], []
    for t in sorted(tag_entries):
        incomplete.clear()
        members = list(dict.fromkeys(resolve(t)))
        if not any(swap(i) != i for i in members):
            continue
        if t.split(":")[0] in SHARED_NS or incomplete:
            reported.append(t)
            continue
        values = list(dict.fromkeys(swap(i) for i in members))
        ns, path = t.split(":", 1)
        rel = f"data/{ns}/tags/item/{path}.json"
        out = os.path.join(INST, "kubejs", rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump({"replace": True, "values": values}, f, indent=2)
            f.write("\n")
        written.append(rel)
        print(f"{t}: {len(members)} items -> {len(values)} owner items  (used by {', '.join(sorted(tag_entries[t]))})")

    for rel in previous - set(written):  # no longer needed (mod fixed or removed)
        p = os.path.join(INST, "kubejs", rel)
        if os.path.exists(p):
            os.remove(p)
            print(f"removed stale override {rel}")
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(sorted(written), f, indent=2)
        f.write("\n")
    for t in reported:
        print(f"NOT OVERRIDDEN (shared tag or contains vanilla tags, used by {', '.join(sorted(tag_entries[t]))}): {t}")
    print(f"{len(written)} loot tag overrides -> kubejs/data/*/tags/item/ (list: kubejs/voltkit_loot_tags.json)")


if __name__ == "__main__":
    main()
