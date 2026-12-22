// Voltkit: Mekanism Tools bronze gear and steel armour are disabled (owner decision 2026-12-03).
// After unification the bronze tools and steel armour had the very same recipes as Forestry's
// Survivalist tools and Railcraft's steel armour, so the grid handed out either one. The whole bronze
// set goes (same set as in Standard, where IC2 bronze armour clashes too).
// Steel tools and the other Mekanism Tools sets stay. Mob spawns: config/Mekanism/tools.toml.
// The same list is in server_scripts, client_scripts and startup_scripts/voltkit_disabled.js.

let VOLTKIT_DISABLED = [
  'mekanismtools:bronze_helmet', 'mekanismtools:bronze_chestplate', 'mekanismtools:bronze_leggings', 'mekanismtools:bronze_boots',
  'mekanismtools:bronze_sword', 'mekanismtools:bronze_pickaxe', 'mekanismtools:bronze_axe', 'mekanismtools:bronze_shovel',
  'mekanismtools:bronze_hoe', 'mekanismtools:bronze_paxel', 'mekanismtools:bronze_shield',
  'mekanismtools:steel_helmet', 'mekanismtools:steel_chestplate', 'mekanismtools:steel_leggings', 'mekanismtools:steel_boots'
]

StartupEvents.modifyCreativeTab('mekanismtools:mekanismtools', event => {
  VOLTKIT_DISABLED.forEach(id => event.remove(id))
})
