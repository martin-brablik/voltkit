# Voltkit Expanded – Project Brief & Mod Selection

**Brief version:** 2 December 2026  
**Minecraft:** 1.21.1  
**Mod loader:** NeoForge 21.1.268  
**Java:** 21  
**Base edition:** Voltkit Standard  
**Goal:** Design and finish Voltkit Expanded as a technology-focused edition of Voltkit with richer content.

> This is the original planning brief. Some plans changed during development; the mods that are really in the pack are listed in `mods.txt`.

---

# 1. Project goal

Voltkit is a modern spiritual successor to Tekkit Classic and Tekkit Legends.

It is not an attempt to create an entirely new technology modpack or to merge all mods into one universal system. The main goal is to keep the identity, mechanics and character of each mod and to connect them sensibly.

Voltkit Expanded extends Standard mainly with:

- more advanced industrial technology;
- more manufacturing and chemical processes;
- wider automation options;
- different kinds of transport;
- a larger world, exploration and new dimensions;
- more building and decoration options;
- a richer farming and cooking system.

Technology remains the main focus of the edition. Other content complements it and does not replace it.

## Core philosophy

1. Keep the original mechanics and recipes of each mod.
2. Connect mods where it makes technical and gameplay sense.
3. Do not remove similar mods only because their functions partly overlap.
4. Do not introduce artificial progression that forces players to use a certain mod in a certain order.
5. Do not unify systems that are meant to have their own identity.
6. Unify materials and resources that are truly equivalent.
7. Prefer native integrations and configuration over custom changes.
8. Do not make sweeping recipe and balance changes without a specific reason.
9. Keep the option to play in different ways and to combine technologies by personal preference.

---

# 2. Mods added on top of Standard

The following list contains the planned additions. Mods that are already in Standard are not listed here.

## 2.1 Technology and industry

| Mod | Role |
|---|---|
| Immersive Engineering | Physical industrial production, multiblocks, conveyors, power and resource processing |
| PneumaticCraft: Repressurized | Pneumatic technology, pressure machines, chemical processes and automation |
| Industrial Foregoing | Automated industrial processes, farms, production and mining |
| Mekanism Additions | More Mekanism content |
| Mekanism: Elements | More Mekanism materials, technology and production options |

Mekanism and Mekanism Generators are already in Standard. Mekanism Tools are also part of Standard.

Extreme Reactors are in Standard too, so they are not a new addition in Expanded.

## 2.2 Transport

| Mod | Role | Status |
|---|---|---|
| Automobility | Land vehicles and their production | Preferred choice |
| Small Ships | Ships and water transport | Candidate, to be verified |
| Immersive Aircraft | Vanilla-style planes and airships | Planned, needs testing |
| Ad Astra | Basic space travel and exploration | Selected, but only as side content |

### Automobility

We prefer Automobility over Nav's Motors.

We want to keep the original Auto Mechanic Table and Automobile Assembler. Recipes may be adjusted to use components and materials from the other technology mods.

Basic vehicles should be available fairly early. More advanced engines and upgrades may need more complex components.

The Vanilla Vehicles addon should not be considered a stable base yet.

### Immersive Aircraft

The goal is simple, vanilla-styled air transport such as biplanes and airships. We do not want a realistic flight simulator.

### Ad Astra

In Expanded, Ad Astra is meant to be only a smaller extra.

Full space content, extensive planetary progression, advanced rockets and other space technology are reserved for a possible separate edition in the future, Voltkit Space.

Ad Astra: Planets is therefore not included in Expanded for now.

Ad Astra: Giselle Addon is a candidate to be verified, mainly for its compatibility with Mekanism and PneumaticCraft, oxygen equipment and automation of the NASA Workbench.

### Excluded or postponed transport mods

- Nav's Motors – not selected.
- Little Logistics – not included now; its functions overlap with Railcraft, BuildCraft and Logistics: Automation.
- Little Logistics may be reconsidered later as an experiment.

Railcraft Reborn is already in Standard.

## 2.3 World, biomes and dimensions

| Mod | Role |
|---|---|
| Terralith | Extended Overworld generation |
| Tectonic | Terrain changes and large-scale geography |
| Incendium | Extended Nether |
| BetterEnd: New Dawn | Extended End |
| Tropicraft | A tropical dimension and its content |

We want to use Terralith and Tectonic together if their compatibility is confirmed.

In Expanded, Incendium replaces Amplified Nether, which is used in Standard.

BetterEnd: New Dawn extends the End beyond vanilla generation.

Tropicraft adds a separate tropical dimension.

## 2.4 Structures and exploration

| Mod | Role |
|---|---|
| YUNG's Better Dungeons | Extended dungeons |
| YUNG's Better Mineshafts | Extended mineshafts |
| YUNG's Better Strongholds | Extended strongholds |
| YUNG's Extras | More structures and generation changes |
| Towns and Towers | Villages and other structures |
| WilderNature | More nature content |

Repurposed Structures and Naturalist are already in Standard.

### Exploration helpers

- Nature's Compass
- Explorer's Compass

These tools are planned for Expanded and Expert.

## 2.5 Food and farming

| Mod | Role |
|---|---|
| Let's Do: Farm & Charm | More farming and cooking |
| Let's Do: Bakery | Baking and other food content |
| End's Delight | Food content connected with the End |

Farmer's Delight is already in Standard.

Vanilla food must stay fully usable. New food mods must not automatically make the original food worthless.

## 2.6 Building and decoration

| Mod | Role |
|---|---|
| IndustrialDeco | Industrial decoration |
| Engineer's Decor & Controls Reforged | Industrial decoration and controls |

Expanded should widen the options for industrial building, not change the overall look of the game.

---

# 3. Mods that are already in Standard

The following mods must not be mistaken for new additions in Expanded.

## Technology and automation

- Mekanism
- Mekanism Generators
- Mekanism Tools
- Industrial Craft 2: Refactored (Rebranded)
- BuildCraft CE
- Additional Pipes CE
- Logistics: Automation
- Applied Energistics 2
- ProjectRed – all selected modules
- Extreme Reactors
- Railcraft Reborn
- Forestry CE
- Iron Tanks CE
- EnderStorage
- Sophisticated Storage

## Other content

- Amplified Nether
- Repurposed Structures
- Naturalist
- Lootr
- Farmer's Delight
- Supplementaries
- Another Furniture
- Building Gadgets 2
- Macaw's Paths and Pavings
- Macaw's Bridges
- Macaw's Fences and Walls
- Macaw's Roofs
- Macaw's Lights and Lamps
- Chipped
- FramedBlocks
- ProjectE

Standard also contains proven basic QoL, graphics, sound and performance mods.

Proven ones include, for example, Jade, JEI, Xaero's Minimap, Xaero's World Map, Sodium, Iris, Sodium Extra, Distant Horizons, ModernFix, FerriteCore, ImmediatelyFast and Entity Culling.

Snow Under Trees and RoadWeaver are also proven and selected for Standard.

---

# 4. Technology and automation – the architecture of Expanded

## 4.1 Roles of the systems

Each system should have its own purpose:

| System | Specialisation |
|---|---|
| BuildCraft | Physical pipe transport and simple automation |
| Logistics: Automation | Smart local supply and smaller automated processes |
| Applied Energistics 2 | Digital storage, complex planning and automated crafting |
| Mekanism | Advanced production machines and chemical processes |
| Immersive Engineering | Physical industrial production and multiblocks |
| IC2 | Classic industrial processing |
| PneumaticCraft | Pneumatic and pressure processes |
| Forestry | Its own production and farming processes |
| Railcraft | Rail transport between facilities |

Logistics: Automation should work as a specialised logistics system next to AE2, not as a required step before AE2 or a full replacement for it.

AE2 remains the main digital storage and crafting system.

BuildCraft remains the physical pipe infrastructure.

Mekanism and IE should keep their own approach to production.

## 4.2 Sharing machines between logistics systems

**Confirmed decision: several logistics systems can work with one machine at the same time.**

For example:

- BuildCraft brings in raw materials.
- Logistics refills supplies.
- AE2 requests production and collects the results.
- The machine itself keeps its own slot and side configuration.

This must work naturally through real inventories and their interfaces.

We do not want special ways around inventories, or changes that would allow items to be inserted into forbidden slots.

To be tested:

- inserting and extracting at the same time;
- duplicate requests;
- races between logistics systems;
- full output slots;
- by-products;
- production resuming after the output is freed;
- correct detection of available supplies.

## 4.3 Connecting production chains

The target model:

AE2 plans production and issues requests. Logistics can handle local supply, BuildCraft physical transport, and the production machines run their own processes.

Results return to storage or continue to further production stages.

This is the target architecture, not an assumption that all these integrations already work. The actual support of Pattern Providers, Logistics and individual machines has to be verified.

---

# 5. Materials, chemistry and recipes

## 5.1 Core philosophy

- One official source of generation for each shared material.
- Equivalent materials can be unified.
- Unification must not automatically mean merging different production processes.
- Unique materials and components are kept.
- Original recipes change only for a specific reason.

The Standard prototype already uses Almost Unified and KubeJS to unify materials and world generation.

## 5.2 Steel, alloys and chemical materials

We want to unify truly equivalent materials, for example:

- steel;
- bronze;
- brass;
- sulfur;
- saltpeter;
- other shared chemical materials.

Similar names alone are not a sufficient reason for unification.

## 5.3 Rubber and plastics

Confirmed approach:

- Unify IC2 Rubber and Industrial Foregoing Dry Rubber if their properties are truly equivalent.
- Industrial Foregoing Latex stays a separate material.
- PneumaticCraft Plastic stays separate.
- Industrial Foregoing Plastic stays separate.
- Immersive Engineering Duroplast stays separate.

## 5.4 Ore processing

Keep three different approaches:

- IC2 – classic and relatively simple processing.
- Immersive Engineering – physical industrial processing.
- Mekanism – advanced multi-stage processing.

Mekanism should remain the most advanced and the most efficient.

**Do not lower its original yields and do not change its basic recipes only for the sake of balance.**

The difficulty of advanced processing should come from infrastructure, energy, water, chemicals, the number of machines and logistics.

## 5.5 Electronics

Do not merge the individual electronics systems:

- IC2 Electronic Circuits;
- Mekanism Control Circuits – Basic to Ultimate;
- PneumaticCraft PCB;
- IE components.

Shared basic materials can be unified and selected components can be used in recipes of other mods, but there must not be one universal circuit that replaces all the original systems.

---

# 6. Energy architecture

This part was refined several times during planning. The following final concept applies:

| Mod | Energy system | Rules |
|---|---|---|
| Mekanism | FE / Joules internally | Shared FE |
| Immersive Engineering | FE | Shared FE |
| Extreme Reactors | FE | Shared FE |
| IC2 Refactored | EU | Separate network |
| BuildCraft CE | MJ + FE | Keep the native FE/MJ connection |
| PneumaticCraft | Compressed air | Its own network and native converters |

### BuildCraft

In Standard it already works with both MJ and FE through its own components:

- FE Pipes;
- Kinesis Pipes;
- FE Engine;
- MJ Dynamo.

Keep this behaviour in Expanded too.

This is not a reason to unify MJ and FE into one system. These are native options of BuildCraft.

### PneumaticCraft

PneumaticCraft keeps its own pressure network.

We want to keep its native energy converters if they are available in the version we use. Do not add other universal converters beyond the original mechanics.

### IC2

EU stays separate. We do not want to unify IC2 EU directly with FE or to add an IC2 EU → FE converter automatically.

### General rule

Do not add universal converters only to connect all systems.

Keep the native options of each mod, but verify their efficiency and possible energy loops.

---

# 7. Fluids and chemistry

Confirmed philosophy:

- The widest possible compatibility of standard fluid interfaces.
- Each mod keeps its own pipes, tanks and production processes.
- Shared oil, if the fluid systems make it technically possible.
- Separate refineries and product chains for BuildCraft, PneumaticCraft and Immersive Engineering.
- Do not merge fuels automatically.
- Unify chemical products only when they are truly equivalent.

It is necessary to distinguish:

1. Transport compatibility.
2. Recipe compatibility.
3. The real identity of a fluid.

Adding fluids to the same tag does not by itself mean that they are interchangeable in all machines.

---

# 8. Redstone and control

Redstone should work as a connected ecosystem.

| Mod | Specialisation |
|---|---|
| ProjectRed | Advanced logic, wiring, logic gates and bundled signals |
| BuildCraft | Pipe Gates and local control |
| Immersive Engineering | Industrial redstone inputs and outputs |
| Mekanism | Native control of machines and factories |
| AE2 | Level Emitters and control by the state of the digital network |

ProjectRed is the main tool for advanced logic.

The other mods keep their own native controls.

AE2 can provide signals based on material supplies and the state of production.

Wireless redstone should complement wiring, not replace it.

### Wireless redstone – the earlier selection

| Edition | Mod |
|---|---|
| Lite | Ranged Wireless Redstone |
| Standard | Reiko's Wireless Redstone |
| Expanded | Reiko's Wireless Redstone |
| Expert | Ranged Wireless Redstone |

ProjectRed stays in all editions.

---

# 9. Transport – overall philosophy

Expanded should contain different kinds of transport:

- railways;
- land vehicles;
- ships;
- planes and airships;
- basic space travel.

Each system should have a different use and keep its own mechanics.

Ad Astra is only smaller side content. A full space edition may come later.

---

# 10. Content we do not want in Expanded now

- Magic / magic systems – explicitly excluded.
- Create – not included.
- Little Logistics – not included in the current plan.
- Aether – possibly a future themed edition.
- Ad Astra: Planets – postponed to Voltkit Space.
- Other competing space systems – not added.
- Other separate ore and fuel processing mods – not added now.
- Nav's Motors – not selected.

A possible future edition, Arcane, may cover magic, but it does not belong in Expanded.

---

# 11. How Claude should work on the project

This part is important. We do not want another theoretical modpack design, but practical work with the existing instance.

## 11.1 Find out the real state first

Before making changes:

1. Look through the real content of the instance and the list of JAR files.
2. Find out the exact mod versions.
3. Check the configuration, KubeJS scripts and data packs.
4. Separate finished things from those that are only planned.
5. Identify conflicts, duplicates and missing dependencies.
6. Verify that the mods used really support Minecraft 1.21.1 and NeoForge.

Do not assume that a feature known from older versions exists in the current one.

Do not assume that documentation for Forge automatically applies to NeoForge.

## 11.2 Priority of information sources

When verifying something, use this order:

1. The real files and behaviour of the mod version in use.
2. Documentation and source code of the exact version.
3. Official project pages and changelogs.
4. Issue trackers and developer discussions.
5. Community information as an additional source.

If something is not verified, mark it clearly.

Do not make up names of configuration options, recipes, tags or APIs.

## 11.3 How to make changes

- Prefer native configuration.
- Then use existing compatibility integrations.
- Use KubeJS for recipes, tags, unification and reasonable integration changes.
- Create a custom compatibility mod only when an important function is missing and no other solution is suitable.
- Keep the original mechanics of the mods.
- Do not make sweeping rebalances.
- Document every significant change.
- Before making changes, keep a way back to the original state.

## 11.4 Testing

It is important to test the real game, not only whether the instance starts.

Test especially:

- new world generation;
- generation of ores and structures;
- recipes and material unification;
- inventory automation;
- fluid transport;
- energy networks;
- redstone;
- large production lines;
- logistics systems;
- transport;
- long-term operation and performance.

When testing automation, pay attention to full inventories, by-products, duplicate requests, simultaneous operations and lost items.

---

# 12. What is not settled yet

The following points need practical verification:

- The exact compatibility of Small Ships and Immersive Aircraft with the target version.
- Automobility and its fuel systems.
- Ad Astra and possibly the Giselle Addon.
- Compatibility of Terralith + Tectonic.
- Generation of Incendium and BetterEnd: New Dawn.
- Integration of Mekanism, IC2, IE and PneumaticCraft.
- Cooperation of AE2 and Logistics: Automation in external crafting.
- Using several logistics systems on one machine at the same time.
- Fluid compatibility of the individual pipes and machines.
- BuildCraft and PneumaticCraft converters and their energy efficiency.
- Possible conflicts between world generation mods.

This is not a reason to drop these mods automatically. It is a list of things that need to be verified in practice.

---

# 13. The resulting character of Voltkit Expanded

Voltkit Expanded should be:

- a technology-focused sandbox;
- richer than Standard, but still accessible;
- built on diverse technological systems;
- open to alternative ways of automation;
- focused on industry, transport and exploration;
- without magic and without a mandatory quest line;
- faithful to the original mechanics of each mod;
- well connected, but not artificially unified.

Players should be able to build a simple pipe factory, complex digital automation, physical industrial production, or a combination of them.

**Main principle: the mods should work together, but must not lose their own identity.**

Voltkit Expanded is not a contest for the largest number of mods. It is an effort to create a coherent technological world in which every system has its place and players are free to decide how to use it.
