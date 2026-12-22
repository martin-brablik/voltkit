// Voltkit Lite: ProjectRed without the Expansion and Fabrication modules.
// Electrotine only feeds electrotine power (generator, power wires) and the removed machines,
// so the whole electrotine chain is disabled: ore generation is off (config/projectred-server.toml),
// recipes are removed (server_scripts), and the items are hidden from JEI (client_scripts) and from
// the creative tabs (here). Keep the three lists in sync.
// Use `let`, not `const` (Rhino keeps the first value of a const declared in a loop).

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

// tab ids as ProjectRed registers them (the Exploration tab is really called "expansion")
;['projectred_core:core', 'projectred_exploration:expansion', 'projectred_transmission:transmission'].forEach(tab => {
  StartupEvents.modifyCreativeTab(tab, event => {
    LITE_PROJECTRED_HIDDEN.forEach(id => event.remove(id))
  })
})
