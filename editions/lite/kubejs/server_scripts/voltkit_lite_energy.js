// Voltkit Lite: removes the recipes of BuildCraft's MJ/FE converters (see startup_scripts/voltkit_lite_energy.js).

let LITE_ENERGY_REMOVED = [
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

ServerEvents.recipes(event => {
  LITE_ENERGY_REMOVED.forEach(id => event.remove({ output: id }))
  // the FE pipes' "undo" recipes take the pipe as input
  LITE_ENERGY_REMOVED.forEach(id => event.remove({ input: id }))
})
