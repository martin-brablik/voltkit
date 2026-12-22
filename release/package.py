# Voltkit: builds a release zip of one edition straight from its ATLauncher instance.
#
#   python3 -I release/package.py <edition> <instance dir> <output zip>
#   (normally through ./voltkit.sh package <edition>)
#
# The instance is not touched: the packed files are copied into a staging folder first, and only the
# copies get the release settings (personal and CPU-specific values reset):
#   options.txt                 volume 100 %, music on, GUI scale auto, vanilla clouds/FPS, no advanced
#                               tooltips (keybinds from tools/fix_keybinds.py stay)
#   config/iris.properties      shaders off, no shaderpack selected (nothing is forced on players)
#   config/DistantHorizons.toml numberOfThreads removed -> DH picks it from the player's CPU
#   config/roadweaver/roadweaver.json  CPU-sized thread counts removed, OpenCL options back to defaults
#   config/almostunified/debug.json    tag and duplicate dumps off
#
# Packed: mods/ (all jars, Voltkit Core included), config/, kubejs/, defaultconfigs/, options.txt.
# The zip holds the instance folder's content: unpack it into a fresh NeoForge 21.1.x instance
# (Minecraft 1.21.1). Shaderpacks and resourcepacks are never packed (Complementary may only be
# distributed unmodified through Modrinth/CurseForge; nothing is forced on players).
import fnmatch, json, os, re, shutil, sys, tempfile, zipfile

PACKED = ["mods", "config", "kubejs", "defaultconfigs", "options.txt"]
# never packed inside the packed folders (caches, personal and developer files)
SKIP = ["config/jei/world/*", "config/roadweaver/structure_cache_overworld.json", "config/roadarchitect.json",
        "config/buildcraft-update-checker.json", "config/sodium-fingerprint.json", "config/spark/tmp/*",
        "config/spark/tmp-client/*", "config/spark/activity.json", "config/wover/cached.json", "config/resourceful-config-web.json",
        "kubejs/config/web_server.json", "*/__pycache__/*", "*.pyc", "mods/*.disabled"]

OPTIONS = {"soundCategory_master": "1.0", "soundCategory_music": "1.0", "guiScale": "0",
           "renderClouds": '"true"', "maxFps": "120", "advancedItemTooltips": "false"}
# RoadWeaver 2.3.2 PerformanceConfig: thread counts are computed from availableProcessors() when absent
ROADWEAVER_CPU_KEYS = ["sharedWorkerThreads", "initialGenerationThreads", "maxConcurrentGenerations"]
ROADWEAVER_DEFAULTS = {"openclCoarseSamplingEnabled": True, "openclAccurateSamplingEnabled": True,
                       "openclDevicePreference": "AUTO", "openclMinSamples": 1024, "openclValidateSamples": False}


def edit(root, rel, fn):
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print(f"  {rel}: not in this edition, skipped")
        return
    with open(p, encoding="utf-8") as f:
        text = f.read()
    with open(p, "w", encoding="utf-8") as f:
        f.write(fn(text))
    print(f"  {rel}: release settings")


def options(text):
    lines = text.split("\n")
    seen = set()
    for i, line in enumerate(lines):
        key = line.split(":", 1)[0]
        if key in OPTIONS:
            lines[i] = f"{key}:{OPTIONS[key]}"
            seen.add(key)
    if set(OPTIONS) - seen:
        raise SystemExit(f"options.txt: keys not found {sorted(set(OPTIONS) - seen)}")
    return "\n".join(lines)


def iris(text):
    text = re.sub(r"(?m)^enableShaders=.*$", "enableShaders=false", text)
    return re.sub(r"(?m)^shaderPack=.*\n?", "", text)


def distant_horizons(text):
    return re.sub(r"(?m)^[ \t]*numberOfThreads[ \t]*=.*\n", "", text)


def roadweaver(text):
    rw = json.loads(text)
    for k in ROADWEAVER_CPU_KEYS:
        rw["performance"].pop(k, None)
    rw["performance"].update(ROADWEAVER_DEFAULTS)
    return json.dumps(rw, indent=2)


def au_debug(text):
    au = json.loads(text)
    au["dump_tags"] = au["dump_duplicates"] = False
    return json.dumps(au, indent=2)


def skipped(rel):
    return any(fnmatch.fnmatch(rel, pat) for pat in SKIP)


def stage_instance(edition, instance, stage, packed=PACKED):
    """Copies the packed files of the instance into `stage` and applies the release settings to the copies."""
    for top in packed:
        src = os.path.join(instance, top)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(stage, top))
        elif os.path.isdir(src):
            for dirpath, _, files in os.walk(src):
                for f in files:
                    rel = os.path.relpath(os.path.join(dirpath, f), instance).replace(os.sep, "/")
                    if top == "mods" and "/" in rel[len("mods/"):]:
                        continue  # mods/ subfolders (mod caches) are not mods
                    if not skipped(rel):
                        os.makedirs(os.path.dirname(os.path.join(stage, rel)), exist_ok=True)
                        shutil.copy2(os.path.join(instance, rel), os.path.join(stage, rel))
    print(f"{edition}: release settings in the staged copy")
    edit(stage, "options.txt", options)
    edit(stage, "config/iris.properties", iris)
    edit(stage, "config/DistantHorizons.toml", distant_horizons)
    edit(stage, "config/roadweaver/roadweaver.json", roadweaver)
    edit(stage, "config/almostunified/debug.json", au_debug)


def write_zip(folder, out, first=None):
    """Zips the content of `folder`, optionally with the file `first` at the start of the archive;
    `out` appears only when the whole zip is written."""
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    tmp = out + ".part"
    n = 0
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for dirpath, _, files in sorted(os.walk(folder)):
            for f in sorted(files, key=lambda name: (dirpath != folder or name != first, name)):
                full = os.path.join(dirpath, f)
                z.write(full, os.path.relpath(full, folder).replace(os.sep, "/"))
                n += 1
    os.replace(tmp, out)
    return n


def main(edition, instance, out):
    stage = tempfile.mkdtemp(prefix="voltkit-package-")
    try:
        stage_instance(edition, instance, stage)
        n = write_zip(stage, out)
        jars = len([f for f in os.listdir(os.path.join(stage, "mods")) if f.endswith(".jar")])
        print(f"{out}: {n} files, {jars} mods, {os.path.getsize(out) / 1e6:.0f} MB")
    finally:
        shutil.rmtree(stage)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__ if __doc__ else "usage: package.py <edition> <instance> <out.zip>")
    main(*sys.argv[1:])
