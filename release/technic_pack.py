# Voltkit: builds the modpack zip of one edition for the Technic Launcher.
#
#   python3 -I release/technic_pack.py <edition> <instance dir> <output zip>
#   (normally through ./voltkit.sh technic <version> <edition>)
#
# Technic downloads one zip and unpacks it into the pack's folder, so unlike launcher_pack.py every mod jar
# is inside. Before publishing the zip, check that each mod's licence allows it (docs/DEVELOPMENT.md).
# The mod loader is the unchanged NeoForge installer as bin/modpack.jar: the launcher reads
# install_profile.json from it, installs NeoForge and downloads the right Java itself.
# Configs, scripts and release settings are the same as in package.py.
import json, os, shutil, sys, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import package


def find_installer(instance, minecraft, neoforge):
    """The NeoForge installer that ATLauncher downloaded for the instance (<ATLauncher>/loaders)."""
    launcher_dir = os.path.dirname(os.path.dirname(os.path.abspath(instance)))
    jar = os.path.join(launcher_dir, "loaders", f"neoforge-{neoforge}-installer.jar")
    if not os.path.exists(jar):
        raise SystemExit(f"{jar} is missing; download it from https://maven.neoforged.net/releases/"
                         f"net/neoforged/neoforge/{neoforge}/neoforge-{neoforge}-installer.jar")
    with zipfile.ZipFile(jar) as z:
        profile = json.loads(z.read("install_profile.json"))
    if (profile["minecraft"], profile["version"]) != (minecraft, f"neoforge-{neoforge}"):
        raise SystemExit(f"{jar} installs {profile['version']} for Minecraft {profile['minecraft']}, "
                         f"the instance uses neoforge-{neoforge} for {minecraft}")
    return jar


def main(edition, instance, out):
    with open(os.path.join(instance, "instance.json"), encoding="utf-8") as f:
        data = json.load(f)
    neoforge = data["launcher"]["loaderVersion"]["version"]
    installer = find_installer(instance, data["id"], neoforge)
    stage = tempfile.mkdtemp(prefix="voltkit-technic-")
    try:
        package.stage_instance(edition, instance, stage)
        os.makedirs(os.path.join(stage, "bin"))
        shutil.copy2(installer, os.path.join(stage, "bin", "modpack.jar"))
        n = package.write_zip(stage, out)
        jars = len([f for f in os.listdir(os.path.join(stage, "mods")) if f.endswith(".jar")])
        print(f"{out}: Minecraft {data['id']}, NeoForge {neoforge}, {jars} mods, {n} files, "
              f"{os.path.getsize(out) / 1e6:.0f} MB")
    finally:
        shutil.rmtree(stage)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: technic_pack.py <edition> <instance dir> <out.zip>")
    main(*sys.argv[1:])
