// Voltkit Lite: one energy system - everything runs on FE.
// BuildCraft runs in powerMode=DISPLAY_FE (config/buildcraft/server-defaults.properties): its machines
// accept FE, its engines push FE into neighbouring FE blocks and all readouts are in FE (1 MJ = 10 FE).
// That makes BuildCraft's own converters pointless, so they are disabled: recipes removed
// (server_scripts), hidden from JEI (client_scripts) and from the creative tab (here).
// Keep the three lists in sync. Use `let`, not `const` (Rhino keeps the first value of a const in a loop).

let LITE_ENERGY_HIDDEN = [
  'buildcraftenergy:engine_fe',      // FE Engine (FE -> MJ)
  'buildcraftenergy:mj_dynamo',      // MJ Dynamo (MJ -> FE)
  'buildcraftsilicon:charging_table', // charges FE items from MJ lasers; Mekanism charges items directly
  // BuildCraft's FE pipes duplicate Mekanism cables; kinesis pipes stay (they work with engines, and with
  // Voltkit Core >= 1.3.0 wooden kinesis pipes also take FE)
  'buildcrafttransport:wood_fe',
  'buildcrafttransport:stone_fe',
  'buildcrafttransport:cobblestone_fe',
  'buildcrafttransport:sandstone_fe',
  'buildcrafttransport:gold_fe',
  'buildcrafttransport:iron_fe',
  'buildcrafttransport:diamond_fe',
  'buildcrafttransport:diamond_wood_fe',
  'buildcrafttransport:quartz_fe'
]

;['buildcraft:main', 'buildcraft:pipes', 'buildcraftcore:main', 'buildcraftenergy:main', 'buildcraftsilicon:main', 'buildcrafttransport:main'].forEach(tab => {
  StartupEvents.modifyCreativeTab(tab, event => {
    LITE_ENERGY_HIDDEN.forEach(id => event.remove(id))
  })
})
