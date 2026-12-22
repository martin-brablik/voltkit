![Voltkit](release/modrinth/standard/banner.png)

# Voltkit

**A modern classic tech experience for Minecraft 1.21.1 on NeoForge.**

Voltkit brings the feel of classic tech packs such as Tekkit Classic and Tekkit Legends to Minecraft 1.21.1. You start with a pickaxe and a few machines, and end up with quarries, sorting lines, power plants and a railway between them. What you build, and in which order, is up to you.

## Editions

| | Edition | What it is | Download |
|---|---|---|---|
| <img src="editions/lite/config/fancymenu/assets/voltkit_icon_48.png" alt=""> | **Lite** | A lighter pack with one energy system and simpler machines | [1.0.0](../../releases/tag/lite-1.0.0) |
| <img src="editions/standard/config/fancymenu/assets/voltkit_icon_48.png" alt=""> | **Standard** | The main Voltkit experience, recommended for most players | [1.0.0](../../releases/tag/standard-1.0.0) |
| <img src="editions/expanded/config/fancymenu/assets/voltkit_icon_48.png" alt=""> | **Expanded** | Standard with more industry, transport, dimensions, farming and building | [1.0.0](../../releases/tag/expanded-1.0.0) |

## Why play it

- **An open sandbox.** No forced progression, no gated recipes and no quest rewards you have to chase.
- **Each mod keeps its character.** IndustrialCraft runs on EU, Mekanism on FE and BuildCraft on MJ. Pick one path or run several side by side; neither IndustrialCraft nor Mekanism needs the other.
- **One ore for each material.** There is a single kind of tin, lead, silver or uranium in the world, and recipes from different mods accept the same ingots.
- **Modern comfort.** Recipe viewer, minimap and world map, distant terrain, better performance, connected textures and ambient sounds, with a look that stays close to vanilla.

## What is inside Standard

**Machines and power**
- [Mekanism](https://modrinth.com/mod/mekanism) with Generators and Tools
- IndustrialCraft 2 Refactored
- [BuildCraft Community Edition](https://modrinth.com/mod/buildcraft-community-edition), including the Quarry
- [Extreme Reactors](https://modrinth.com/mod/extreme-reactors)

**Logistics, storage and automation**
- BuildCraft pipes with Additional Pipes
- [Logistics: Automation](https://modrinth.com/mod/logistics) for pipes that request, supply and craft items. They connect directly to BuildCraft pipes.
- [Applied Energistics 2](https://modrinth.com/mod/ae2), [Sophisticated Storage](https://modrinth.com/mod/sophisticated-storage), [Ender Storage](https://modrinth.com/mod/ender-storage) and [Iron Tanks](https://modrinth.com/mod/irontanks-community-edition)
- [Project Red](https://modrinth.com/mod/project-red-core) for redstone wiring, logic gates and lighting, and Reiko's Wireless Redstone

**Railways, farming and alchemy**
- [Railcraft Reborn](https://modrinth.com/mod/railcraft-reborn) for locomotives, signals and freight
- Forestry Community Edition for bees, trees and multiblock farms
- [Farmer's Delight](https://modrinth.com/mod/farmers-delight) for cooking. Food never spoils and vanilla food is as good as ever.
- ProjectE with EMC, transmutation, collectors and condensers

**World and building**
- Vanilla-style terrain split into continents, a taller Nether, more structures, wildlife and natural paths between villages
- Loot chests that every player can open for themselves
- Snow that settles on stairs, fences and plants, and rain on your windows
- [Chipped](https://modrinth.com/mod/chipped), [FramedBlocks](https://modrinth.com/mod/framedblocks), [Supplementaries](https://modrinth.com/mod/supplementaries), Another Furniture and Macaw's building mods

## What is different in Lite

- **One energy system.** Everything runs on FE, and BuildCraft converts its own energy automatically. There are no converters to build.
- **Fewer systems to learn.** No IndustrialCraft, Applied Energistics 2, Additional Pipes, Iron Tanks or wireless redstone.
- **Simpler machines.** Mekanism goes without its nuclear branch, the MekaSuit and the Meka-Tool, and ore processing stops at three times the yield. Extreme Reactors has only the reactor and the turbine.
- **A world close to vanilla.** Continents and Lootr stay; extra structures, animals and roads are left out. Food is vanilla too, and Supplementaries is the only building mod.

## What Expanded adds

- **Industry:** Immersive Engineering, PneumaticCraft: Repressurized, Industrial Foregoing and Mekanism Additions
- **Transport:** Automobility, Small Ships, Immersive Aircraft and Ad Astra with its Giselle Addon
- **World:** Terralith and Tectonic in the Overworld, Incendium in the Nether, BetterEnd in the End, and the Tropicraft dimension. They replace Continents and Amplified Nether.
- **Exploration:** YUNG's structure mods, Towns and Towers, WilderNature, Nature's Compass and Explorer's Compass
- **Farming and building:** Farm & Charm, Bakery, End's Delight, IndustrialDeco and Engineer's Decor & Controls

## Good to know before you start

These points describe Standard and Expanded.

- **EU and FE are separate on purpose.** IndustrialCraft machines do not accept FE and Mekanism machines do not accept EU. Two small converter blocks link them when you want to.
- **Nether ores are worth double.** One Nether ore gives as much as two Overworld ores.
- **Trees come down in one go.** Chop with an axe to fell the whole tree, or sneak to take a single block.
- **Raw ore goes just as far.** A piece of raw ore gives the same result in Mekanism machines as the ore block itself.

## Installation

You need a launcher that can import CurseForge modpacks, such as [Prism Launcher](https://prismlauncher.org) or [ATLauncher](https://atlauncher.com).

1. Download the zip of the edition you want from the table above. Do not unpack it.
2. Import it:
   - **Prism Launcher:** Add Instance → Import, then choose the zip.
   - **ATLauncher:** Instances → Import, then choose the zip.
3. The launcher downloads the mods from CurseForge. If a launcher asks you to download some files by hand, follow its links to the CurseForge website.
4. Give the game enough memory and start it: about 8 GB for Standard, 12 GB for Expanded. All editions use NeoForge 21.1.268 and Java 21.

Shaders are supported through Iris, but none is included or turned on.

**Servers:** the server needs the pack's mods too, including Voltkit Core. There is no separate server pack yet.

**Quest book:** you get a book of quests when you first join a world. It shows what each mod offers, gives no rewards and blocks nothing.

## What is in this repository

| Folder | Content |
|---|---|
| [`core/`](core) | Voltkit Core, the pack's own mod: compatibility fixes and the EU and FE converters |
| [`editions/`](editions) | configs, scripts and mod list of each edition |
| [`tools/`](tools) | generators for recipes, tags and images |
| [`release/`](release) | scripts that build the downloads |

Development notes are in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

## Use of AI

This modpack was made with the help of generative AI (Claude by Anthropic, used through Claude Code). AI was used for:

- the code of Voltkit Core, the KubeJS scripts and the tools in this repository
- configuration, recipe and tag changes that make the mods work together
- the texts, including the quest book and this page
- the logo, icons and background image, which are drawn by [a script](tools/gen_branding.py) written by AI

The author chose the mods, made the design decisions and tests the pack in game. The other mods in the pack are the work of their own authors, and this statement does not describe them.

## Credits

Voltkit stands on the work of the authors of every mod in the lists of [Lite](editions/lite/mods.txt), [Standard](editions/standard/mods.txt) and [Expanded](editions/expanded/mods.txt). The launcher downloads almost all of them from CurseForge. The downloads themselves contain only these mods, all unmodified, with their source code on the linked pages:

| Mod | Authors | Licence | Included in |
|---|---|---|---|
| Voltkit Core | made for this pack | [source](core) | all editions |
| [Zoomify++ 1.5.0](https://github.com/PatchedPixel/Zoomify-plus-plus) | PatchedPixel, a fork of Zoomify by isXander | LGPL-3.0 | all editions |
| [IndustrialCraft 2 Refactored (Rebranded) 1.4.1](https://github.com/Lerrche/IC2-Refactored-Rebranded/releases/tag/v1.4.1_(v8.1)) | Lerrche and contributors | AGPL-3.0 | Standard, Expanded |
| [RoadWeaver 2.3.2](https://modrinth.com/mod/roadweaver) | shiroha | MIT | Standard, Expanded |
| [Automobility 0.5.0.h](https://modrinth.com/mod/automobility) | FoundationGames | MIT | Expanded |
| [Engineer's Decor, Controls & Tools Reforged 1.1.66](https://github.com/emmanueltremblay9-stack/Immersive-Engineer-Decor-Controls-Tool-Reforged) | Stefan Wilhelm (wilechaote), Waffle, MCFabikDE, Emmanuel (OblixorPrime) | MIT | Expanded |

Voltkit is an independent project. It is not affiliated with Mojang, Technic, the Tekkit packs, the IC2 Dev Team or any of the mod teams.
