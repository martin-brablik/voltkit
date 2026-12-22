// Voltkit: deliberate recipe changes (keep this list short; see CLAUDE.md).

ServerEvents.recipes(event => {
  // Mekanism Crusher: flint -> gunpowder made gunpowder (192 EMC) out of flint (4 EMC), and flint
  // comes from a cobblestone generator -> an endless ProjectE EMC source. Owner decision 2026-12-01.
  event.remove({ id: 'mekanism:crushing/flint_to_gunpowder' })
})

ServerEvents.recipes(event => {
  // Dispenser + minecart was shapeless in both Railcraft (Cart Dispenser, a block that places carts)
  // and Supplementaries (Dispenser Minecart, a cart), so the grid handed out either one. Both stay,
  // now shaped: Railcraft side by side, Supplementaries stacked (dispenser riding on the minecart).
  event.remove({ id: 'railcraft:cart_dispenser' })
  event.remove({ id: 'supplementaries:dispenser_minecart' })
  event.shaped('railcraft:cart_dispenser', ['DM'], { D: 'minecraft:dispenser', M: 'minecraft:minecart' })
    .id('voltkit:railcraft/cart_dispenser')
  event.shaped('supplementaries:dispenser_minecart', ['D', 'M'], { D: 'minecraft:dispenser', M: 'minecraft:minecart' })
    .id('voltkit:supplementaries/dispenser_minecart')
})

ServerEvents.recipes(event => {
  // BuildCraft CE makes the gold gear around a stone gear; in BuildCraft (Tekkit Classic) it was
  // around an iron gear: wood -> stone -> iron -> gold -> diamond.
  event.replaceInput({ id: 'buildcraftcore:gears/gear_gold' }, 'buildcraftcore:gears/gear_stone', 'buildcraftcore:gears/gear_iron')
})
