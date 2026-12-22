// Voltkit Lite: hides BuildCraft's MJ/FE converters in JEI (see startup_scripts/voltkit_lite_energy.js).

let LITE_ENERGY_HIDDEN = [
  'buildcraftenergy:engine_fe',
  'buildcraftenergy:mj_dynamo',
  'buildcraftsilicon:charging_table',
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

RecipeViewerEvents.removeEntries('item', event => {
  event.remove(LITE_ENERGY_HIDDEN)
})
