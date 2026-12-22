// Voltkit Lite: hides the electrotine chain in JEI (see startup_scripts/voltkit_lite_projectred.js).

let LITE_PROJECTRED_HIDDEN = [
  'projectred_core:electrotine_dust',
  'projectred_core:electrotine_ingot',
  'projectred_core:electrotine_iron_comp',
  'projectred_core:electrotine_silicon',
  'projectred_core:electrotine_silicon_comp',
  'projectred_core:electrotine_generator',
  'projectred_exploration:electrotine_ore',
  'projectred_exploration:deepslate_electrotine_ore',
  'projectred_exploration:electrotine_block',
  'projectred_exploration:electrotine_block_wall',
  'projectred_transmission:low_load_power_wire',
  'projectred_transmission:low_load_framed_power_wire'
]

RecipeViewerEvents.removeEntries('item', event => {
  event.remove(LITE_PROJECTRED_HIDDEN)
})
