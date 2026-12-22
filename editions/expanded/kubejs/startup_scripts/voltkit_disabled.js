// Voltkit: Mekanism Tools bronze gear and steel armour are disabled (owner decision 2026-12-03).
// After unification they had the very same recipes as the classic Tekkit gear: IC2 bronze armour,
// Forestry Survivalist tools (bronze) and Railcraft steel armour, so the grid handed out either one.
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
