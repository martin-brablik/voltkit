# Voltkit: builds the public download of one edition, a modpack zip in the CurseForge format that
# Prism Launcher, ATLauncher and similar launchers can import.
#
#   python3 release/launcher_pack.py <edition> <instance dir> <version> <output zip>
#   (normally through ./voltkit.sh export <version> <edition>)
#
# The mods are only referenced by their CurseForge project and file ID, so the launcher downloads them from
# CurseForge and nothing is redistributed. Only the jars listed in BUNDLED are inside the zip. The build stops
# on a mod that is neither, so a mod whose licence forbids redistribution can't slip in unnoticed.
# Configs, scripts and release settings are the same as in package.py.
#
# The format has no image or description, so each launcher gets them its own way:
#   Prism Launcher  icon.png in the zip root; the description as instance notes from instance.cfg
#   ATLauncher      overrides/instance.png; a description only for packs with a CurseForge project
import html, json, os, shutil, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import package

# jar name prefix -> why it is inside the zip (all of them may be redistributed)
BUNDLED = {
    "voltkit-core-": "the pack's own mod",
    "ic2-neoforge-": "AGPL-3.0, no longer listed on CurseForge",
    "roadweaver-neoforge-": "MIT, this version is not on CurseForge",
    "zoomify-neoforge-": "LGPL-3.0, CurseForge doesn't let launchers download it (Prism asked for a manual download)",
    "immersive_engineer_decor_controls_tool_reforged-": "MIT, CurseForge doesn't let launchers download it",
    "automobility-": "MIT, the 1.21.1 version is not on CurseForge",
}
# mods installed from Modrinth, so ATLauncher doesn't know their CurseForge file: jar -> (project ID, file ID)
CURSEFORGE_IDS = {
    "sophisticatedcore-1.21.1-1.5.44.2506.jar": (618298, 9893448),
    "sophisticatedstorage-1.21.1-1.6.24.2256.jar": (619320, 9922514),
    "kubejs-neoforge-2101.7.2-build.381.jar": (238086, 9396059),
    "SnowRealMagic-1.21.1-NeoForge-12.2.11.jar": (308663, 10370896),
}


def resolve_mods(instance, launcher):
    """Splits the jars in mods/ into manifest entries, mod list lines and bundled jar names."""
    known = {m["file"]: m for m in launcher["mods"] if not m.get("disabled")}
    files, listed, bundled, unknown = [], [], [], []
    for jar in sorted(f for f in os.listdir(os.path.join(instance, "mods")) if f.endswith(".jar")):
        mod = known.get(jar, {})
        project, file = mod.get("curseForgeProject"), mod.get("curseForgeFile")
        if jar.startswith(tuple(BUNDLED)):
            bundled.append(jar)
            listed.append((mod.get("name") or jar, None))
            continue
        if jar in CURSEFORGE_IDS:
            ids = CURSEFORGE_IDS[jar]
        elif project and file:
            ids = (project["id"], file["id"])
        else:
            unknown.append(jar)
            continue
        files.append({"projectID": ids[0], "fileID": ids[1], "required": True})
        listed.append((mod.get("name") or jar, f"https://www.curseforge.com/projects/{ids[0]}"))
    if unknown:
        raise SystemExit("mods without a CurseForge file; add them to CURSEFORGE_IDS or, if their licence "
                         "allows redistribution, to BUNDLED:\n  " + "\n  ".join(unknown))
    return files, listed, bundled


def add_presentation(edition, instance, stage):
    """Adds the images and the description that launchers show for the imported instance."""
    images = os.path.join(stage, "images")
    subprocess.run([sys.executable, "-I", os.path.join(instance, "tools", "gen_branding.py"), "--page", images],
                   check=True, stdout=subprocess.DEVNULL)
    shutil.move(os.path.join(images, "icon.png"), os.path.join(stage, "icon.png"))
    shutil.move(os.path.join(images, "card.png"), os.path.join(stage, "overrides", "instance.png"))
    shutil.rmtree(images)

    summary = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modrinth", edition, "summary.txt")
    if not os.path.exists(summary):
        print(f"  {summary} is missing: the pack gets no description")
        return
    with open(summary, encoding="utf-8") as f:
        notes = f.read().strip().replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    with open(os.path.join(stage, "instance.cfg"), "w", encoding="utf-8") as f:
        f.write(f'[General]\nConfigVersion=1.3\nInstanceType=OneSix\nnotes="{notes}"\n')


def main(edition, instance, version, out):
    with open(os.path.join(instance, "instance.json"), encoding="utf-8") as f:
        data = json.load(f)
    launcher = data["launcher"]
    files, listed, bundled = resolve_mods(instance, launcher)
    name = "Voltkit" if edition == "standard" else f"Voltkit {edition.capitalize()}"
    manifest = {
        "minecraft": {"version": data["id"],
                      "modLoaders": [{"id": f"neoforge-{launcher['loaderVersion']['version']}", "primary": True}]},
        "manifestType": "minecraftModpack", "manifestVersion": 1,
        "name": name, "version": version, "author": "Voltkit",
        "files": files, "overrides": "overrides",
    }
    stage = tempfile.mkdtemp(prefix="voltkit-export-")
    try:
        overrides = os.path.join(stage, "overrides")
        os.makedirs(os.path.join(overrides, "mods"))
        package.stage_instance(edition, instance, overrides, [p for p in package.PACKED if p != "mods"])
        for jar in bundled:
            shutil.copy2(os.path.join(instance, "mods", jar), os.path.join(overrides, "mods", jar))
        with open(os.path.join(stage, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)
        with open(os.path.join(stage, "modlist.html"), "w", encoding="utf-8") as f:
            items = [f'<li><a href="{url}">{html.escape(mod)}</a></li>' if url else f"<li>{html.escape(mod)}</li>"
                     for mod, url in listed]
            f.write("<ul>\n" + "\n".join(items) + "\n</ul>\n")
        add_presentation(edition, instance, stage)
        # Prism takes the pack for its own format if it finds instance.cfg before manifest.json
        n = package.write_zip(stage, out, first="manifest.json")
        print(f"{out}: {name} {version}, {len(files)} mods from CurseForge, {len(bundled)} bundled "
              f"({', '.join(bundled)}), {n} files, {os.path.getsize(out) / 1e6:.1f} MB")
    finally:
        shutil.rmtree(stage)


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit("usage: launcher_pack.py <edition> <instance dir> <version> <out.zip>")
    main(*sys.argv[1:])
