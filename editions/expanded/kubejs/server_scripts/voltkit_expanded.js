// Voltkit Expanded: deliberate recipe changes of this edition (see CLAUDE.md, "Rozhodnutí (Expanded)").
// Use `let`, not `const` (Rhino keeps the first value of a const declared in a loop).

// Engineer's Decor's Ore Crushing Hammer doubled iron and gold ores right in the crafting grid
// (ore or raw ore + reusable hammer -> 2 IE dust), which made the IC2 Macerator and the IE Crusher
// pointless early on. The hammer has no other use, so it goes with them (owner decision 2026-12-03).
let EXPANDED_REMOVED_RECIPES = [
  'immersive_engineer_decor_controls_tool_reforged:crushing_hammer',
  'immersive_engineer_decor_controls_tool_reforged:gold_grit_from_deepslate_gold_ore',
  'immersive_engineer_decor_controls_tool_reforged:gold_grit_from_gold_ore',
  'immersive_engineer_decor_controls_tool_reforged:gold_grit_from_raw_gold',
  'immersive_engineer_decor_controls_tool_reforged:iron_grit_from_deepslate_iron_ore',
  'immersive_engineer_decor_controls_tool_reforged:iron_grit_from_iron_ore',
  'immersive_engineer_decor_controls_tool_reforged:iron_grit_from_raw_iron'
]

ServerEvents.recipes(event => {
  EXPANDED_REMOVED_RECIPES.forEach(id => event.remove({ id: id }))
})
