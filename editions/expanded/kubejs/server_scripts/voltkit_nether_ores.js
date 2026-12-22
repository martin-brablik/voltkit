// Voltkit: Tekkit-style Nether ores (one Nether ore = two Overworld ores).
// Mined normally they drop twice the raw material; with Silk Touch they smelt into two
// Overworld ores (loot tables and recipes in kubejs/data/bno/, see tools/gen_nether_ores.py).
// They are taken out of the ore item tags so machines cannot process them at 1x by accident:
// smelt them first, then process the Overworld ores in any machine.
//
// NOTE: use `let`, not `const`, inside loops - Rhino keeps the first value of a `const`
// declared in a loop body, so every iteration would remove the same ore.

let NETHER_ORE_MATERIALS = [
  'coal', 'copper', 'diamond', 'emerald', 'iron', 'lapis', 'redstone',
  'lead', 'tin', 'uranium', 'osmium', 'nickel', 'silver', 'zinc', 'aluminum'
]
// BNO also puts the vanilla-material ores into minecraft:<x>_ores, which c:ores/<x> includes
let VANILLA_ORE_TAGS = ['coal', 'copper', 'diamond', 'emerald', 'iron', 'lapis', 'redstone']

ServerEvents.tags('item', event => {
  let ores = []
  ;['nether', 'basalt', 'soul'].forEach(variant => {
    NETHER_ORE_MATERIALS.forEach(material => {
      let ore = 'bno:' + variant + '_' + material + '_ore'
      ores.push(ore)
      event.remove('c:ores/' + material, ore)
      if (material == 'aluminum') {
        event.remove('c:ores/aluminium', ore) // BNO also uses the British spelling
      }
      if (VANILLA_ORE_TAGS.indexOf(material) >= 0) {
        event.remove('minecraft:' + material + '_ores', ore)
      }
    })
  })
  event.remove('c:ores', ores)
})
