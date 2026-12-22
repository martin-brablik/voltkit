# Voltkit: switches the instance between the developer's own settings and the release settings.
#
#   python3 -I tools/release_settings.py apply     # before exporting in ATLauncher
#   python3 -I tools/release_settings.py restore   # after the export, puts the dev setup back
#   python3 -I tools/release_settings.py status    # shows which state the instance is in
#
# "apply" first copies every touched file to local/dev-settings/ (local/ is never packed) and refuses
# to run twice, so the dev backup can't be overwritten with release values. Then it writes:
#   options.txt                 volume 100 %, music on, GUI scale auto, vanilla clouds/FPS, no advanced
#                               tooltips (keybinds from tools/fix_keybinds.py stay untouched)
#   config/iris.properties      shaders off, no shaderpack selected (nothing is forced on players)
#   config/DistantHorizons.toml numberOfThreads removed -> DH picks it from the player's CPU
#   config/roadweaver/roadweaver.json
#                               CPU-sized thread counts removed -> RoadWeaver picks them per CPU,
#                               OpenCL options back to the mod defaults
#   config/almostunified/debug.json  tag dump off
# At the end it lists what must stay unchecked in the ATLauncher export and is present right now.
import json, os, re, shutil, sys

INSTANCE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP = os.path.join(INSTANCE, "local", "dev-settings")
FILES = ["options.txt", "config/iris.properties", "config/DistantHorizons.toml",
         "config/roadweaver/roadweaver.json", "config/almostunified/debug.json"]

OPTIONS = {"soundCategory_master": "1.0", "soundCategory_music": "1.0", "guiScale": "0",
           "renderClouds": '"true"', "maxFps": "120", "advancedItemTooltips": "false"}
# RoadWeaver 2.3.2 PerformanceConfig: thread counts are computed from availableProcessors() when absent
ROADWEAVER_CPU_KEYS = ["sharedWorkerThreads", "initialGenerationThreads", "maxConcurrentGenerations"]
ROADWEAVER_DEFAULTS = {"openclCoarseSamplingEnabled": True, "openclAccurateSamplingEnabled": True,
                       "openclDevicePreference": "AUTO", "openclMinSamples": 1024, "openclValidateSamples": False}

# Never packed (see CLAUDE.md, "Před exportem / vydáním"); glob-like prefixes relative to the instance
NOT_PACKED = ["saves", "logs", "crash-reports", "local", ".cache", "downloads", "command_history.txt",
              "usercache.json", "usernamecache.json", "patchouli_data.json", "xaero", "XaeroWaypoints_BACKUP*",
              "fancymenu_data", "dynamic-*-cache", "config/jei/world", "config/roadweaver/structure_cache_overworld.json",
              "config/roadarchitect.json", "config/buildcraft-update-checker.json", "config/sodium-fingerprint.json",
              "kubejs/config/web_server.json", "tools", "voltkit-core", "CLAUDE.md", "project_document.md",
              "Modpack.zip", "resourcify-temp", "shaderpacks", "resourcepacks"]


def path(rel):
    return os.path.join(INSTANCE, rel)


def edit_text(rel, fn):
    with open(path(rel), encoding="utf-8") as f:
        text = f.read()
    new = fn(text)
    with open(path(rel), "w", encoding="utf-8") as f:
        f.write(new)


def options(text):
    lines = text.split("\n")
    seen = set()
    for i, line in enumerate(lines):
        key = line.split(":", 1)[0]
        if key in OPTIONS:
            lines[i] = f"{key}:{OPTIONS[key]}"
            seen.add(key)
    missing = set(OPTIONS) - seen
    if missing:
        raise SystemExit(f"options.txt: keys not found {sorted(missing)}")
    return "\n".join(lines)


def iris(text):
    text = re.sub(r"(?m)^enableShaders=.*$", "enableShaders=false", text)
    return re.sub(r"(?m)^shaderPack=.*\n?", "", text)


def distant_horizons(text):
    new, n = re.subn(r"(?m)^[ \t]*numberOfThreads[ \t]*=.*\n", "", text)
    if n != 1:
        raise SystemExit(f"DistantHorizons.toml: expected one numberOfThreads line, found {n}")
    return new


def apply():
    if os.path.isdir(BACKUP):
        raise SystemExit(f"{BACKUP} exists: release settings are already applied (run 'restore' first)")
    for rel in FILES:
        os.makedirs(os.path.dirname(os.path.join(BACKUP, rel)), exist_ok=True)
        shutil.copy2(path(rel), os.path.join(BACKUP, rel))
    edit_text("options.txt", options)
    edit_text("config/iris.properties", iris)
    edit_text("config/DistantHorizons.toml", distant_horizons)
    rw = json.load(open(path("config/roadweaver/roadweaver.json"), encoding="utf-8"))
    for k in ROADWEAVER_CPU_KEYS:
        rw["performance"].pop(k)
    rw["performance"].update(ROADWEAVER_DEFAULTS)
    with open(path("config/roadweaver/roadweaver.json"), "w", encoding="utf-8") as f:
        json.dump(rw, f, indent=2)
    au = json.load(open(path("config/almostunified/debug.json"), encoding="utf-8"))
    au["dump_tags"] = False
    with open(path("config/almostunified/debug.json"), "w", encoding="utf-8") as f:
        json.dump(au, f, indent=2)
    print("release settings applied, dev settings saved to local/dev-settings/")
    present = [p for p in NOT_PACKED if any(True for _ in _glob(p))]
    print("leave these unchecked in the ATLauncher export (present now):")
    for p in present:
        print("  ", p)


def _glob(pattern):
    import glob
    return glob.glob(path(pattern))


def restore():
    if not os.path.isdir(BACKUP):
        raise SystemExit("no local/dev-settings/: nothing to restore")
    for rel in FILES:
        shutil.copy2(os.path.join(BACKUP, rel), path(rel))
    shutil.rmtree(BACKUP)
    print("dev settings restored")


def status():
    print("release settings applied" if os.path.isdir(BACKUP) else "dev settings active")


if __name__ == "__main__":
    {"apply": apply, "restore": restore, "status": status}[sys.argv[1] if len(sys.argv) > 1 else "status"]()
