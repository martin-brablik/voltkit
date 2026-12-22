// Voltkit Lite: BuildCraft keeps pipes, engines, Quarry, Filler, pumps, oil, gates and lasers. Disabled: the
// robots (whole Robotics module and the Programming Table that only programs their boards) and the blueprint
// system (Architect Table, Builder, Electronic Library, blueprints, templates, construction markers, Replacer).
// Nothing else needs them. Edit the lists in all three scripts together.
// Use `let`, not `const` (Rhino keeps the first value of a const declared in a loop).

let LITE_BUILDCRAFT_HIDDEN = [
  'buildcraftrobotics:controller',
  'buildcraftrobotics:hard_disk',
  'buildcraftrobotics:redstone_board',
  'buildcraftrobotics:requester',
  'buildcraftrobotics:robot',
  'buildcraftrobotics:robot_processor',
  'buildcraftrobotics:robot_station',
  'buildcraftrobotics:zone_planner',
  'buildcraftsilicon:programming_table',
  'buildcraftbuilders:architect',
  'buildcraftbuilders:blueprint',
  'buildcraftbuilders:builder',
  'buildcraftbuilders:library',
  'buildcraftbuilders:marker_construction',
  'buildcraftbuilders:marker_construction_recording',
  'buildcraftbuilders:replacer',
  'buildcraftbuilders:schematic_single',
  'buildcraftbuilders:template'
]

;['buildcraft:main', 'buildcraft:boards', 'buildcraftcore:main', 'buildcraftbuilders:main', 'buildcraftrobotics:main', 'buildcraftsilicon:main'].forEach(tab => {
  StartupEvents.modifyCreativeTab(tab, event => {
    LITE_BUILDCRAFT_HIDDEN.forEach(id => event.remove(id))
  })
})
