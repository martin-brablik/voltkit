// Voltkit: keeps microblocks cut from Chipped blocks out of the creative tab, and so out of JEI.
// config/custom-micromaterials.cfg adds thousands of Chipped materials (tools/gen_micromaterials.py) and
// CB Multipart lists every shape of each one, tens of thousands of entries. Cutting them with a saw works.

let MicroMaterialComponent = Java.loadClass('codechicken.microblock.item.MicroMaterialComponent')

StartupEvents.modifyCreativeTab('cb_microblock:microblocks', event => {
  event.remove(stack => {
    let component = MicroMaterialComponent.getComponent(stack)
    return component != null && component.material().getRegistryName().getNamespace() == 'chipped'
  })
})
