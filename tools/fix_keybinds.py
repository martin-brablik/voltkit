# Voltkit: resolves keybinding clashes in options.txt (run with the game CLOSED, the game
# rewrites options.txt itself). Idempotent: running it again changes nothing.
#
# Usage (from the instance folder):  python3 -I tools/fix_keybinds.py
#
# Only clashes where an always-active key fires together with another action are fixed.
# Deliberately kept duplicates (they don't get in each other's way):
#  - JEI and FTB Quests editor keys: they only work inside their screens.
#  - Inventory Tweaks sort keys (\, `, middle mouse): GUI-only, so \ never fires together with
#    Mekanism's in-game Module Tweaker.
#  - Left Ctrl / Left Shift: hold-modifiers shared with sprint/sneak (IC2 boost, Mekanism, AE2, Jade).
#  - Vanilla creative toolbar save/load (C/X): only with number keys in creative.
#  - IC2 "side inventory" (C): registered, but nothing in IC2 1.4.1 reads it.
#  - Item- or armour-specific keys that only act while holding/wearing that mod's gear:
#    ProjectE (C, G, R, V, X), IC2 (J, C, X), Mekanism armour/item modes (B, G, N, V),
#    Supplementaries quiver (V), Reiko's walkie-talkie/drone (V, B, G), Railcraft locomotive (B, J, N).
import os, sys

INSTANCE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPTIONS = os.path.join(INSTANCE, "options.txt")
UNBOUND = "key.keyboard.unknown"

CHANGES = {
    # Iris "reload shaders" (R) fired together with ProjectE "fire projectile"; reload stays in the shader menu (O)
    "iris.keybind.reload": UNBOUND,
    # KubeJS Kubedex is a pack-dev tool and sat on Iris "toggle shaders" (K)
    "key.kubejs.kubedex": UNBOUND,
    # RoadWeaver's own map (H) clashed with the Mekanism HUD toggle; Xaero's World Map covers it
    "key.roadweaver.open_map": UNBOUND,
    # RoadWeaver debug view (F9) clashed with FramedBlocks' cull update
    "key.roadweaver.debug_raw_paths": UNBOUND,
    # Xaero World Map stays on M (owner's preference); the two item/vehicle keys that shared M move
    # to J. They only act with an IC2 tool in hand / while riding a locomotive, so they don't collide.
    "gui.xaero_open_map": "key.keyboard.m",
    "ic2.keyboard.mode_switch_key": "key.keyboard.j",
    "key.railcraft.loco.mode": "key.keyboard.j",
    # J was Mekanism's rarely used MekaSuit legs-mode key; it's left unbound (rebind it if needed)
    "key.mekanism.legs_mode": UNBOUND,
    # Xaero "new waypoint" (B) opened on every Railcraft whistle and MekaSuit boots toggle -> I
    "gui.xaero_new_waypoint": "key.keyboard.i",
    # Zoomify's default C is ProjectE's classic "extra function" key (Tekkit muscle memory): zooming with
    # a Void Ring in hand would blink you to where you look, with the Philosopher's Stone it opens the
    # crafting grid, with DM/RM swords it does an area attack. Zoom moves to Z ("Z for zoom") ...
    "zoomify.key.zoom": "key.keyboard.z",
    # ... and Xaero's hold-to-enlarge minimap leaves Z (the world map on M covers it; rebind if wanted)
    "gui.xaero_enlarge_map": UNBOUND,
}


def main():
    lines = open(OPTIONS, encoding="utf-8").read().splitlines()
    seen, changed = set(), []
    for i, line in enumerate(lines):
        if not line.startswith("key_"):
            continue
        name, _, value = line[4:].partition(":")
        if name in CHANGES:
            seen.add(name)
            new = f"key_{name}:{CHANGES[name]}"
            if line != new:
                changed.append(f"{name}: {value} -> {CHANGES[name]}")
                lines[i] = new
    missing = set(CHANGES) - seen
    for name in sorted(missing):  # not in options.txt yet (game never ran with that mod)
        lines.append(f"key_{name}:{CHANGES[name]}")
        changed.append(f"{name}: (new) -> {CHANGES[name]}")
    if changed:
        with open(OPTIONS, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    print("\n".join(changed) if changed else "nothing to change")


if __name__ == "__main__":
    if "--force" not in sys.argv:
        for pid in filter(str.isdigit, os.listdir("/proc")):
            try:
                args = open(f"/proc/{pid}/cmdline", "rb").read().split(b"\0")
            except OSError:
                continue
            if args and args[0].endswith(b"java") and any(INSTANCE.encode() in a for a in args):
                sys.exit("Minecraft seems to be running; close it first (or pass --force).")
    main()
