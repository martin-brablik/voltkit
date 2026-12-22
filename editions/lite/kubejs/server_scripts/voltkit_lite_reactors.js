// Voltkit Lite: Extreme Reactors kept as the simple nuclear option - reactor and turbine (basic and
// reinforced), fuelled by Mekanism uranium (c:ingots/uranium), cyanite waste builds turbine parts.
// Disabled: the side multiblocks (Energizer - Mekanism stores energy, Reprocessor, Fluidizer), the exotic
// materials and fluids only they make, ER's own yellorium (yellorite doesn't generate; uranium is the fuel)
// and the computer ports (no ComputerCraft). Anglesite/benitoite don't generate
// (kubejs/data/bigreactors/neoforge/biome_modifier/). Keep the three script lists in sync.
// Use `let`, not `const` (Rhino keeps the first value of a const declared in a loop).

let LITE_REACTORS_REMOVED = [
  'bigreactors:anglesite_crystal',
  'bigreactors:anglesite_ore',
  'bigreactors:benitoite_crystal',
  'bigreactors:benitoite_ore',
  'bigreactors:blutonium_block',
  'bigreactors:blutonium_bucket',
  'bigreactors:blutonium_ingot',
  'bigreactors:cryomisi_bucket',
  'bigreactors:cyanite_bucket',
  'bigreactors:deepslate_yellorite_ore',
  'bigreactors:energizercasing',
  'bigreactors:energizercell',
  'bigreactors:energizerchargingport_fe',
  'bigreactors:energizercomputerport',
  'bigreactors:energizercontroller',
  'bigreactors:energizerpowerport_fe',
  'bigreactors:energizerpowerport_fe_active',
  'bigreactors:energycore',
  'bigreactors:fluidizercasing',
  'bigreactors:fluidizercontroller',
  'bigreactors:fluidizerfluidinjector',
  'bigreactors:fluidizerglass',
  'bigreactors:fluidizeroutputport',
  'bigreactors:fluidizerpowerport',
  'bigreactors:fluidizersolidinjector',
  'bigreactors:inanite_block',
  'bigreactors:inanite_ingot',
  'bigreactors:insanite_block',
  'bigreactors:insanite_ingot',
  'bigreactors:ludicrite_block',
  'bigreactors:ludicrite_ingot',
  'bigreactors:magentite_block',
  'bigreactors:magentite_bucket',
  'bigreactors:magentite_ingot',
  'bigreactors:raw_yellorium',
  'bigreactors:raw_yellorium_block',
  'bigreactors:redfrigium_bucket',
  'bigreactors:reinforced_reactorcomputerport',
  'bigreactors:reinforced_turbinecomputerport',
  'bigreactors:reprocessorcasing',
  'bigreactors:reprocessorcollector',
  'bigreactors:reprocessorcontroller',
  'bigreactors:reprocessorfluidinjector',
  'bigreactors:reprocessorglass',
  'bigreactors:reprocessoroutputport',
  'bigreactors:reprocessorpowerport',
  'bigreactors:reprocessorwasteinjector',
  'bigreactors:ridiculite_block',
  'bigreactors:ridiculite_ingot',
  'bigreactors:rossinite_bucket',
  'bigreactors:tangerium_bucket',
  'bigreactors:verderium_bucket',
  'bigreactors:yellorite_ore',
  'bigreactors:yellorium_block',
  'bigreactors:yellorium_bucket',
  'bigreactors:yellorium_ingot'
]

ServerEvents.recipes(event => {
  LITE_REACTORS_REMOVED.forEach(id => event.remove({ output: id }))
  // machine recipes of the hidden multiblocks
  event.remove({ type: 'bigreactors:reprocessor' })
  event.remove({ type: 'bigreactors:fluidizersolid' })
  event.remove({ type: 'bigreactors:fluidizersolidmixing' })
  event.remove({ type: 'bigreactors:fluidizerfluidmixing' })
})
