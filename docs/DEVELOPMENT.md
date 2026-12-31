# Voltkit: development

One repository for all editions of the Voltkit modpack (NeoForge 1.21.1).

| Folder | Content | Where it is edited |
|---|---|---|
| `core/` | Voltkit Core: the mod's source and `build.sh` | only here |
| `tools/` | shared generators and fixes (branding, recipe dedup, Logistics, IC2 loot, IC2 and Chipped EMC, Chipped microblocks, keybinds) | only here |
| `release/` | `package.py` (full release zip), `launcher_pack.py` (pack for launchers), `technic_pack.py` (pack for the Technic Launcher) and `modrinth/<edition>/`: texts and images for a project page (`summary.txt`, and for Standard also `description.md`, `icon.png`, `banner.png`) | only here |
| `editions/<edition>/` | edition files: `config/`, `kubejs/`, `defaultconfigs/`, the edition's own `tools/`, `options.txt`, shaderpack settings and `mods.txt` (list of jars) | in the ATLauncher instance, saved here |

Editions and their ATLauncher instances (`/mnt/games/Games/ATLauncher/instances/`):

| Edition | Instance |
|---|---|
| `lite` | `VolkitLite` |
| `standard` | `Voltkit` |
| `expanded` | `VoltkitExpanded` |

## Commands

```bash
./voltkit.sh build                       # builds core/build/voltkit-core-<version>.jar
./voltkit.sh deploy [edition...]         # builds the jar and copies it and the shared tools into the instances
./voltkit.sh snapshot [edition...]       # saves the edition files from the instance into editions/<edition>/
./voltkit.sh restore <edition>           # copies editions/<edition>/ back into the instance (after a git checkout)
./voltkit.sh package [edition...]        # release zip from the instance -> dist/Voltkit-<Edition>-<date>.zip
./voltkit.sh export <version> [edition...] # pack to import into launchers -> dist/Voltkit-<Edition>-<version>.zip
./voltkit.sh technic <version> [edition...] # pack for the Technic Launcher -> dist/Voltkit-<Edition>-<version>-technic.zip
```

Without an edition, a command covers all three.

`package` does not change the instance. It copies the files into a temporary folder and applies the release settings only to the copy: volume, GUI scale, shaders off, Distant Horizons and RoadWeaver threads chosen from the player's CPU, Almost Unified dumps off. The zip holds `mods/`, `config/`, `kubejs/`, `defaultconfigs/` and `options.txt`, which is the content of an instance folder: unpack it into a new NeoForge 21.1.x instance for Minecraft 1.21.1. Shaderpacks and resource packs are not packed. Git ignores `dist/`.

`export` builds the public pack in the CurseForge format (Prism Launcher, ATLauncher). It uses the same release settings as `package`, but only references the mods by their CurseForge IDs. The launcher downloads them itself, so mods whose licence forbids redistribution are not redistributed.

- The zip itself contains only the jars listed in `BUNDLED` in `release/launcher_pack.py`, each with the reason.
- `CURSEFORGE_IDS` holds the IDs of mods that were installed from Modrinth. After updating such a mod, add its new ID.
- A mod that is in neither place and has no CurseForge file stops the export.
- The export also adds images for the launchers (`gen_branding.py --page`) and the description from `release/modrinth/<edition>/summary.txt`. Prism Launcher shows the icon and puts the description into the instance notes. ATLauncher shows only the image, because it supports descriptions only for packs with a CurseForge project.
- Each release of an edition has its own tag, `<edition>-<version>`.

`technic` builds the zip for the Technic Launcher, with the same release settings as `package`. Technic downloads one zip and unpacks it into the pack's folder, so every mod jar is inside.

- `bin/modpack.jar` is the unchanged NeoForge installer that ATLauncher downloaded into its `loaders/` folder. The Technic Launcher installs NeoForge from it.
- **Check the licences before publishing the zip.** Uploading it redistributes every mod. Some licences allow use in modpacks but not bundling the jar: the Supplementaries Team License of Supplementaries, Moonlight and Polytone says so explicitly. Mods marked All Rights Reserved need their author's permission, on the project page or in writing.
- The Technic Platform takes a direct link to the zip. The pack's name, images and version are set on its page there, not in the zip.

## Workflow

- **Voltkit Core or a shared tool:** edit it in `core/` or `tools/`, raise the version in `core/src/main/resources/META-INF/neoforge.mods.toml`, run `./voltkit.sh deploy`, test in game, commit.
- **A change of an edition:** edit it in the instance (or in game), test it, run `./voltkit.sh snapshot <edition>`, commit.
- **Going back to an older version of an edition:** `git checkout <commit> -- editions/<edition>` and `./voltkit.sh restore <edition>`. `restore` does not delete files that are missing in the repository.

## Notes

- Voltkit Core is one jar for all editions. It handles their differences at runtime, by the installed mods (`VoltkitMixinPlugin`) and by the BuildCraft settings (`powerMode=DISPLAY_FE` only in Lite), not in separate sources.
- `build.sh` compiles against ATLauncher's libraries and the mods of the Standard instance (`VOLTKIT_BUILD_INSTANCE` changes that). It downloads nothing.
- Mod jars are not tracked, only their list in `editions/<edition>/mods.txt`. `snapshot` leaves out caches and personal files (JEI world data, the RoadWeaver cache, spark, the KubeJS web server and others).
- Git ignores `CLAUDE.md` (working notes and decisions). `snapshot` and `restore` still handle these files, but only locally.
- The remote is `github.com/martin-brablik/voltkit` and only the `main` branch is pushed there.
