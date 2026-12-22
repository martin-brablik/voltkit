# Voltkit: vývoj

Společný repozitář modpacku Voltkit (NeoForge 1.21.1) pro všechny edice.

| Složka | Co v ní je | Kde se upravuje |
|---|---|---|
| `core/` | Voltkit Core: zdroj modu a `build.sh` | jen tady |
| `tools/` | sdílené generátory a opravy (branding, dedup receptů, Logistics, IC2 loot, EMC IC2, klávesy) | jen tady |
| `release/` | `package.py` (release zip), `launcher_pack.py` (balíček pro launchery) a `modrinth/<edice>/`: texty a obrázky stránky na Modrinthu (`summary.txt`, `description.md`, `icon.png`, `banner.png`) | jen tady |
| `editions/<edice>/` | soubory edice: `config/`, `kubejs/`, `defaultconfigs/`, vlastní `tools/`, `CLAUDE.md`, `options.txt`, popis shaderpacku, `mods.txt` (seznam jarů) | v instanci ATLauncheru, sem se ukládají |

Edice a instance ATLauncheru (`/mnt/games/Games/ATLauncher/instances/`):

| Edice | Instance |
|---|---|
| `lite` | `VolkitLite` |
| `standard` | `Voltkit` |
| `expanded` | `VoltkitExpanded` |

## Příkazy

```bash
./voltkit.sh build                    # sestaví core/build/voltkit-core-<verze>.jar
./voltkit.sh deploy [edice...]        # sestaví jar a nasadí ho + sdílené nástroje do instancí
./voltkit.sh snapshot [edice...]      # uloží soubory edice z instance do editions/<edice>/
./voltkit.sh restore <edice>          # vrátí editions/<edice>/ do instance (po git checkout)
./voltkit.sh package [edice...]       # release zip z instance -> dist/Voltkit-<Edice>-<datum>.zip
./voltkit.sh export <verze> [edice...] # balíček pro import do launcherů -> dist/Voltkit-<Edice>-<verze>.zip
```

`package` instanci nemění. Soubory zkopíruje do dočasné složky a release nastavení (hlasitost, GUI scale, shadery vypnuté, vlákna DH a RoadWeaveru podle CPU hráče, dumpy Almost Unified vypnuté) nastaví jen v kopii. Do zipu jdou `mods/`, `config/`, `kubejs/`, `defaultconfigs/` a `options.txt`, tedy obsah složky instance: rozbalit do nové instance NeoForge 21.1.x pro Minecraft 1.21.1. Shaderpacky a resourcepacky se nebalí. `dist/` git nesleduje.

`export` je veřejný balíček ve formátu CurseForge (Prism Launcher, ATLauncher). Má stejná release nastavení jako `package`, ale mody jen odkazuje přes ID na CurseForge a launcher je stáhne sám, takže nešíříme mody, které to licencí zakazují. Přímo v zipu jsou jen jary ze seznamu `BUNDLED` v `release/launcher_pack.py` (Voltkit Core, IC2, RoadWeaver, Zoomify++). Mod, který není ani na CurseForge, ani v seznamu, export zastaví. ID modů nainstalovaných z Modrinthu jsou v `CURSEFORGE_IDS`; po aktualizaci takového modu je tam potřeba doplnit nové. Export přidá i obrázky pro launchery (`gen_branding.py --page`) a popis ze `release/modrinth/<edice>/summary.txt`: Prism Launcher ukáže ikonu a popis v poznámkách instance, ATLauncher jen obrázek (popis umí jen u balíčků s projektem na CurseForge). Vydání každé edice má vlastní tag `<edice>-<verze>`.

Bez uvedené edice se příkaz týká všech tří.

## Postup

- **Voltkit Core / sdílený nástroj:** upravit v `core/` nebo `tools/`, zvýšit verzi v `core/src/main/resources/META-INF/neoforge.mods.toml`, `./voltkit.sh deploy`, ověřit ve hře, commit.
- **Změna edice:** upravit v instanci (nebo ve hře), ověřit, `./voltkit.sh snapshot <edice>`, commit.
- **Návrat ke starší verzi edice:** `git checkout <commit> -- editions/<edice>` a `./voltkit.sh restore <edice>`. `restore` nemaže soubory, které v repozitáři nejsou.

## Poznámky

- Voltkit Core je jeden jar pro všechny edice. Rozdíly mezi edicemi řeší podle přítomných modů (`VoltkitMixinPlugin`) a podle nastavení BuildCraftu (`powerMode=DISPLAY_FE` jen v Lite), ne podle zdrojáku.
- `build.sh` kompiluje proti knihovnám ATLauncheru a modům instance Standard (`VOLTKIT_BUILD_INSTANCE` ji změní). Nic nestahuje.
- Jary modů se nesledují, jen jejich seznam v `editions/<edice>/mods.txt`. Cache a osobní soubory (JEI world, cache RoadWeaveru, spark, web server KubeJS…) `snapshot` vynechává.
- `CLAUDE.md` (pracovní poznámky a rozhodnutí) git nesleduje. `snapshot` a `restore` s nimi pracují dál, ale jen lokálně, takže nemají historii ani zálohu na GitHubu.
- Remote je `github.com/martin-brablik/voltkit`, nahrává se tam jen větev `main`. Historie do 2026-12-22 je jen v lokální větvi `archiv-lokalni`, která se nenahrává (commity v ní mají soukromý e-mail).
