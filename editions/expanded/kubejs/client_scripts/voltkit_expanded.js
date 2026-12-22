// Voltkit Expanded: items this edition switches off (their recipes are removed in
// kubejs/server_scripts/voltkit_expanded.js).

// Engineer's Decor Ore Crushing Hammer: its only use were the ore-doubling recipes (owner decision 2026-12-03)
RecipeViewerEvents.removeEntries('item', event => {
  event.remove(['immersive_engineer_decor_controls_tool_reforged:crushing_hammer'])
})
