// Voltkit Lite: removes the recipes of the electrotine chain (see startup_scripts/voltkit_lite_projectred.js).
// Use `let`, not `const` (Rhino keeps the first value of a const declared in a loop).

let LITE_PROJECTRED_REMOVED = [
  'projectred_core:electrotine_dust',
  'projectred_core:electrotine_ingot',
  'projectred_core:electrotine_iron_comp',
  'projectred_core:electrotine_silicon',
  'projectred_core:electrotine_silicon_comp',
  'projectred_core:electrotine_generator',
  'projectred_exploration:electrotine_block',
  'projectred_exploration:electrotine_block_wall',
  'projectred_transmission:low_load_power_wire',
  'projectred_transmission:low_load_framed_power_wire'
]

ServerEvents.recipes(event => {
  LITE_PROJECTRED_REMOVED.forEach(id => event.remove({ output: id }))
})
