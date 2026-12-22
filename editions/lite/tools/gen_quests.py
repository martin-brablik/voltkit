# Voltkit: generates the FTB Quests questbook (config/ftbquests/quests/).
#
# The quests are a light guide through what the pack offers: no rewards, nothing hidden,
# nothing locked (file-wide progression_mode "flexible", lock icons off, item tasks never
# consume items). Every item id is checked against the installed mods before writing.
#
# Usage (from the instance folder):
#   python3 -I tools/gen_quests.py            -> writes config/ftbquests/quests/
#   python3 -I tools/gen_quests.py --check    -> only validates item ids
#
# NOTE: once quests are edited in-game, FTB Quests rewrites these files itself. Either keep
# editing in-game from then on, or port the in-game changes back here before re-running.
import hashlib, json, os, re, sys, zipfile

INSTANCE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(INSTANCE, "config", "ftbquests", "quests")
LIBS = os.path.abspath(os.path.join(INSTANCE, "..", "..", "libraries"))
VANILLA_JAR = os.path.join(LIBS, "net/minecraft/client/1.21.1/client-1.21.1.jar")

# ----------------------------------------------------------------------------------------
# Content. A quest is (key, x, y, title, subtitle, [description lines], tasks, extra)
#   tasks: list of item ids, or "check" for a single checkmark ("Got it")
#   extra: optional dict: deps=[keys], icon=item, shape=..., size=...
# ----------------------------------------------------------------------------------------
CH = []

def chapter(key, title, icon, subtitle, quests):
    CH.append(dict(key=key, title=title, icon=icon, subtitle=subtitle, quests=quests))

def q(key, x, y, title, subtitle, desc, tasks, **extra):
    return dict(key=key, x=x, y=y, title=title, subtitle=subtitle, desc=desc, tasks=tasks, **extra)

chapter("welcome", "Welcome to Voltkit", "minecraft:lightning_rod",
        ["A modern classic tech experience. Nothing here is required - it's just a map."], [
    q("welcome", 0, 0, "Welcome to Voltkit", "Read me first",
      ["Voltkit is a sandbox tech pack in the spirit of Tekkit. There is no required progression: build whatever you like, in any order.",
       "",
       "These quests are only a map of what the pack offers. They give no rewards and lock nothing. Every quest can be completed at any time; the lines between them are only suggestions.",
       "",
       "Open the quests any time with the Quest Book or the quest button in the top-left corner of your inventory."],
      "check", icon="ftbquests:book", shape="gear", size=1.5),
    q("recipes", 2, -1.5, "Finding Recipes", "JEI and friends",
      ["Hover an item in JEI and press R to see how it's made, or U to see what it's used for.",
       "Jade shows what you're looking at, and Mouse Tweaks makes moving items around much faster."],
      "check", deps=["welcome"], icon="minecraft:crafting_table"),
    q("materials", 2, 0, "Copper and Tin", "One source for every metal",
      ["Every shared material has exactly one ore in the world, so caves aren't cluttered with duplicates:",
       "- Tin, lead and uranium: IndustrialCraft 2",
       "- Osmium and fluorite: Mekanism",
       "- Nickel, silver, zinc and sulfur: Railcraft",
       "- Apatite: Forestry",
       "- Rubies, sapphires and peridots: ProjectRed"],
      ["ic2:tin_ingot"], deps=["welcome"]),
    q("bronze", 4, 0, "Bronze Age", "Copper + tin",
      ["Bronze is made from copper and tin, and many early machines and tools need it. JEI shows every way to make it."],
      ["ic2:bronze_ingot"], deps=["materials"]),
    q("nether", 2, 1.5, "Nether Riches", "One Nether ore = two Overworld ores",
      ["Every Nether ore counts as two Overworld ores, just like in the old Tekkit days.",
       "Mined normally it drops twice the raw material. With Silk Touch, smelt it into two Overworld ores and process those further.",
       "Piglins don't like you taking their ores, though."],
      "check", deps=["welcome"], icon="minecraft:netherrack"),
    q("paths", 4, 1.5, "Pick Your Path", "EU, FE and MJ",
      ["The big tech mods keep their own power: IndustrialCraft 2 runs on EU, Mekanism on FE and BuildCraft on MJ.",
       "There's no universal converter on purpose, so each one is a path of its own. Pick one, or run several side by side."],
      "check", deps=["welcome"], icon="minecraft:redstone"),
    q("explore", 2, 3, "A World Worth Exploring", "Roads, ruins and loot",
      ["Roads link villages to each other, extra structures hide all over the world and every player gets their own loot from each chest.",
       "The Nether is amplified - bring something to climb with."],
      "check", deps=["welcome"], icon="minecraft:filled_map"),
])

chapter("ic2", "IndustrialCraft 2", "ic2:macerator",
        ["The classic EU tech tree: machines, cables, ore processing and nuclear power."], [
    q("treetap", 0, 0, "Rubber Trees", "Tap the trees",
      ["Rubber trees grow in forests, jungles and swamps. Use a Treetap on the resin spots on their logs to collect Sticky Resin."],
      ["ic2:treetap", "ic2:resin"]),
    q("rubber", 1.5, 0, "Rubber", "",
      ["Smelt Sticky Resin into Rubber - or later run it through an Extractor for three Rubber each."],
      ["ic2:rubber"], deps=["treetap"]),
    q("generator", 0, 1.5, "Generator", "Your first EU",
      ["Burns furnace fuel and produces EU, the energy IndustrialCraft 2 machines run on."],
      ["ic2:generator"]),
    q("batbox", 1.5, 1.5, "BatBox", "Storing power",
      ["Stores EU. It outputs from the face with the dot and accepts power on all the others."],
      ["ic2:batbox"], deps=["generator"]),
    q("cables", 3, 0.75, "Cables and Circuits", "",
      ["Insulate copper cable with rubber so it doesn't shock you. Electronic Circuits go into most IC2 machines."],
      ["ic2:insulated_copper_cable", "ic2:circuit"], deps=["rubber", "batbox"]),
    q("macerator", 4.5, 0, "Macerator", "Double your ore",
      ["Grinds raw ore into two Crushed Ores - twice the metal from every ore you mine."],
      ["ic2:macerator"], deps=["cables"]),
    q("furnace", 4.5, 1.5, "Electric Furnace", "",
      ["A furnace that runs on EU instead of fuel."],
      ["ic2:electric_furnace"], deps=["cables"]),
    q("compressor", 6, 1.5, "Compressor and Extractor", "",
      ["The Compressor packs materials into denser forms; the Extractor pulls Rubber out of resin and rubber wood."],
      ["ic2:compressor", "ic2:extractor"], deps=["furnace"]),
    q("oreproc", 6, 0, "Advanced Ore Processing", "Wash and spin",
      ["Wash crushed ore in the Ore Washing Plant, then spin it in the Thermal Centrifuge for extra byproducts like tiny piles of other metals."],
      ["ic2:ore_washing_plant", "ic2:centrifuge"], deps=["macerator"]),
    q("mfe", 7.5, 0.75, "Higher Voltage", "MFE and beyond",
      ["MFE and MFSU store much more energy and output at higher voltage. Machines that get more voltage than they can handle explode, so use transformers between tiers."],
      ["ic2:mfe"], deps=["oreproc", "compressor"]),
    q("renewables", 3, 3, "Free Energy", "Sun, wind and water",
      ["Solar Panels, Wind Mills and Water Mills produce small amounts of EU without any fuel."],
      ["ic2:solar_generator"], deps=["batbox"]),
    q("drill", 4.5, 3, "Mining Drill", "Electric tools",
      ["An electric pickaxe and shovel in one. Charge it in a BatBox or other energy storage."],
      ["ic2:drill"], deps=["renewables"]),
    q("advcircuit", 9, 0.75, "Advanced Circuit", "",
      ["Needed for most advanced IC2 machines and tools."],
      ["ic2:advanced_circuit"], deps=["mfe"]),
    q("reactor", 10.5, 0, "Nuclear Power", "Handle with care",
      ["A Nuclear Reactor produces huge amounts of EU, but it heats up. Plan the layout carefully - an overheating reactor explodes."],
      ["ic2:nuclear_reactor"], deps=["advcircuit"]),
    q("uu", 10.5, 1.5, "UU-Matter", "Matter from energy",
      ["The Matter Fabricator turns a lot of EU into UU-Matter, a universal material that can be shaped into other items."],
      ["ic2:matter_generator"], deps=["advcircuit"]),
])

chapter("mekanism", "Mekanism", "mekanism:metallurgic_infuser",
        ["Modular FE machines, ore processing up to five times the output, and much more."], [
    q("osmium", 0, 0, "Osmium", "Mekanism's metal",
      ["Osmium ore is common underground and goes into almost everything Mekanism makes."],
      ["mekanism:ingot_osmium"]),
    q("infuser", 1.5, 0, "Metallurgic Infuser", "Where it all starts",
      ["Infuses metals with carbon, redstone and other materials. Most Mekanism parts start here."],
      ["mekanism:metallurgic_infuser"], deps=["osmium"]),
    q("circuit", 3, 0, "Basic Control Circuit", "",
      ["The circuit inside most Mekanism machines."],
      ["mekanism:basic_control_circuit"], deps=["infuser"]),
    q("generators", 3, 1.5, "Mekanism Generators", "FE for your machines",
      ["Heat, Solar, Wind and Bio-Generators produce FE for your Mekanism machines."],
      ["mekanismgenerators:heat_generator"], deps=["circuit"]),
    q("cube", 4.5, 1.5, "Storing and Moving Power", "",
      ["Energy Cubes store FE; Universal Cables carry it between machines."],
      ["mekanism:basic_energy_cube", "mekanism:basic_universal_cable"], deps=["generators"]),
    q("enrichment", 4.5, 0, "Ore Doubling", "x2",
      ["The Enrichment Chamber turns one ore into two dusts."],
      ["mekanism:enrichment_chamber"], deps=["circuit"]),
    q("purification", 6, 0, "Ore Tripling", "x3 and beyond",
      ["The Purification Chamber uses oxygen to turn ores into three clumps. Chemical injection (x4) and dissolution with crystallizing (x5) go even further."],
      ["mekanism:purification_chamber"], deps=["enrichment"]),
    q("transporter", 6, 1.5, "Logistical Transporters", "Moving items",
      ["Item pipes with colour coding. Add a Logistical Sorter to pull and filter items."],
      ["mekanism:basic_logistical_transporter"], deps=["cube"]),
    q("miner", 7.5, 0.75, "Digital Miner", "Mining made smart",
      ["Mines a large area underground and only takes what you filter for."],
      ["mekanism:digital_miner"], deps=["purification", "transporter"]),
    q("disassembler", 9, 0.75, "Atomic Disassembler", "",
      ["An energy-powered tool that mines almost anything quickly."],
      ["mekanism:atomic_disassembler"], deps=["miner"]),
])

chapter("buildcraft", "BuildCraft", "buildcraftbuilders:quarry",
        ["Pipes, engines and the classic Quarry."], [
    q("wrench", 0, 0, "Wrench", "",
      ["Rotates engines and machines, and is used throughout BuildCraft."],
      ["buildcraftcore:wrench"]),
    q("pipes", 1.5, 0, "Transport Pipes", "Items on the move",
      ["Wooden pipes pull items out of inventories when powered by an engine; stone and cobblestone pipes carry them along. Stone and cobblestone pipes don't connect to each other."],
      ["buildcrafttransport:wood_item", "buildcrafttransport:stone_item"], deps=["wrench"]),
    q("redstone_engine", 0, 1.5, "Redstone Engine", "Your first MJ",
      ["Runs on a redstone signal and produces a small amount of MJ - enough to pull items out with wooden pipes."],
      ["buildcraftcore:engine_redstone"]),
    q("stirling", 1.5, 1.5, "Stirling Engine", "",
      ["Burns furnace fuel for more MJ."],
      ["buildcraftenergy:engine_stone"], deps=["redstone_engine"]),
    q("quarry", 3, 0.75, "Quarry", "The classic",
      ["Mark out an area with Land Marks (or let it pick a default size), power it with MJ, and it digs everything down to bedrock."],
      ["buildcraftbuilders:quarry"], deps=["pipes", "stirling"]),
    q("landmark", 3, -0.75, "Land Marks", "",
      ["Place Land Marks to outline an area for the Quarry, Filler and Builder."],
      ["buildcraftcore:marker_volume"], deps=["pipes"]),
    q("pump", 4.5, 1.5, "Pump and Tank", "Liquids",
      ["The Pump draws liquids out of the world into tanks and fluid pipes."],
      ["buildcraftfactory:pump", "buildcraftfactory:tank"], deps=["quarry"]),
    q("combustion", 6, 1.5, "Combustion Engine", "Serious MJ",
      ["Runs on oil or fuel and produces a lot of MJ. Keep it cooled with water."],
      ["buildcraftenergy:engine_iron"], deps=["pump"]),
    q("refining", 7.5, 1.5, "Refining Oil", "",
      ["Heat Exchangers and Distillers refine oil into better fuels."],
      ["buildcraftfactory:distiller", "buildcraftfactory:heat_exchange"], deps=["combustion"]),
    q("filler", 4.5, 0, "Filler", "Building helper",
      ["Fills, clears or shapes a marked area for you."],
      ["buildcraftbuilders:filler"], deps=["quarry"]),
    q("addpipes", 6, 0, "Additional Pipes", "Teleport pipes and more",
      ["Additional Pipes adds teleport, priority, distribution and other special pipes."],
      ["additionalpipes:pipe_items_teleport"], deps=["filler"]),
])

chapter("storage", "Storage and Logistics", "ae2:controller",
        ["From better chests to request-based logistics and digital storage."], [
    q("chests", 0, 0, "Better Chests", "",
      ["Sophisticated Storage chests and barrels can be upgraded in place and take upgrades such as stack or pickup upgrades."],
      ["sophisticatedstorage:chest"]),
    q("tanks", 0, 1.5, "Tanks", "",
      ["Iron Tanks store liquids, from iron up to diamond and obsidian."],
      ["irontanks:iron_tank"]),
    q("ender", 1.5, 0.75, "Ender Storage", "Across any distance",
      ["Ender Chests with the same colour code share their contents anywhere in the world."],
      ["enderstorage:ender_chest"], deps=["chests"]),
    q("logistics_pipe", 3, 0, "Logistics Pipes", "Request-based logistics",
      ["Logistics: Automation builds a request-based network on top of pipes: provider pipes offer items, requesters ask for them and crafting pipes craft on demand.",
       "Power the network through a Power Junction fed from any FE source, such as Mekanism cables.",
       "Logistics pipes and BuildCraft item pipes connect both ways: BuildCraft pipes feed into the network, and logistics pipes treat a BuildCraft pipe like a chest, so an ItemSink module can send items into it."],
      ["logistics:pipe/basic_logistics_pipe"], deps=["ender"]),
    q("requester", 4.5, -0.75, "Requesting Items", "",
      ["Ask the network for any item it can provide."],
      ["logistics:pipe/provider_logistics_pipe", "logistics:pipe/requester_logistics_pipe"], deps=["logistics_pipe"]),
    q("crafting_pipe", 4.5, 0.75, "Crafting on Demand", "",
      ["Crafting pipes make items when something requests them."],
      ["logistics:pipe/crafting_logistics_pipe"], deps=["logistics_pipe"]),
    q("certus", 3, 2.25, "Applied Energistics 2", "Certus Quartz",
      ["Certus Quartz grows from budding certus blocks found in meteorites. A Meteorite Compass points to the nearest one."],
      ["ae2:certus_quartz_crystal"], deps=["ender"]),
    q("inscriber", 4.5, 2.25, "Inscriber", "Processors",
      ["Press processors in the Inscriber. The presses are found in the Mysterious Cube at the centre of each meteorite."],
      ["ae2:inscriber", "ae2:logic_processor"], deps=["certus"]),
    q("me_network", 6, 2.25, "ME Network", "Digital storage",
      ["An ME Controller, a Drive with Storage Cells and a Terminal: your items, all in one searchable place."],
      ["ae2:controller", "ae2:drive", "ae2:terminal", "ae2:item_storage_cell_1k"], deps=["inscriber"]),
    q("autocrafting", 7.5, 2.25, "Autocrafting", "",
      ["Pattern Providers and Molecular Assemblers let the network craft for you."],
      ["ae2:pattern_provider", "ae2:molecular_assembler"], deps=["me_network"]),
])

chapter("railcraft", "Railcraft", "railcraft:steam_locomotive",
        ["Railways, steam and heavy industry."], [
    q("crowbar", 0, 0, "Crowbar", "",
      ["Links carts, rotates tracks and is the basic Railcraft tool."],
      ["railcraft:iron_crowbar"]),
    q("rails", 1.5, 0, "Tracks", "Better railways",
      ["Railcraft tracks are made from rails and ties. JEI shows the many kinds of track."],
      ["railcraft:standard_rail", "railcraft:wooden_tie"], deps=["crowbar"]),
    q("coke", 0, 1.5, "Coke Oven", "",
      ["A 3x3x3 of Coke Oven Bricks turns coal into Coal Coke and creosote."],
      ["railcraft:coke_oven_bricks", "railcraft:coal_coke"]),
    q("blast", 1.5, 1.5, "Blast Furnace", "Steel",
      ["A Blast Furnace multiblock turns iron into steel, using coal coke as fuel."],
      ["railcraft:blast_furnace_bricks", "ic2:steel_ingot"], deps=["coke"]),
    q("rolling", 3, 1.5, "Rolling Machine", "",
      ["Makes plates, rails and other parts."],
      ["railcraft:manual_rolling_machine"], deps=["blast"]),
    q("boiler", 4.5, 1.5, "Steam Boilers", "",
      ["A firebox under boiler tanks makes steam for your industry."],
      ["railcraft:solid_fueled_firebox", "railcraft:low_pressure_steam_boiler_tank"], deps=["rolling"]),
    q("locomotive", 3, 0, "Steam Locomotive", "All aboard",
      ["Pulls whole trains of carts. Feed it water and fuel."],
      ["railcraft:steam_locomotive"], deps=["rails", "rolling"]),
    q("loaders", 4.5, 0, "Cargo", "Loading and unloading",
      ["Item and fluid loaders fill and empty carts automatically."],
      ["railcraft:item_loader", "railcraft:item_unloader"], deps=["locomotive"]),
    q("signals", 6, 0, "Signals", "",
      ["Block signals keep trains from running into each other."],
      ["railcraft:block_signal", "railcraft:signal_tuner"], deps=["loaders"]),
    q("bore", 6, 1.5, "Tunnel Bore", "",
      ["Digs tunnels and lays track as it goes."],
      ["railcraft:tunnel_bore"], deps=["boiler", "locomotive"]),
])

chapter("projectred", "ProjectRed and Redstone", "projectred_transmission:red_alloy_wire",
        ["Wires, logic gates, lamps, frames and wireless signals."], [
    q("gems", 0, 0, "Gems", "Like RedPower",
      ["Rubies, sapphires and peridots generate deep underground, between Y 0 and 47 - just like RedPower in Tekkit Classic."],
      ["projectred_core:ruby", "projectred_core:sapphire", "projectred_core:peridot"]),
    q("red_alloy", 0, 1.5, "Red Alloy", "",
      ["Red alloy is the base of ProjectRed's wiring and logic."],
      ["projectred_core:red_ingot"]),
    q("wires", 1.5, 1.5, "Wires", "",
      ["Red alloy wire runs along any face of a block. Insulated wires carry separate signals side by side."],
      ["projectred_transmission:red_alloy_wire"], deps=["red_alloy"]),
    q("bundled", 3, 1.5, "Bundled Cable", "16 signals in one",
      ["One cable carrying sixteen coloured signals."],
      ["projectred_transmission:neutral_bundled_wire"], deps=["wires"]),
    q("gates", 1.5, 3, "Logic Gates", "",
      ["Timers, counters, latches and other gates that fit on a single block."],
      ["projectred_integration:timer_gate"], deps=["wires"]),
    q("lamps", 0, 3, "Illumar Lamps", "",
      ["Coloured lamps that light up with redstone."],
      ["projectred_illumination:white_illumar_lamp"], deps=["red_alloy"]),
    q("frames", 3, 3, "Frames and Motors", "Moving machines",
      ["Frames and Frame Motors move whole structures - the classic RedPower frame contraptions."],
      ["projectred_expansion:frame", "projectred_expansion:frame_motor"], deps=["gates"]),
    q("bench", 1.5, 0, "Project Bench", "",
      ["A crafting table that keeps its grid and has its own storage to craft from."],
      ["projectred_expansion:project_bench"], deps=["gems"]),
    q("backpack", 3, 0, "Backpacks", "",
      ["Extra storage you can carry around."],
      ["projectred_exploration:white_backpack"], deps=["bench"]),
    q("radio", 4.5, 2.25, "Wireless Redstone", "Signals over distance",
      ["Radio transmitters send redstone signals to receivers far away. The higher the tower, the farther it reaches."],
      ["reikos_signal_tower:radio_transmitter", "reikos_signal_tower:radio_receiver"], deps=["bundled", "frames"]),
])

chapter("farming", "Farming and Food", "forestry:apiary",
        ["Bees, trees, crops and cooking. All optional - vanilla food stays perfectly useful."], [
    q("scoop", 0, 0, "Bees", "Catching your first bee",
      ["Find beehives in the wild and catch bees with a Scoop."],
      ["forestry:scoop"]),
    q("apiary", 1.5, 0, "Apiary", "Bee breeding",
      ["Keep bees in an Apiary for combs, honey and new species."],
      ["forestry:apiary"], deps=["scoop"]),
    q("analyzer", 3, 0, "Genetics", "",
      ["The Analyzer shows what a bee, tree or butterfly carries in its genes."],
      ["forestry:analyzer"], deps=["apiary"]),
    q("apatite", 0, 1.5, "Apatite", "Fertilizer",
      ["Apatite makes fertilizer for crops and Forestry farms."],
      ["forestry:apatite"]),
    q("forestry_machines", 1.5, 1.5, "Forestry Machines", "",
      ["The Carpenter, Squeezer and other Forestry machines turn your harvest into useful products."],
      ["forestry:carpenter"], deps=["apatite"]),
    q("multifarm", 3, 1.5, "Multifarms", "Automatic farming",
      ["Build a multiblock farm that plants and harvests on its own."],
      "check", deps=["forestry_machines"], icon="minecraft:wheat"),
    q("crops", 0, 4.5, "IC2 Crops", "Cross-breeding",
      ["Crop Sticks let you cross-breed IndustrialCraft 2 crops with special properties."],
      ["ic2:crop_stick"]),
    q("cooking", 1.5, 4.5, "Farmer's Delight", "Better meals",
      ["Knives, cutting boards and the Cooking Pot open up many new dishes."],
      ["farmersdelight:flint_knife", "farmersdelight:cooking_pot"]),
])

chapter("projecte", "Equivalent Exchange", "projecte:philosophers_stone",
        ["Turn matter into EMC and back again."], [
    q("stone", 0, 0, "Philosopher's Stone", "",
      ["Transmutes blocks in the world and works as a portable crafting tool."],
      ["projecte:philosophers_stone"]),
    q("table", 1.5, 0, "Transmutation", "",
      ["Burn items in the Transmutation Table to learn them and store their EMC, then create any learned item from EMC."],
      ["projecte:transmutation_table"], deps=["stone"]),
    q("collector", 3, -0.75, "Energy Collector", "EMC from light",
      ["Slowly gathers EMC from light."],
      ["projecte:collector_mk1"], deps=["table"]),
    q("condenser", 3, 0.75, "Energy Condenser", "",
      ["Duplicates an item using EMC."],
      ["projecte:condenser_mk1"], deps=["table"]),
    q("klein", 4.5, -0.75, "Klein Star", "",
      ["A battery for EMC."],
      ["projecte:klein_star_ein"], deps=["collector"]),
    q("dark_matter", 4.5, 0.75, "Dark Matter", "",
      ["The start of powerful tools and armour."],
      ["projecte:dark_matter"], deps=["condenser"]),
    q("red_matter", 6, 0.75, "Red Matter", "",
      ["Even more powerful than Dark Matter."],
      ["projecte:red_matter"], deps=["dark_matter"]),
])

chapter("reactors", "Extreme Reactors", "bigreactors:basic_reactorcontroller",
        ["Big multiblock reactors and turbines for FE."], [
    q("casing", 0, 0, "Reactor Casing", "",
      ["A reactor is a box of Reactor Casing with fuel rods inside."],
      ["bigreactors:basic_reactorcasing"]),
    q("fuel", 1.5, 0, "Fuel Rods", "Uranium",
      ["Fuel rods run on uranium ingots - Extreme Reactors calls it yellorium."],
      ["bigreactors:basic_reactorfuelrod"], deps=["casing"]),
    q("controller", 3, 0, "Reactor Controller", "",
      ["Every reactor needs one controller on its side."],
      ["bigreactors:basic_reactorcontroller"], deps=["fuel"]),
    q("powertap", 4.5, 0, "Power Tap", "",
      ["Takes FE out of a passively cooled reactor."],
      ["bigreactors:basic_reactorpowertapfe_passive"], deps=["controller"]),
    q("turbine", 4.5, 1.5, "Turbines", "Steam into power",
      ["An actively cooled reactor makes steam; a turbine turns it into much more FE."],
      ["bigreactors:basic_turbinecontroller"], deps=["controller"]),
])

chapter("building", "Building", "framedblocks:framed_hammer",
        ["Tools for builders - vanilla-like, modern or industrial."], [
    q("chipped", 0, 0, "Chipped", "Block variants",
      ["Chipped workbenches turn vanilla blocks into many decorative variants."],
      ["chipped:mason_table"]),
    q("framed", 1.5, 0, "Framed Blocks", "",
      ["Framed blocks take on the look of any block you put in them."],
      ["framedblocks:framed_cube", "framedblocks:framed_hammer"]),
    q("macaw", 3, 0, "Bridges, Roofs and Paths", "",
      ["Macaw's mods add bridges, fences, lights, paths and roofs. Look for them in JEI."],
      "check", icon="minecraft:oak_stairs"),
    q("supplementaries", 0, 1.5, "Supplementaries", "Little details",
      ["Jars, item shelves, sign posts, ropes and many other small blocks."],
      ["supplementaries:jar"]),
    q("furniture", 1.5, 1.5, "Furniture", "",
      ["Chairs, tables, shelves and more from Another Furniture."],
      ["another_furniture:oak_chair"]),
])

# ----------------------------------------------------------------------------------------
# Extensions: what else each mod offers. Still only a map - later/endgame steps are optional=True,
# so they are visible but don't count towards finishing a chapter.
O = dict(optional=True)
EXTRA = {
"ic2": [
    q("recycler", 7.5, 2.25, "Recycler and Scrap", "",
      ["The Recycler turns junk into Scrap. Open Scrap Boxes for random loot, or feed Scrap to a Matter Fabricator as an amplifier."],
      ["ic2:recycler", "ic2:scrap"], deps=["compressor"]),
    q("transformers", 9, -1.5, "Transformers and MFSU", "Stepping voltage",
      ["Transformers step voltage up and down between tiers. The MFSU stores the most EU of all."],
      ["ic2:lv_transformer", "ic2:mfsu"], deps=["mfe"]),
    q("miner", 10.5, -1.5, "Automatic Mining", "",
      ["The Miner pushes Mining Pipes down and digs out ores. An OD Scanner shows what is below before you start."],
      ["ic2:miner", "ic2:scanner"], deps=["advcircuit"]),
    q("upgrades", 10.5, 3, "Machine Upgrades", "",
      ["Overclocker Upgrades make machines faster at the cost of more energy."],
      ["ic2:overclocker_upgrade"], deps=["advcircuit"]),
    q("induction", 9, 3, "Induction Furnace", "",
      ["Heats up slowly, then smelts two stacks at once very quickly."],
      ["ic2:induction_furnace"], deps=["mfe"]),
    q("kinetic", 3, 4.5, "Kinetic Power", "",
      ["Kinetic Generators turn rotation from wind, water or steam into EU - bigger and better than the simple mills."],
      ["ic2:kinetic_generator"], deps=["renewables"]),
    q("nano", 7.5, 4.5, "NanoSuit", "Powered armour",
      ["Armour that absorbs damage using EU. Charge it like any other electric item."],
      ["ic2:nano_helmet"], deps=["advcircuit"]),
    q("quantum", 9, 4.5, "QuantumSuit", "",
      ["The best IC2 armour, with abilities like super jumping and running."],
      ["ic2:quantum_chestplate"], deps=["nano"], **O),
    q("laser", 6, 3, "Mining Laser", "",
      ["A ranged tool that digs tunnels with a beam of energy."],
      ["ic2:mining_laser"], deps=["drill"], **O),
    q("reactor_design", 12, 0, "Reactor Design", "",
      ["Reactor Chambers make a reactor bigger; heat vents and exchangers keep it from melting down."],
      ["ic2:reactor_chamber", "ic2:reactor_heat_vent"], deps=["reactor"], **O),
    q("replication", 12, 1.5, "Replication", "",
      ["Scan an item, then the Replicator makes copies of it out of UU-Matter."],
      ["ic2:uu_scanner", "ic2:replicator"], deps=["uu"], **O),
    q("teleporter", 12, 3, "Teleporter", "",
      ["Link two Teleporters with a Frequency Transmitter to travel between them - it uses a lot of EU."],
      ["ic2:teleporter", "ic2:frequency_transmitter"], deps=["upgrades"], **O),
    q("adv_solar", 4.5, 4.5, "Advanced Solar Panels", "",
      ["Advanced, Hybrid and Ultimate Solar Panels make far more EU than the basic one."],
      ["advanced_solar_panels:advanced_solar_panel"], deps=["kinetic"], **O),
    q("gravisuite", 10.5, 4.5, "GraviSuite", "",
      ["The GraviChestPlate lets you fly, powered by EU."],
      ["gravisuite:gravi_chestplate"], deps=["quantum"], **O),
],
"mekanism": [
    q("tools", 0, 1.5, "Mekanism Tools", "",
      ["Paxels combine pickaxe, axe and shovel, in many materials."],
      ["mekanismtools:osmium_paxel"], deps=["osmium"], **O),
    q("upgrades", 3, -1.5, "Upgrades", "",
      ["Speed and Energy Upgrades go into almost every Mekanism machine."],
      ["mekanism:upgrade_speed", "mekanism:upgrade_energy"], deps=["circuit"]),
    q("factories", 4.5, -1.5, "Factories", "",
      ["Factories process several items side by side, and can be upgraded tier by tier."],
      ["mekanism:basic_smelting_factory"], deps=["enrichment"]),
    q("separator", 3, 3, "Electrolytic Separator", "Hydrogen and oxygen",
      ["Splits water into hydrogen and oxygen - needed for ore processing, jetpacks and more."],
      ["mekanism:electrolytic_separator"], deps=["generators"]),
    q("jetpack", 4.5, 3, "Jetpack", "",
      ["Flies on hydrogen. Fill it in a Chemical Tank or a machine's output."],
      ["mekanism:jetpack"], deps=["separator"]),
    q("injection", 7.5, -0.75, "Ore x4 and x5", "",
      ["The Chemical Injection Chamber gets four results from an ore, the dissolution, washing and crystallizing line five."],
      ["mekanism:chemical_injection_chamber", "mekanism:chemical_dissolution_chamber"], deps=["purification"], **O),
    q("tanks", 7.5, 2.25, "Tanks and Bins", "",
      ["Fluid and Chemical Tanks hold liquids and gases; a Bin holds a lot of a single item."],
      ["mekanism:basic_fluid_tank", "mekanism:basic_chemical_tank", "mekanism:basic_bin"], deps=["transporter"]),
    q("induction_matrix", 6, 3, "Induction Matrix", "Huge energy storage",
      ["A multiblock battery built from Induction Casing, Cells and Providers."],
      ["mekanism:induction_casing", "mekanism:basic_induction_cell"], deps=["cube"], **O),
    q("qio", 9, 2.25, "QIO", "Digital storage",
      ["Mekanism's own digital storage: QIO Drives in a Drive Array, accessed from a Dashboard."],
      ["mekanism:qio_drive_array", "mekanism:qio_dashboard"], deps=["tanks"], **O),
    q("teleporter", 10.5, 2.25, "Teleportation", "",
      ["A Teleporter in a frame of Teleporter Frames links to others on the same frequency; the Portable Teleporter goes with you."],
      ["mekanism:teleporter", "mekanism:portable_teleporter"], deps=["qio"], **O),
    q("mekasuit", 10.5, 0.75, "MekaSuit and Meka-Tool", "Modular endgame gear",
      ["Armour and a tool that you upgrade with modules at the Modification Station."],
      ["mekanism:mekasuit_helmet", "mekanism:meka_tool"], deps=["disassembler"], **O),
    q("fission", 6, 4.5, "Fission Reactor", "Handle with care",
      ["A large multiblock reactor. It needs plenty of cooling - an overheating reactor melts down."],
      ["mekanismgenerators:fission_reactor_casing"], deps=["separator"], **O),
    q("turbine", 7.5, 4.5, "Industrial Turbine", "",
      ["Turns steam into a lot of power."],
      ["mekanismgenerators:turbine_casing"], deps=["fission"], **O),
    q("fusion", 9, 4.5, "Fusion Reactor", "",
      ["Fuses deuterium and tritium for enormous amounts of energy."],
      ["mekanismgenerators:fusion_reactor_controller"], deps=["turbine"], **O),
    q("sps", 7.5, 6, "Antimatter", "",
      ["The Supercritical Phase Shifter turns polonium into antimatter for the most advanced Mekanism items."],
      ["mekanism:sps_casing"], deps=["fission"], **O),
],
"buildcraft": [
    q("special_pipes", 1.5, -1.5, "Special Pipes", "",
      ["Iron pipes send items one way (wrench to change it), diamond pipes sort them, void pipes destroy them. JEI shows the rest."],
      ["buildcrafttransport:iron_item", "buildcrafttransport:diamond_item"], deps=["pipes"]),
    q("mining_well", 0, 3, "Mining Well", "",
      ["Digs straight down when powered - a simple start before the Quarry."],
      ["buildcraftfactory:mining_well"], deps=["redstone_engine"]),
    q("autoworkbench", 0, -1.5, "Auto Workbench", "",
      ["Crafts automatically from the items piped into it."],
      ["buildcraftfactory:autoworkbench_item"], deps=["pipes"]),
    q("lasers", 7.5, 0, "Lasers and Assembly", "",
      ["Lasers power the Assembly Table, which makes chipsets and gates."],
      ["buildcraftsilicon:laser", "buildcraftsilicon:assembly_table"], deps=["combustion"]),
    q("gates", 9, 0, "Gates", "Logic for pipes",
      ["Gates attach to pipes and react to conditions - an inventory filling up, power running low - to control your machines."],
      ["buildcraftsilicon:plug/gate"], deps=["lasers"], **O),
    q("blueprints", 6, -1.5, "Blueprints", "",
      ["The Architect Table saves a structure as a blueprint; the Builder builds it again."],
      ["buildcraftbuilders:architect", "buildcraftbuilders:builder"], deps=["filler"], **O),
    q("robots", 10.5, 0, "Robots", "",
      ["Robots work from Docking Stations: they farm, mine, carry items and more."],
      ["buildcraftrobotics:robot", "buildcraftrobotics:robot_station"], deps=["gates"], **O),
],
"storage": [
    q("storage_upgrades", 0, -1.5, "Storage Upgrades", "",
      ["Stack Upgrades let a chest or barrel hold many times more per slot."],
      ["sophisticatedstorage:stack_upgrade_tier_1"], deps=["chests"]),
    q("storage_controller", 1.5, -1.5, "Storage Controller", "",
      ["Links nearby Sophisticated Storage chests and barrels into one searchable inventory."],
      ["sophisticatedstorage:controller"], deps=["storage_upgrades"], **O),
    q("power_junction", 3, -1.5, "Powering the Network", "",
      ["A Power Junction feeds FE from any source into the logistics network."],
      ["logistics:pipe/power_junction"], deps=["logistics_pipe"]),
    q("chassis", 6, 0, "Chassis and Modules", "",
      ["Chassis pipes hold modules: ItemSink modules pull items in, provider and supplier modules send them out."],
      ["logistics:pipe/chassis_logistics_pipe_mk1", "logistics:pipe/item_sink_module"], deps=["crafting_pipe"]),
    q("buses", 7.5, 3.75, "Import, Export and Storage Buses", "",
      ["Buses connect the ME network to the machines and chests around it."],
      ["ae2:import_bus", "ae2:export_bus", "ae2:storage_bus"], deps=["me_network"]),
    q("crafting_cpu", 9, 2.25, "Crafting CPU", "",
      ["Autocrafting needs a crafting CPU: Crafting Units with Crafting Storage."],
      ["ae2:crafting_unit", "ae2:1k_crafting_storage"], deps=["autocrafting"]),
    q("bigger_cells", 4.5, 3.75, "Bigger Storage Cells", "",
      ["Higher-tier cells hold much more."],
      ["ae2:item_storage_cell_64k"], deps=["me_network"], **O),
    q("wireless", 6, 3.75, "Wireless Access", "",
      ["A Wireless Access Point lets a Wireless Terminal reach the network from afar."],
      ["ae2:wireless_access_point", "ae2:wireless_terminal"], deps=["me_network"], **O),
    q("p2p", 9, 3.75, "P2P Tunnels", "",
      ["P2P tunnels carry items, fluids, redstone or channels across the network."],
      ["ae2:me_p2p_tunnel"], deps=["buses"], **O),
    q("spatial", 10.5, 3.75, "Spatial Storage", "",
      ["Spatial IO cuts out a whole piece of the world and stores it in a cell."],
      ["ae2:spatial_io_port"], deps=["p2p"], **O),
],
"railcraft": [
    q("track_kits", 1.5, -1.5, "Track Kits", "",
      ["Turn plain track into boosters, detectors, junctions, loaders' tracks and more."],
      ["railcraft:booster_track_kit", "railcraft:detector_track_kit"], deps=["rails"]),
    q("high_speed", 3, -1.5, "High Speed Rail", "",
      ["High speed track lets carts go much faster - on straight lines with gentle curves."],
      ["railcraft:high_speed_track"], deps=["track_kits"], **O),
    q("worldspike", 0, -1.5, "Worldspike", "",
      ["Keeps chunks loaded so your railway and machines keep running while you're away."],
      ["railcraft:world_spike"], deps=["crowbar"], **O),
    q("fluid_cargo", 6, -1.5, "Fluid Cargo", "",
      ["Tank carts with Fluid Loaders and Unloaders move liquids by rail."],
      ["railcraft:tank_minecart", "railcraft:fluid_loader"], deps=["loaders"]),
    q("signal_boxes", 7.5, 0, "Signal Boxes", "",
      ["Signal boxes control and read signals with redstone, for real interlocking."],
      ["railcraft:signal_controller_box", "railcraft:signal_receiver_box"], deps=["signals"], **O),
    q("crusher", 3, 3, "Crusher", "",
      ["A multiblock that crushes ores and stone."],
      ["railcraft:crusher"], deps=["blast"]),
    q("turbine", 6, 3, "Steam Turbine", "",
      ["A multiblock that turns steam from your boilers into power."],
      ["railcraft:steam_turbine"], deps=["boiler"], **O),
    q("electric", 7.5, 3, "Electric Railway", "",
      ["Electric track and the Electric Locomotive run on Railcraft's charge network."],
      ["railcraft:electric_track", "railcraft:electric_locomotive"], deps=["turbine"], **O),
],
"projectred": [
    q("electrotine", 0, 4.5, "Electrotine Power", "",
      ["ProjectRed machines run on electrotine power, made by an Electrotine Generator and stored in a Battery Box."],
      ["projectred_core:electrotine_generator", "projectred_expansion:battery_box"], deps=["lamps"]),
    q("breaker", 1.5, 4.5, "Block Breaker and Deployer", "",
      ["Break and place blocks automatically - great with frames."],
      ["projectred_expansion:block_breaker", "projectred_expansion:deployer"], deps=["electrotine"]),
    q("tubes", 3, 4.5, "Pneumatic Tubes", "Like RedPower",
      ["Tubes that move items, the way RedPower did in Tekkit."],
      ["projectred_expansion:pneumatic_tube"], deps=["electrotine"]),
    q("auto_crafter", 4.5, 0, "Auto Crafter", "",
      ["Crafts recipes you write down on Recipe Plans."],
      ["projectred_expansion:auto_crafter"], deps=["backpack"]),
    q("fabrication", 4.5, 4.5, "IC Fabrication", "",
      ["Design your own logic circuits and print them as a single gate."],
      ["projectred_fabrication:ic_workbench"], deps=["tubes"], **O),
    q("radio_power", 6, 2.25, "Powering Radio Towers", "",
      ["Transmitters need a Radio Battery next to them or their mast. Taller masts reach farther."],
      ["reikos_signal_tower:radio_battery", "reikos_signal_tower:radio_mast"], deps=["radio"]),
    q("radio_remote", 6, 3.75, "Remotes and Walkie-Talkies", "",
      ["Send signals from your hand, or talk to friends on a frequency."],
      ["reikos_signal_tower:remote_control", "reikos_signal_tower:walkie_talkie"], deps=["radio"], **O),
],
"farming": [
    q("frames", 3, -1.5, "Frames", "",
      ["Frames in an Apiary boost production."],
      ["forestry:impregnated_frame"], deps=["apiary"]),
    q("alveary", 4.5, 0, "Alveary", "",
      ["A large multiblock bee house that bees work much harder in."],
      ["forestry:alveary_block"], deps=["analyzer"], **O),
    q("biofuel", 1.5, 3, "Biomass and Ethanol", "",
      ["The Fermenter makes biomass from plants; the Still turns it into ethanol fuel."],
      ["forestry:fermenter", "forestry:still"], deps=["forestry_machines"]),
    q("backpacks", 0, -1.5, "Backpacks", "",
      ["Forestry backpacks pick up the right kind of items for you while you work."],
      ["forestry:miner_backpack"], deps=["scoop"], **O),
    q("crop_harvester", 0, 6, "Crop Harvester", "",
      ["Harvests your IC2 crops automatically."],
      ["ic2:crop_harvester"], deps=["crops"], **O),
    q("kitchen", 3, 4.5, "A Proper Kitchen", "",
      ["The Stove and Skillet complete the kitchen."],
      ["farmersdelight:stove", "farmersdelight:skillet"], deps=["cooking"], **O),
    q("rich_soil", 1.5, 6, "Rich Soil", "",
      ["Organic compost turns into Rich Soil, which helps plants grow."],
      ["farmersdelight:rich_soil"], deps=["cooking"], **O),
],
"projecte": [
    q("alchemical_storage", 1.5, 1.5, "Alchemical Storage", "",
      ["Alchemical Chests and Bags hold a lot of items; bags of the same colour share their contents."],
      ["projecte:alchemical_chest", "projecte:white_alchemical_bag"], deps=["stone"]),
    q("fuels", 0, 1.5, "Alchemical Fuels", "",
      ["Coal can be upgraded into far stronger fuels with the Philosopher's Stone."],
      ["projecte:alchemical_coal", "projecte:mobius_fuel"], deps=["stone"], **O),
    q("relay", 4.5, -2.25, "Anti-Matter Relay", "",
      ["Gathers EMC from collectors and charges Klein Stars."],
      ["projecte:relay_mk1"], deps=["collector"]),
    q("collector_mk2", 6, -0.75, "Better Collectors", "",
      ["Higher-tier collectors gather EMC much faster."],
      ["projecte:collector_mk2"], deps=["klein"], **O),
    q("dm_tools", 6, 2.25, "Dark Matter Tools", "",
      ["Fast tools that never break and can mine large areas."],
      ["projecte:dm_pick"], deps=["dark_matter"]),
    q("rm_gear", 7.5, 0.75, "Red Matter Gear", "",
      ["The strongest tools and armour ProjectE has."],
      ["projecte:rm_pick"], deps=["red_matter"], **O),
    q("rings", 7.5, 2.25, "Rings and Amulets", "",
      ["Flight, an item magnet and other powers - they run on EMC."],
      ["projecte:swiftwolf_rending_gale", "projecte:black_hole_band"], deps=["dm_tools"], **O),
],
"reactors": [
    q("cyanite", 3, -1.5, "Spent Fuel", "",
      ["Burned fuel turns into Cyanite, which can be reprocessed."],
      ["bigreactors:cyanite_ingot"], deps=["controller"]),
    q("reprocessor", 4.5, -1.5, "Reprocessor", "",
      ["Turns Cyanite into Blutonium, a fuel of its own."],
      ["bigreactors:reprocessorcontroller"], deps=["cyanite"], **O),
    q("reinforced", 6, 0, "Reinforced Reactor", "",
      ["Reinforced parts allow much bigger, more powerful reactors."],
      ["bigreactors:reinforced_reactorcontroller"], deps=["powertap"], **O),
    q("rotor", 6, 1.5, "Turbine Rotor", "",
      ["A turbine needs a rotor: a bearing, a shaft and blades."],
      ["bigreactors:basic_turbinerotorshaft", "bigreactors:basic_turbinerotorblade"], deps=["turbine"]),
    q("energizer", 7.5, 1.5, "Energizer", "",
      ["A multiblock that stores huge amounts of FE."],
      ["bigreactors:energizercontroller"], deps=["rotor"], **O),
],
}
for _ch in CH:
    _ch["quests"] += EXTRA.get(_ch["key"], [])

# ----------------------------------------------------------------------------------------
# Editions. One generator serves every edition: Standard is the content above. Lite (no IC2, AE2,
# Extreme Reactors, Farmer's Delight, ProjectRed Expansion/Fabrication, building extras...) drops the
# quests whose items aren't installed - dependencies are re-linked past them - and rewrites the texts
# that talk about removed mods. The edition comes from --edition=<name>, otherwise Lite when IC2
# isn't installed.
def _detect_edition():
    for a in sys.argv[1:]:
        if a.startswith("--edition="):
            return a.split("=", 1)[1]
    mods = os.listdir(os.path.join(INSTANCE, "mods"))
    return "standard" if any(f.startswith("ic2-") for f in mods) else "lite"

EDITION = _detect_edition()
PACK_TITLE = {"standard": "Voltkit", "lite": "Voltkit Lite"}[EDITION]
DROPPED = []  # (chapter, quest, reason) - printed by main()


def _chapter(key):
    return next(c for c in CH if c["key"] == key)


def _quest(ch_key, q_key):
    return next(qq for qq in _chapter(ch_key)["quests"] if qq["key"] == q_key)


def drop_quests(ch, keys, reason):
    """Removes quests from a chapter; whoever depended on them now depends on their dependencies."""
    by_key = {qq["key"]: qq for qq in ch["quests"]}
    def through(k, seen):
        if k not in keys:
            return [k]
        out = []
        for d in by_key[k].get("deps", []):
            if d not in seen:
                out += through(d, seen | {d})
        return out
    kept = []
    for qq in ch["quests"]:
        if qq["key"] in keys:
            DROPPED.append((ch["key"], qq["key"], reason))
            continue
        if qq.get("deps"):
            deps = []
            for d in qq["deps"]:
                for r in through(d, {d}):
                    if r not in deps and r != qq["key"]:
                        deps.append(r)
            qq["deps"] = deps
        kept.append(qq)
    ch["quests"] = kept


def apply_lite():
    # Supplementaries is the only building mod left: it moves to the welcome chapter
    supp = _quest("building", "supplementaries")
    supp.update(x=2, y=1.5, deps=["welcome"])
    for key in ("ic2", "building"):
        CH.remove(_chapter(key))
    # no Basic Nether Ores; electrotine is hidden in Lite (nothing left to power)
    drop_quests(_chapter("welcome"), {"nether"}, "removed in Lite")
    drop_quests(_chapter("projectred"), {"electrotine"}, "removed in Lite")
    _chapter("welcome")["quests"].append(supp)

    w = _chapter("welcome")
    w["title"] = "Welcome to Voltkit Lite"
    welcome = _quest("welcome", "welcome")
    welcome["title"] = "Welcome to Voltkit Lite"
    welcome["desc"][0] = ("Voltkit Lite is a lighter sandbox tech pack in the spirit of Tekkit: fewer mods and "
                          "fewer big systems to learn. There is no required progression: build whatever you like, "
                          "in any order.")
    mats = _quest("welcome", "materials")
    mats["desc"] = ["Every shared material has exactly one ore in the world, so caves aren't cluttered with duplicates:",
                    "- Tin, lead, uranium, osmium and fluorite: Mekanism",
                    "- Nickel, silver, zinc and sulfur: Railcraft",
                    "- Apatite: Forestry",
                    "- Rubies, sapphires and peridots: ProjectRed"]
    mats["tasks"] = ["mekanism:ingot_tin"]
    _quest("welcome", "bronze")["tasks"] = ["mekanism:ingot_bronze"]
    # Lite has one energy system: BuildCraft runs in FE mode (powerMode=DISPLAY_FE)
    paths = _quest("welcome", "paths")
    paths["title"], paths["subtitle"] = "One Kind of Power", "Everything runs on FE"
    paths["desc"] = ["Every machine in Voltkit Lite runs on the same energy, FE. Mekanism generators, Extreme "
                     "Reactors, BuildCraft and Forestry engines and Railcraft steam engines can all power any machine.",
                     "Mekanism cables and BuildCraft kinesis pipes carry it. Power enters a kinesis network "
                     "through a wooden kinesis pipe - from an engine, a generator or a cable."]
    for qq in _chapter("buildcraft")["quests"]:
        qq["subtitle"] = qq["subtitle"].replace("Your first MJ", "Your first power").replace("Serious MJ", "Serious power")
        qq["desc"] = [l.replace("power it with MJ", "power it").replace(" MJ", " FE") for l in qq["desc"]]
    # one kind of BuildCraft power pipe in Lite: kinesis (its FE pipes are hidden, voltkit_lite_energy.js);
    # wooden kinesis pipes take FE too (Voltkit Core >= 1.3.0)
    _chapter("buildcraft")["quests"].append(q("kinesis", 1.5, 3, "Kinesis Pipes", "Power through pipes",
        ["Kinesis pipes carry power to any machine they touch. Power enters through a wooden kinesis pipe: "
         "put it next to an engine, a Mekanism generator or the end of a Mekanism cable."],
        ["buildcrafttransport:wood_power", "buildcrafttransport:stone_power"], deps=["redstone_engine"]))
    explore = _quest("welcome", "explore")
    explore["subtitle"] = "Continents and loot"
    explore["desc"] = ["The world is split into continents and oceans, and every player gets their own loot "
                       "from each chest."]
    supp["title"], supp["subtitle"] = "Little Details", "Supplementaries"

    _quest("railcraft", "blast")["tasks"] = ["railcraft:blast_furnace_bricks", "railcraft:steel_ingot"]
    # Mekanism without the nuclear branch, ore processing up to x3 (kubejs/*_scripts/voltkit_lite_mekanism.js)
    _chapter("mekanism")["subtitle"] = ["Modular FE machines, ore processing up to three times the output, and much more."]
    pur = _quest("mekanism", "purification")
    pur["subtitle"] = "x3"
    pur["desc"] = ["The Purification Chamber uses oxygen to turn each ore into three clumps - the best Mekanism does in Voltkit Lite."]
    # Extreme Reactors is Lite's nuclear power: reactor and turbine only, fuelled by Mekanism uranium
    _chapter("reactors")["subtitle"] = ["Nuclear power made simple: reactors and turbines for FE."]
    _quest("reactors", "fuel")["desc"] = ["Fuel rods burn uranium ingots - mine Mekanism's uranium ore."]
    _quest("reactors", "cyanite")["desc"] = ["Burned fuel turns into Cyanite. Take it out through an Access Port - turbine parts are made from it."]
    st = _chapter("storage")
    st["icon"] = "logistics:pipe/basic_logistics_pipe"
    st["subtitle"] = ["From better chests to request-based logistics."]
    _chapter("projectred")["subtitle"] = ["Wires, logic gates, lamps and gems."]
    fa = _chapter("farming")
    fa["title"] = "Farming"
    fa["subtitle"] = ["Bees, trees and automatic farms. All optional - vanilla food is all you need."]


def lite_hidden():
    """Items the edition's KubeJS scripts hide (and remove the recipes of) count as not installed."""
    out = set()
    d = os.path.join(INSTANCE, "kubejs", "client_scripts")
    for f in os.listdir(d) if os.path.isdir(d) else []:
        if f.endswith(".js"):
            out |= set(re.findall(r"'([a-z0-9_]+:[a-z0-9_/]+)'", open(os.path.join(d, f), encoding="utf-8").read()))
    return out


def prune_missing(known):
    """Lite: drops quests that need an item which isn't installed (or is hidden by the edition's scripts)."""
    known = known - lite_hidden()
    for ch in CH:
        gone = set()
        for qq in ch["quests"]:
            items = [] if qq["tasks"] == "check" else list(qq["tasks"])
            if qq.get("icon"):
                items.append(qq["icon"])
            if any(i not in known and i not in KNOWN_MISSING for i in items):
                gone.add(qq["key"])
        if gone:
            drop_quests(ch, gone, "not in this edition")


if EDITION == "lite":
    apply_lite()

# ----------------------------------------------------------------------------------------
# Quest/chapter ids are hashed from this salt. It is the old working name; keep it unchanged so
# existing quest progress stays valid.
ID_SALT = "copperworks:"
KNOWN_MISSING = {"ftbquests:book"}  # FTB Quests may not be installed when this runs


def item_index():
    items = set()
    def scan(path):
        try:
            z = zipfile.ZipFile(path)
        except Exception:
            return
        for n in z.namelist():
            m = re.match(r"assets/([^/]+)/models/item/(.+)\.json$", n)
            if m:
                items.add(f"{m.group(1)}:{m.group(2)}")
    for f in os.listdir(os.path.join(INSTANCE, "mods")):
        if f.endswith(".jar"):
            scan(os.path.join(INSTANCE, "mods", f))
    scan(VANILLA_JAR)
    return items


def hex_id(*parts):
    h = int.from_bytes(hashlib.sha1(ID_SALT.encode() + "/".join(parts).encode()).digest()[:8], "big")
    h &= 0x7FFFFFFFFFFFFFFF
    return f"{max(h, 2):016X}"


def snbt(v, ind=0):
    t = "\t"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return f"{v}d"
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        if not v:
            return "[ ]"
        if all(not isinstance(x, (dict, list)) for x in v):
            return "[" + ", ".join(snbt(x) for x in v) + "]"
        return "[\n" + "\n".join(t * (ind + 1) + snbt(x, ind + 1) for x in v) + "\n" + t * ind + "]"
    if isinstance(v, dict):
        if not v:
            return "{ }"
        lines = []
        for k, x in v.items():
            key = k if re.fullmatch(r"[A-Za-z0-9_]+", k) else json.dumps(k)
            lines.append(t * (ind + 1) + f"{key}: {snbt(x, ind + 1)}")
        return "{\n" + "\n".join(lines) + "\n" + t * ind + "}"
    raise TypeError(v)


def build():
    lang = {"file.0000000000000001.title": PACK_TITLE}
    chapters = {}
    used_ids = set()
    def new_id(*parts):
        i = hex_id(*parts)
        assert i not in used_ids, parts
        used_ids.add(i)
        return i
    for order, ch in enumerate(CH):
        cid = new_id("chapter", ch["key"])
        lang[f"chapter.{cid}.title"] = ch["title"]
        lang[f"chapter.{cid}.chapter_subtitle"] = ch["subtitle"]
        qids = {qq["key"]: hex_id("quest", ch["key"], qq["key"]) for qq in ch["quests"]}
        quests = []
        for qq in ch["quests"]:
            qid = new_id("quest", ch["key"], qq["key"])
            node = {"id": qid, "x": float(qq["x"]), "y": float(qq["y"])}
            if qq.get("shape"):
                node["shape"] = qq["shape"]
            if qq.get("size"):
                node["size"] = float(qq["size"])
            if qq.get("icon"):
                node["icon"] = {"id": qq["icon"]}
            if qq.get("optional"):
                node["optional"] = True  # shown, but doesn't count towards finishing the chapter
            if qq.get("deps"):
                node["dependencies"] = [qids[d] for d in qq["deps"]]
            tasks = []
            if qq["tasks"] == "check":
                tid = new_id("task", ch["key"], qq["key"], "check")
                tasks.append({"id": tid, "type": "checkmark"})
                lang[f"task.{tid}.title"] = "Got it"
            else:
                for item in qq["tasks"]:
                    tasks.append({"id": new_id("task", ch["key"], qq["key"], item), "type": "item",
                                  "item": {"count": 1, "id": item}})
            node["tasks"] = tasks
            quests.append(node)
            lang[f"quest.{qid}.title"] = qq["title"]
            if qq["subtitle"]:
                lang[f"quest.{qid}.quest_subtitle"] = qq["subtitle"]
            lang[f"quest.{qid}.quest_desc"] = qq["desc"]
        chapters[ch["key"]] = {
            "id": cid, "group": "", "order_index": order, "filename": ch["key"],
            "icon": {"id": ch["icon"]}, "default_quest_shape": "", "default_hide_dependency_lines": False,
            "quests": quests, "quest_links": [], "images": [],
        }
    return chapters, lang


def all_items():
    for ch in CH:
        yield ch["icon"], ch["key"]
        for qq in ch["quests"]:
            if qq.get("icon"):
                yield qq["icon"], f'{ch["key"]}/{qq["key"]}'
            if qq["tasks"] != "check":
                for it in qq["tasks"]:
                    yield it, f'{ch["key"]}/{qq["key"]}'


def line_issues():
    """Dependency lines that cross each other or pass through another quest (FTB draws straight lines)."""
    import itertools
    def side(a, b, c):
        v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)
    def near(a, b, p, r=0.45):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
        return ((a[0] + t * dx - p[0]) ** 2 + (a[1] + t * dy - p[1]) ** 2) ** 0.5 < r
    out = []
    for ch in CH:
        pos = {qq["key"]: (qq["x"], qq["y"]) for qq in ch["quests"]}
        lines = [(d, qq["key"]) for qq in ch["quests"] for d in qq.get("deps", []) if d in pos]
        for (a, b), (c, d) in itertools.combinations(lines, 2):
            p1, p2, p3, p4 = pos[a], pos[b], pos[c], pos[d]
            if len({p1, p2, p3, p4}) == 4 and side(p1, p2, p3) * side(p1, p2, p4) < 0 and side(p3, p4, p1) * side(p3, p4, p2) < 0:
                out.append(f"{ch['key']}: line {a}-{b} crosses {c}-{d}")
        for a, b in lines:
            out += [f"{ch['key']}: line {a}-{b} runs through {k}" for k, p in pos.items() if k not in (a, b) and near(pos[a], pos[b], p)]
        for (ka, pa), (kb, pb) in itertools.combinations(pos.items(), 2):
            if ((pa[0] - pb[0]) ** 2 + (pa[1] - pb[1]) ** 2) ** 0.5 < 1.25:  # quest icons overlap below this
                out.append(f"{ch['key']}: {ka} and {kb} overlap")
    return out


def main():
    known = item_index()
    print(f"edition: {EDITION}")
    if EDITION != "standard":
        prune_missing(known)
        for ch_key, q_key, why in DROPPED:
            print(f"  dropped {ch_key}/{q_key} ({why})")
    missing = [(i, w) for i, w in all_items() if i not in known and i not in KNOWN_MISSING]
    for i, w in missing:
        print(f"MISSING item {i} ({w})")
    n_quests = sum(len(c["quests"]) for c in CH)
    print(f"{len(CH)} chapters, {n_quests} quests, {len(missing)} missing item ids")
    if missing:
        sys.exit(1)
    for issue in line_issues():
        print("LAYOUT", issue)  # warning only: fix the x/y positions above
    if "--check" in sys.argv:
        return
    chapters, lang = build()
    os.makedirs(os.path.join(OUT, "chapters"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "lang"), exist_ok=True)
    data = {
        "version": 13, "default_reward_team": False, "default_consume_items": False,
        "default_autoclaim_rewards": "disabled", "default_quest_shape": "circle",
        "default_quest_disable_jei": False, "emergency_items_cooldown": 300, "drop_loot_crates": False,
        "disable_gui": False, "grid_scale": 0.5, "pause_game": False, "lock_message": "",
        "progression_mode": "flexible", "detection_delay": 20, "show_lock_icons": False,
        "drop_book_on_death": False, "hide_excluded_quests": False, "fallback_locale": "en_us",
        "verify_on_load": False,
    }
    def write(rel, obj):
        with open(os.path.join(OUT, rel), "w", encoding="utf-8") as f:
            f.write(snbt(obj) + "\n")
    write("data.snbt", data)
    write("chapter_groups.snbt", {"chapter_groups": []})
    for key, ch in chapters.items():
        write(os.path.join("chapters", f"{key}.snbt"), ch)
    # chapters this edition doesn't have would still be loaded by FTB Quests
    for f in os.listdir(os.path.join(OUT, "chapters")):
        if f.endswith(".snbt") and f[:-5] not in chapters:
            os.remove(os.path.join(OUT, "chapters", f))
            print("removed stale chapter", f)
    write(os.path.join("lang", "en_us.snbt"), lang)
    print("written to", OUT)


if __name__ == "__main__":
    main()
